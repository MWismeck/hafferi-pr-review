import path from "node:path";
import { fileURLToPath } from "node:url";
import { afterAll, beforeAll, beforeEach, describe, expect, it } from "vitest";
import { runMigrations } from "../../src/infrastructure/postgres/migrate.js";
import { createPool } from "../../src/infrastructure/postgres/pool.js";
import { PostgresOrderRepository } from "../../src/infrastructure/postgres/postgres-order-repository.js";

const MIGRATIONS_DIR = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "../../migrations");
const databaseUrl = process.env.DATABASE_URL;
if (!databaseUrl) throw new Error("DATABASE_URL is required for integration tests");

describe("PostgresOrderRepository", () => {
  const pool = createPool(databaseUrl);
  const repository = new PostgresOrderRepository(pool);

  beforeAll(async () => {
    await runMigrations(pool, MIGRATIONS_DIR);
    await runMigrations(pool, MIGRATIONS_DIR);
  });

  beforeEach(async () => {
    await pool.query("TRUNCATE orders RESTART IDENTITY");
  });

  afterAll(async () => {
    await pool.end();
  });

  it("creates and finds an order", async () => {
    const created = await repository.create({ customer: "Ana", amountCents: 1500 });
    expect(created).toMatchObject({ id: 1, customer: "Ana", amountCents: 1500, status: "pending" });
    expect(created.createdAt).toBeInstanceOf(Date);
    expect(await repository.findById(1)).toEqual(created);
    expect(await repository.findById(2)).toBeNull();
  });

  it("lists with offset and total", async () => {
    for (let i = 1; i <= 5; i++) await repository.create({ customer: `c${i}`, amountCents: i });
    const { items, total } = await repository.list(3, 10);
    expect(total).toBe(5);
    expect(items.map((order) => order.id)).toEqual([4, 5]);
  });

  it("treats input as data, not SQL", async () => {
    const customer = "x'); DROP TABLE orders; --";
    const created = await repository.create({ customer, amountCents: 1 });
    expect((await repository.findById(created.id))?.customer).toBe(customer);
  });

  it("deletes an order", async () => {
    const created = await repository.create({ customer: "Ana", amountCents: 1 });
    expect(await repository.delete(created.id)).toBe(true);
    expect(await repository.delete(created.id)).toBe(false);
  });
});

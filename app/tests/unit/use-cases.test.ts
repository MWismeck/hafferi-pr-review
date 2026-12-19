import { beforeEach, describe, expect, it } from "vitest";
import { DeleteOrder } from "../../src/application/use-cases/delete-order.js";
import { GetOrder } from "../../src/application/use-cases/get-order.js";
import { ListOrders } from "../../src/application/use-cases/list-orders.js";
import { NotFoundError } from "../../src/domain/errors.js";
import { InMemoryOrderRepository } from "../support/in-memory-order-repository.js";

describe("order use cases", () => {
  let orders: InMemoryOrderRepository;

  beforeEach(async () => {
    orders = new InMemoryOrderRepository();
    await orders.seed(25);
  });

  it("returns the last partial page", async () => {
    const page = await new ListOrders(orders).execute({ page: 3, limit: 10 });
    expect(page.items.map((order) => order.id)).toEqual([21, 22, 23, 24, 25]);
    expect(page.totalPages).toBe(3);
  });

  it("returns an empty page past the end", async () => {
    const page = await new ListOrders(orders).execute({ page: 4, limit: 10 });
    expect(page.items).toEqual([]);
  });

  it("fails to get or delete a missing order", async () => {
    await expect(new GetOrder(orders).execute(99)).rejects.toBeInstanceOf(NotFoundError);
    await expect(new DeleteOrder(orders).execute(99)).rejects.toBeInstanceOf(NotFoundError);
  });
});

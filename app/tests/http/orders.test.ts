import request from "supertest";
import { beforeEach, describe, expect, it } from "vitest";
import { ADMIN, USER, createTestApp } from "../support/test-app.js";

describe("orders routes", () => {
  let ctx: ReturnType<typeof createTestApp>;

  beforeEach(async () => {
    ctx = createTestApp();
    await ctx.orders.seed(25);
  });

  it("requires authentication", async () => {
    await request(ctx.app).get("/orders").expect(401);
    await request(ctx.app).get("/orders").set({ Authorization: "Bearer nope" }).expect(401);
  });

  it("lists the first page with defaults", async () => {
    const res = await request(ctx.app).get("/orders").set(USER).expect(200);
    expect(res.body).toMatchObject({ page: 1, limit: 20, total: 25, totalPages: 2 });
    expect(res.body.data).toHaveLength(20);
  });

  it("lists the last page", async () => {
    const res = await request(ctx.app).get("/orders?page=3&limit=10").set(USER).expect(200);
    expect(res.body.data.map((order: { id: number }) => order.id)).toEqual([21, 22, 23, 24, 25]);
  });

  it("rejects invalid pagination", async () => {
    await request(ctx.app).get("/orders?page=0").set(USER).expect(400);
    await request(ctx.app).get("/orders?limit=101").set(USER).expect(400);
  });

  it("gets an order by id", async () => {
    const res = await request(ctx.app).get("/orders/7").set(USER).expect(200);
    expect(res.body).toMatchObject({ id: 7, customer: "customer-7", amountCents: 700 });
  });

  it("returns 404 for a missing order and 400 for a bad id", async () => {
    await request(ctx.app).get("/orders/999").set(USER).expect(404);
    await request(ctx.app).get("/orders/abc").set(USER).expect(400);
  });

  it("creates an order", async () => {
    const res = await request(ctx.app)
      .post("/orders")
      .set(USER)
      .send({ customer: "Ana", amountCents: 1500 })
      .expect(201);
    expect(res.headers.location).toBe(`/orders/${res.body.id}`);
    expect(res.body).toMatchObject({ customer: "Ana", amountCents: 1500, status: "pending" });
  });

  it("rejects an invalid order", async () => {
    await request(ctx.app).post("/orders").set(USER).send({ customer: "", amountCents: -1 }).expect(400);
    await request(ctx.app)
      .post("/orders")
      .set({ ...USER, "Content-Type": "application/json" })
      .send("{bad json")
      .expect(400);
  });

  it("lets an admin delete an order", async () => {
    await request(ctx.app).delete("/orders/3").set(ADMIN).expect(204);
    await request(ctx.app).get("/orders/3").set(USER).expect(404);
  });

  it("forbids a user from deleting an order", async () => {
    await request(ctx.app).delete("/orders/3").set(USER).expect(403);
    await request(ctx.app).get("/orders/3").set(USER).expect(200);
  });

  it("returns 404 when deleting a missing order", async () => {
    await request(ctx.app).delete("/orders/999").set(ADMIN).expect(404);
  });
});

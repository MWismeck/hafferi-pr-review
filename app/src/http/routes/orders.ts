import { Router } from "express";
import { CreateOrder } from "../../application/use-cases/create-order.js";
import { DeleteOrder } from "../../application/use-cases/delete-order.js";
import { GetOrder } from "../../application/use-cases/get-order.js";
import { ListOrders } from "../../application/use-cases/list-orders.js";
import type { OrderRepository } from "../../application/ports/order-repository.js";
import { requireRole } from "../middleware/require-role.js";
import { createOrderSchema, orderIdSchema, pageQuerySchema } from "../schemas.js";

export function ordersRouter(orders: OrderRepository): Router {
  const listOrders = new ListOrders(orders);
  const getOrder = new GetOrder(orders);
  const createOrder = new CreateOrder(orders);
  const deleteOrder = new DeleteOrder(orders);
  const router = Router();

  router.get("/", async (req, res) => {
    const page = await listOrders.execute(pageQuerySchema.parse(req.query));
    res.json({
      data: page.items,
      page: page.page,
      limit: page.limit,
      total: page.total,
      totalPages: page.totalPages,
    });
  });

  router.get("/:id", async (req, res) => {
    const { id } = orderIdSchema.parse(req.params);
    res.json(await getOrder.execute(id));
  });

  router.post("/", async (req, res) => {
    const order = await createOrder.execute(createOrderSchema.parse(req.body));
    res.status(201).location(`/orders/${order.id}`).json(order);
  });

  router.delete("/:id", requireRole("admin"), async (req, res) => {
    const { id } = orderIdSchema.parse(req.params);
    await deleteOrder.execute(id);
    res.status(204).end();
  });

  return router;
}

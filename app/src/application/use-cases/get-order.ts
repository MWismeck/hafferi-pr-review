import { NotFoundError } from "../../domain/errors.js";
import type { Order } from "../../domain/order.js";
import type { OrderRepository } from "../ports/order-repository.js";

export class GetOrder {
  constructor(private readonly orders: OrderRepository) {}

  async execute(id: number): Promise<Order> {
    const order = await this.orders.findById(id);
    if (!order) throw new NotFoundError(`Order ${id} not found`);
    return order;
  }
}

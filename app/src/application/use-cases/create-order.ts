import type { NewOrder, Order } from "../../domain/order.js";
import type { OrderRepository } from "../ports/order-repository.js";

export class CreateOrder {
  constructor(private readonly orders: OrderRepository) {}

  execute(order: NewOrder): Promise<Order> {
    return this.orders.create(order);
  }
}

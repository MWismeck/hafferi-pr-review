import type { Order } from "../../domain/order.js";
import { buildPage, offsetOf, type Page, type PageRequest } from "../../domain/pagination.js";
import type { OrderRepository } from "../ports/order-repository.js";

export class ListOrders {
  constructor(private readonly orders: OrderRepository) {}

  async execute(request: PageRequest): Promise<Page<Order>> {
    const { items, total } = await this.orders.list(offsetOf(request), request.limit);
    return buildPage(items, total, request);
  }
}

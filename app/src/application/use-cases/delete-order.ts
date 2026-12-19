import { NotFoundError } from "../../domain/errors.js";
import type { OrderRepository } from "../ports/order-repository.js";

export class DeleteOrder {
  constructor(private readonly orders: OrderRepository) {}

  async execute(id: number): Promise<void> {
    const deleted = await this.orders.delete(id);
    if (!deleted) throw new NotFoundError(`Order ${id} not found`);
  }
}

import type { OrderRepository } from "../../src/application/ports/order-repository.js";
import type { NewOrder, Order } from "../../src/domain/order.js";

export class InMemoryOrderRepository implements OrderRepository {
  private readonly orders = new Map<number, Order>();
  private nextId = 1;

  async list(offset: number, limit: number): Promise<{ items: Order[]; total: number }> {
    const all = [...this.orders.values()].sort((a, b) => a.id - b.id);
    return { items: all.slice(offset, offset + limit), total: all.length };
  }

  async findById(id: number): Promise<Order | null> {
    return this.orders.get(id) ?? null;
  }

  async create(order: NewOrder): Promise<Order> {
    const created: Order = { ...order, id: this.nextId++, status: "pending", createdAt: new Date() };
    this.orders.set(created.id, created);
    return created;
  }

  async delete(id: number): Promise<boolean> {
    return this.orders.delete(id);
  }

  async seed(count: number): Promise<void> {
    for (let i = 1; i <= count; i++) await this.create({ customer: `customer-${i}`, amountCents: i * 100 });
  }
}

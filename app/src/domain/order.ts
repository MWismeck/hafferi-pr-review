export const ORDER_STATUSES = ["pending", "paid", "cancelled"] as const;

export type OrderStatus = (typeof ORDER_STATUSES)[number];

export interface Order {
  id: number;
  customer: string;
  amountCents: number;
  status: OrderStatus;
  createdAt: Date;
}

export interface NewOrder {
  customer: string;
  amountCents: number;
}

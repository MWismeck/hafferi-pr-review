import { z } from "zod";

export const pageQuerySchema = z.object({
  page: z.coerce.number().int().min(1).default(1),
  limit: z.coerce.number().int().min(1).max(100).default(20),
});

export const orderIdSchema = z.object({
  id: z.coerce.number().int().positive().max(2_147_483_647),
});

export const createOrderSchema = z.object({
  customer: z.string().trim().min(1).max(200),
  amountCents: z.number().int().positive().max(100_000_000),
});

export const fileNameSchema = z.object({
  name: z.string().min(1).max(255),
});

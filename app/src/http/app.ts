import express, { type Express } from "express";
import helmet from "helmet";
import type { Authenticator } from "../application/ports/authenticator.js";
import type { FileStorage } from "../application/ports/file-storage.js";
import type { OrderRepository } from "../application/ports/order-repository.js";
import { authenticate } from "./middleware/authenticate.js";
import { errorHandler } from "./middleware/error-handler.js";
import { filesRouter } from "./routes/files.js";
import { ordersRouter } from "./routes/orders.js";

export interface AppDependencies {
  orders: OrderRepository;
  files: FileStorage;
  authenticator: Authenticator;
}

export function buildApp({ orders, files, authenticator }: AppDependencies): Express {
  const app = express();
  app.disable("x-powered-by");
  app.use(helmet());
  app.use(express.json({ limit: "100kb" }));

  app.get("/health", (_req, res) => {
    res.json({ status: "ok" });
  });

  app.use("/orders", authenticate(authenticator), ordersRouter(orders));
  app.use("/files", authenticate(authenticator), filesRouter(files));

  app.use((_req, res) => {
    res.status(404).json({ error: "Not found" });
  });
  app.use(errorHandler);
  return app;
}

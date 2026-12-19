import path from "node:path";
import { fileURLToPath } from "node:url";
import { buildApp } from "../../src/http/app.js";
import { StaticTokenAuthenticator } from "../../src/infrastructure/auth/static-token-authenticator.js";
import { LocalFileStorage } from "../../src/infrastructure/storage/local-file-storage.js";
import { InMemoryOrderRepository } from "./in-memory-order-repository.js";

export const FILES_DIR = path.join(path.dirname(fileURLToPath(import.meta.url)), "files");
export const ADMIN = { Authorization: "Bearer test-admin" };
export const USER = { Authorization: "Bearer test-user" };

export function createTestApp() {
  const orders = new InMemoryOrderRepository();
  const app = buildApp({
    orders,
    files: new LocalFileStorage(FILES_DIR),
    authenticator: StaticTokenAuthenticator.fromSpec("test-admin:admin,test-user:user"),
  });
  return { app, orders };
}

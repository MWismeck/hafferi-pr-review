import { loadConfig } from "./config.js";
import { buildApp } from "./http/app.js";
import { StaticTokenAuthenticator } from "./infrastructure/auth/static-token-authenticator.js";
import { runMigrations } from "./infrastructure/postgres/migrate.js";
import { createPool } from "./infrastructure/postgres/pool.js";
import { PostgresOrderRepository } from "./infrastructure/postgres/postgres-order-repository.js";
import { LocalFileStorage } from "./infrastructure/storage/local-file-storage.js";

const config = loadConfig();
const pool = createPool(config.DATABASE_URL);
await runMigrations(pool, config.MIGRATIONS_DIR);

const app = buildApp({
  orders: new PostgresOrderRepository(pool),
  files: new LocalFileStorage(config.FILES_DIR),
  authenticator: StaticTokenAuthenticator.fromSpec(config.AUTH_TOKENS),
});

const server = app.listen(config.PORT, () => {
  console.log(`Listening on port ${config.PORT}`);
});

function shutdown(): void {
  server.close(() => {
    void pool.end().then(() => process.exit(0));
  });
}

process.on("SIGTERM", shutdown);
process.on("SIGINT", shutdown);

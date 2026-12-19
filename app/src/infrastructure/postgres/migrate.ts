import { readdir, readFile } from "node:fs/promises";
import path from "node:path";
import type pg from "pg";

export async function runMigrations(pool: pg.Pool, directory: string): Promise<void> {
  const files = (await readdir(directory)).filter((file) => file.endsWith(".sql")).sort();
  for (const file of files) {
    await pool.query(await readFile(path.join(directory, file), "utf8"));
  }
}

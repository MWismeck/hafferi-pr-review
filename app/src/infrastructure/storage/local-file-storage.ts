import { readFile } from "node:fs/promises";
import path from "node:path";
import type { FileStorage, StoredFile } from "../../application/ports/file-storage.js";

const SAFE_NAME = /^[\w-]+(\.[\w-]+)*$/;

export class LocalFileStorage implements FileStorage {
  private readonly root: string;

  constructor(root: string) {
    this.root = path.resolve(root);
  }

  async read(name: string): Promise<StoredFile | null> {
    const filePath = this.resolve(name);
    if (!filePath) return null;
    try {
      return { name, content: await readFile(filePath) };
    } catch (error) {
      if ((error as NodeJS.ErrnoException).code === "ENOENT") return null;
      throw error;
    }
  }

  private resolve(name: string): string | null {
    if (!SAFE_NAME.test(name)) return null;
    const filePath = path.resolve(this.root, name);
    return path.dirname(filePath) === this.root ? filePath : null;
  }
}

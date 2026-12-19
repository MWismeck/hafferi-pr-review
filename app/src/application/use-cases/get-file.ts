import { NotFoundError } from "../../domain/errors.js";
import type { FileStorage, StoredFile } from "../ports/file-storage.js";

export class GetFile {
  constructor(private readonly storage: FileStorage) {}

  async execute(name: string): Promise<StoredFile> {
    const file = await this.storage.read(name);
    if (!file) throw new NotFoundError(`File ${name} not found`);
    return file;
  }
}

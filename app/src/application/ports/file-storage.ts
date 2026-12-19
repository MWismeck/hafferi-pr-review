export interface StoredFile {
  name: string;
  content: Buffer;
}

export interface FileStorage {
  read(name: string): Promise<StoredFile | null>;
}

import { describe, expect, it } from "vitest";
import { LocalFileStorage } from "../../src/infrastructure/storage/local-file-storage.js";
import { FILES_DIR } from "../support/test-app.js";

describe("LocalFileStorage", () => {
  const storage = new LocalFileStorage(FILES_DIR);

  it("reads a file from its root", async () => {
    const file = await storage.read("report.txt");
    expect(file?.content.toString().trim()).toBe("hello");
  });

  it.each(["../outside.txt", "..", "sub/report.txt", "..\\outside.txt", "%2e%2e/outside.txt"])(
    "rejects %s",
    async (name) => {
      expect(await storage.read(name)).toBeNull();
    },
  );

  it("returns null for a missing file", async () => {
    expect(await storage.read("missing.txt")).toBeNull();
  });
});

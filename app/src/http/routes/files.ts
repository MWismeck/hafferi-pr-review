import path from "node:path";
import { Router } from "express";
import type { FileStorage } from "../../application/ports/file-storage.js";
import { GetFile } from "../../application/use-cases/get-file.js";
import { fileNameSchema } from "../schemas.js";

export function filesRouter(storage: FileStorage): Router {
  const getFile = new GetFile(storage);
  const router = Router();

  router.get("/:name", async (req, res) => {
    const { name } = fileNameSchema.parse(req.params);
    const file = await getFile.execute(name);
    res
      .type(path.extname(file.name) || "application/octet-stream")
      .attachment(file.name)
      .send(file.content);
  });

  return router;
}

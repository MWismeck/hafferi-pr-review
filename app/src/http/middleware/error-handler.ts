import type { ErrorRequestHandler } from "express";
import { ZodError } from "zod";
import { ForbiddenError, NotFoundError, UnauthorizedError } from "../../domain/errors.js";

function statusOf(error: unknown): number {
  if (error instanceof ZodError) return 400;
  if (error instanceof UnauthorizedError) return 401;
  if (error instanceof ForbiddenError) return 403;
  if (error instanceof NotFoundError) return 404;
  if ((error as { type?: string }).type === "entity.parse.failed") return 400;
  return 500;
}

export const errorHandler: ErrorRequestHandler = (error, _req, res, _next) => {
  const status = statusOf(error);
  if (status === 500) {
    console.error(error);
    res.status(500).json({ error: "Internal server error" });
    return;
  }
  if (error instanceof ZodError) {
    res.status(400).json({ error: "Invalid request", issues: error.issues });
    return;
  }
  res.status(status).json({ error: error instanceof Error ? error.message : "Bad request" });
};

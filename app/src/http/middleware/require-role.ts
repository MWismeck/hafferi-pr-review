import type { RequestHandler } from "express";
import { ForbiddenError } from "../../domain/errors.js";
import type { AuthenticatedUser, Role } from "../../domain/user.js";

export function requireRole(role: Role): RequestHandler {
  return (_req, res, next) => {
    const user = res.locals.user as AuthenticatedUser | undefined;
    if (user?.role !== role) throw new ForbiddenError(`Requires role ${role}`);
    next();
  };
}

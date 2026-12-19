import type { RequestHandler } from "express";
import type { Authenticator } from "../../application/ports/authenticator.js";
import { UnauthorizedError } from "../../domain/errors.js";

const BEARER = /^Bearer (\S+)$/;

export function authenticate(authenticator: Authenticator): RequestHandler {
  return (req, res, next) => {
    const token = BEARER.exec(req.get("authorization") ?? "")?.[1];
    const user = token ? authenticator.authenticate(token) : null;
    if (!user) throw new UnauthorizedError("Missing or invalid credentials");
    res.locals.user = user;
    next();
  };
}

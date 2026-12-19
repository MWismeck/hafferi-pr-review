import { createHash } from "node:crypto";
import type { Authenticator } from "../../application/ports/authenticator.js";
import { ROLES, type AuthenticatedUser, type Role } from "../../domain/user.js";

function digest(token: string): string {
  return createHash("sha256").update(token).digest("hex");
}

export class StaticTokenAuthenticator implements Authenticator {
  private readonly users = new Map<string, AuthenticatedUser>();

  constructor(tokens: ReadonlyArray<{ token: string; role: Role }>) {
    for (const { token, role } of tokens) this.users.set(digest(token), { role });
  }

  static fromSpec(spec: string): StaticTokenAuthenticator {
    const entries = spec
      .split(",")
      .map((pair) => pair.trim())
      .filter(Boolean)
      .map((pair) => {
        const separator = pair.lastIndexOf(":");
        const token = pair.slice(0, separator);
        const role = pair.slice(separator + 1);
        if (separator <= 0 || !ROLES.includes(role as Role)) {
          throw new Error("AUTH_TOKENS must be a comma-separated list of token:role");
        }
        return { token, role: role as Role };
      });
    return new StaticTokenAuthenticator(entries);
  }

  authenticate(token: string): AuthenticatedUser | null {
    return this.users.get(digest(token)) ?? null;
  }
}

import type { AuthenticatedUser } from "../../domain/user.js";

export interface Authenticator {
  authenticate(token: string): AuthenticatedUser | null;
}

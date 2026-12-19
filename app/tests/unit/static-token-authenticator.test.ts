import { describe, expect, it } from "vitest";
import { StaticTokenAuthenticator } from "../../src/infrastructure/auth/static-token-authenticator.js";

describe("StaticTokenAuthenticator", () => {
  const authenticator = StaticTokenAuthenticator.fromSpec("alpha:admin, beta:user");

  it("maps tokens to roles", () => {
    expect(authenticator.authenticate("alpha")).toEqual({ role: "admin" });
    expect(authenticator.authenticate("beta")).toEqual({ role: "user" });
  });

  it("rejects unknown tokens", () => {
    expect(authenticator.authenticate("gamma")).toBeNull();
  });

  it("rejects an invalid spec", () => {
    expect(() => StaticTokenAuthenticator.fromSpec("alpha:root")).toThrow();
    expect(() => StaticTokenAuthenticator.fromSpec("alpha")).toThrow();
  });
});

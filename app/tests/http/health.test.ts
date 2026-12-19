import request from "supertest";
import { describe, it } from "vitest";
import { createTestApp } from "../support/test-app.js";

describe("health route", () => {
  it("responds without authentication", async () => {
    await request(createTestApp().app).get("/health").expect(200, { status: "ok" });
  });

  it("returns 404 for unknown routes", async () => {
    await request(createTestApp().app).get("/nope").expect(404);
  });
});

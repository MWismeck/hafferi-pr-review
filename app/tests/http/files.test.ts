import request from "supertest";
import { describe, expect, it } from "vitest";
import { USER, createTestApp } from "../support/test-app.js";

describe("files route", () => {
  const { app } = createTestApp();

  it("requires authentication", async () => {
    await request(app).get("/files/report.txt").expect(401);
  });

  it("downloads a file", async () => {
    const res = await request(app).get("/files/report.txt").set(USER).expect(200);
    expect(res.text.trim()).toBe("hello");
    expect(res.headers["content-disposition"]).toContain("report.txt");
  });

  it("returns 404 for a missing file", async () => {
    await request(app).get("/files/missing.txt").set(USER).expect(404);
  });

  it.each(["..%2Foutside.txt", "%2e%2e%2foutside.txt", "..%5Coutside.txt"])(
    "blocks path traversal with %s",
    async (name) => {
      await request(app).get(`/files/${name}`).set(USER).expect(404);
    },
  );
});

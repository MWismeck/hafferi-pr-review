import { describe, expect, it } from "vitest";
import { buildPage, offsetOf } from "../../src/domain/pagination.js";

describe("pagination", () => {
  it("computes the offset of a page", () => {
    expect(offsetOf({ page: 1, limit: 10 })).toBe(0);
    expect(offsetOf({ page: 3, limit: 10 })).toBe(20);
  });

  it("rounds total pages up", () => {
    expect(buildPage([], 21, { page: 1, limit: 10 }).totalPages).toBe(3);
    expect(buildPage([], 20, { page: 1, limit: 10 }).totalPages).toBe(2);
    expect(buildPage([], 0, { page: 1, limit: 10 }).totalPages).toBe(0);
  });
});

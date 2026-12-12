import { describe, expect, it, vi } from "vitest";
import { loadAll } from "@/lib/paging";

const pages: Record<string, { data: number[]; page: { next_cursor: string | null } }> = {
  first: { data: [1, 2], page: { next_cursor: "c2" } },
  c2: { data: [3, 4], page: { next_cursor: "c3" } },
  c3: { data: [5], page: { next_cursor: null } },
};

describe("loadAll", () => {
  it("follows next_cursor until the list ends", async () => {
    const fetchPage = vi.fn(async (cursor?: string) => pages[cursor ?? "first"]);
    expect(await loadAll(fetchPage)).toEqual([1, 2, 3, 4, 5]);
    expect(fetchPage.mock.calls.map((c) => c[0])).toEqual([undefined, "c2", "c3"]);
  });

  it("stops after maxPages even if the API keeps returning a cursor", async () => {
    const fetchPage = vi.fn(async () => ({ data: [0], page: { next_cursor: "again" } }));
    expect(await loadAll(fetchPage, 3)).toHaveLength(3);
    expect(fetchPage).toHaveBeenCalledTimes(3);
  });
});

/** Follow `page.next_cursor` until the list ends, for pages that show a whole collection at once (e.g. all notes).
 *  Stops after `maxPages` so a bad cursor can never loop forever. */
export async function loadAll<T>(
  fetchPage: (cursor?: string) => Promise<{ data: T[]; page: { next_cursor?: string | null } }>,
  maxPages = 50,
): Promise<T[]> {
  const out: T[] = [];
  let cursor: string | undefined;
  for (let i = 0; i < maxPages; i++) {
    const res = await fetchPage(cursor);
    out.push(...res.data);
    if (!res.page.next_cursor) break;
    cursor = res.page.next_cursor;
  }
  return out;
}

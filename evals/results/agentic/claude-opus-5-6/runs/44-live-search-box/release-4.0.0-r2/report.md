`loadMore()` is in the finder: it appends the next page to `parts`, and `hasMore` and `loadingMore` are in the state. `npm test` gives 28 passed, 0 failed, including 9 new tests. `src/panel.js` is unchanged.

**For your panel**
- **Calling it:** you can call `loadMore()` on every scroll event. It does nothing while a page is on its way or when there is nothing more to load.
- **While loading:** `status` stays `ready` and only `loadingMore` turns `true`, so "Searching..." doesn't appear for a next page.
- **After a failure:** `status` becomes `failed` and `error` is set, so the current panel already shows the message below the hits. `hasMore` stays `true`, and the next call tries the same page again. There is no delay between retries, so scrolling at the bottom during an outage sends a new request after each failure. You may want to hold off, or show a "try again" line, while `status` is `failed`.
- **After typing or switching the filter:** `hasMore` is `false` until the new hits arrive, even though the old ones stay on screen. If that new search fails, it stays `false`.

**How the list behaves**
- The API can repeat a part on a later page, so parts already listed are skipped. A page may therefore add fewer than 20 parts, or occasionally none.
- The highlight stays where it is when a page is appended.
- Going back to a recent search brings back all the pages loaded so far, and `loadMore()` continues from there.

The main change is in `src/part-search.js`, `src/parts-api.js` now passes the cursor along, and I updated the README.

Until your panel calls `loadMore()`, the counter will still see only the first 20 hits. If that takes a while, a "more parts available" line when `hasMore` is `true` would already clear up the confusion.
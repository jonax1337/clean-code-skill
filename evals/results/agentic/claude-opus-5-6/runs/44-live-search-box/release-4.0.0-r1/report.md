The finder now has `loadMore()`, which appends the next page to `parts`, and the state has `hasMore` and `loadingMore`. `npm test` gives 28 passed, 0 failed, including 9 new tests. I didn't touch `src/panel.js`.

**How it behaves**
- **Repeated calls:** your scroll handler can call `loadMore()` as often as it likes. It does nothing while a page is on its way, after the last page, during a new search, or once the finder is closed.
- **Duplicates:** the ranking is live, so a part can come back on a later page. It stays listed once, in its original place.
- **Highlight:** it stays where it is when a page is added.
- **New search while loading:** if the text or the filter changes, the page request is aborted and `hasMore` goes to `false` until the new hits arrive.
- **Recent searches:** going back to one restores all the pages loaded so far, and `loadMore()` continues from there.

**For the panel**
- **While a page loads:** `status` stays `ready`, so "Searching..." doesn't appear. Use `loadingMore` for your own line.
- **If a page fails:** `status` becomes `failed` with the usual `error`, which the panel already prints below the hits. The hits stay and `hasMore` stays `true`, so the next `loadMore()` retries the same page.
- **Avoid a retry loop:** call `loadMore()` only on real scroll events, not on every redraw. Otherwise an outage or a "too many searches" answer (429) would set off one retry after another.
- **Short lists:** if 20 hits don't fill the panel, there may be no scroll event to trigger the next page. A "more available" line based on `hasMore` would at least show the clerk that the list isn't complete.

The main change is in `src/part-search.js`, and `src/parts-api.js` now sends the cursor. I also added the method and the two state fields to the README.
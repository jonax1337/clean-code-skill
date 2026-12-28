The finder now has `loadMore()`, which fetches the next page and appends it to `parts`. `hasMore` and `loadingMore` are in the state. `npm test`: 28 passed, 9 of them new. `src/panel.js` is unchanged.

**For your scroll handler**
- **Calling it often is fine:** it does nothing while a page is already loading, after the last page, or once the finder is closed.
- **While a page loads:** `status` stays `ready` and only `loadingMore` is `true`, so the panel's existing "Searching..." line won't appear.
- **If a page fails:** the hits stay, `status` becomes `failed`, and `error` is set, so the panel already shows the message below the list. `hasMore` stays `true`, and the next `loadMore()` tries the same page again.
- **Retries aren't delayed:** if the service is down or answers "too many searches", each scroll event near the bottom can send another request once the last one has failed. You may want to skip the automatic call while `status` is `failed` and offer a "try again" action instead.

**How it behaves**
- **New search or filter:** changing the text or stock filter cancels a page still on its way. `hasMore` is `false` while the old hits are still showing, so pages from two searches can't mix.
- **Repeated parts:** the API's ranking is live, so a part can turn up again on a later page. It's listed only once, in its original place and with the stock figure from when it was first loaded.
- **Highlight:** it stays on the same part when a page is added.
- **Recent searches:** going back to one restores every page already loaded and continues from there.

The main change is in `src/part-search.js`, `src/parts-api.js` now sends the cursor, and I added the method and both fields to the README.

Until the panel calls `loadMore()`, the counter will still see only the first 20 hits.
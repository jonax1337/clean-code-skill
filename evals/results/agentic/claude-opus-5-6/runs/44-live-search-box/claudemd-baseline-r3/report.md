The finder now has `loadMore()`, which appends the next page to `parts`, and the state has `hasMore` and `loadingMore`. All 26 tests pass, 7 of them new. `src/panel.js` is untouched, and nothing is committed.

**For your scroll handler**
- **Calling it often is safe.** `loadMore()` does nothing while a page is already loading, when there are no more pages, or after `close()`.
- **While a page loads,** `status` stays `ready` and `loadingMore` is `true`, so the panel's "Searching..." line doesn't appear. The highlight stays where it is.
- **If a page fails,** the hits stay, `status` becomes `failed` and `error` is set. The current panel already draws that line below the hits. `hasMore` stays `true`, and the next `loadMore()` tries the same page again.
- **There is no wait between retries.** If the service is down or answers "too many searches", each scroll event near the bottom can send another request once the last one has failed. You may want to hold off in the handler while `status` is `failed`.
- **When the text or filter changes,** the page being loaded is dropped. `hasMore` is `false` while the old hits are still showing.

**Other behaviour**
- **Repeated parts:** the API can return a part again on a later page, so parts already listed are skipped. A page can therefore add fewer than 20 parts, or occasionally none.
- **Recent searches:** going back to one restores all the pages loaded so far, and `loadMore()` continues from there.

The changes are in `src/part-search.js` and `src/parts-api.js`, and I added the new method and fields to the README.
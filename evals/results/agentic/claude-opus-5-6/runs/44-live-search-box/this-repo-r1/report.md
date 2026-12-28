The finder now has `loadMore()`, which appends the next page to `parts`, and the state has `hasMore` and `loadingMore`. All 33 tests pass, and the 14 new ones fail against the old source. `src/panel.js` is untouched.

**How it behaves**
- **Calling it:** your scroll handler can call `loadMore()` as often as it likes. It does nothing while a page is on its way, when there are no more hits, or after `close()`.
- **Appending:** the highlight stays where it is. A part that turns up again on a later page is listed once, in its original place with its original price and stock.
- **Changing the search:** if the text or stock filter changes, or the box is cleared, a page still on its way is dropped. `hasMore` stays `false` until the new hits arrive, even though the old ones are still on screen.
- **Going back to a recent search:** all the pages already loaded come back, and `loadMore()` continues from there.

The changes are in `src/part-search.js` and `src/parts-api.js`, and I updated the README.

**For your panel**
- **While loading:** `status` stays `ready` and only `loadingMore` changes, so the panel shows nothing extra until you draw it.
- **When a page fails:** `status` becomes `failed` and `error` is set, so the current panel already shows the message below the hits. `hasMore` stays `true`, and the next `loadMore()` tries the same page again.
- **Repeated failures:** there is no delay between retries, so scrolling near the bottom during an outage or a "too many searches" answer sends a new request after each failure. To avoid that, have the scroll handler skip the call while `status` is `failed`, and offer a "try again" line instead.
- **End of the list:** `hasMore: false` only means "that's everything" when `status` is `ready`. While waiting, loading or after a failed new search, it just means there is nothing to continue from yet.
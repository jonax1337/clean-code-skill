The finder now has `loadMore()`, which appends the next page to `parts`, and the state has `hasMore` and `loadingMore`. All 30 tests pass, 11 of them new. `src/panel.js` is unchanged.

**For your scroll handler**
- You can call `loadMore()` as often as you like. It does nothing when `hasMore` is false, while a page is already loading, or after `close()`.
- `status` stays `ready` while a page loads, so the panel won't show "Searching..." below the list. Use `loadingMore` for that.
- If a page fails, `status` becomes `failed` and `error` is set, which your current panel already prints below the hits. `hasMore` stays true, and the next `loadMore()` retries the same page. There is no delay between retries, so if the API keeps failing, each scroll event near the bottom can send another request.
- `hasMore` is false while a new search is pending, even though the old hits are still on screen.

**How the list behaves**
- **Duplicates:** the API can return a part again on a later page, so parts already in the list are skipped. A page can therefore add fewer than 20 parts, or occasionally none.
- **Highlight:** it stays where it is when a page is appended.
- **Changing the search:** changing the text or filter, or clearing the box, cancels a page that is still loading.
- **Recent searches:** going back to one restores every page loaded so far, and `loadMore()` continues from there.

The main change is in `src/part-search.js`. `src/parts-api.js` now sends the cursor, and I added the new method and state fields to the README. Nothing is committed yet.
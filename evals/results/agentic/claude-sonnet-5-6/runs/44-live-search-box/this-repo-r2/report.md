I added `finder.loadMore()`, which appends the next page to `parts`, and put `hasMore` and `loadingMore` in the state. `npm test` passes, 28 of 28, including the new paging tests. I left `src/panel.js` alone.

**How it behaves**
- Calling it repeatedly from your scroll handler is safe while a page is loading or after the last page: it does nothing.
- `status` stays `ready` while the next page loads, so draw your loading line from `loadingMore`.
- A part that shows up again on a later page is listed only once.
- New text or a changed stock filter aborts the page on its way. A late answer can't get mixed into the new list.
- Going back to a recent search brings back all the pages you had loaded, and you can carry on from there.

**For the panel side**
- **Failed pages:** `status` becomes `failed` with the usual `error` message, the hits stay, and `hasMore` stays `true`. The next `loadMore()` retries, so a scroll handler will retry on every scroll event near the bottom, even after a "too many searches" answer. If that's too eager, skip the call while `status === "failed"` and give the clerk another way to retry.
- **Old hits still on screen:** while a new search is waiting, loading or has failed, the previous hits stay visible but `hasMore` is `false`. Their next page belongs to the old search.

I also updated the README for the new method and state fields. `parts-api.js` now sends the `cursor` parameter.
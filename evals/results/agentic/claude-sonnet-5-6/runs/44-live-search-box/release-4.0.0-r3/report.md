I added `finder.loadMore()`. It appends the next page to `parts`, and the state now has `hasMore` and `loadingMore`. `npm test` passes (23 tests, including 4 new ones). I left `src/panel.js` alone.

**What your scroll handler can rely on:**
- You can call `loadMore()` on every scroll event. It does nothing if a page is already on its way or there are no more.
- While the next page loads, `loadingMore` is `true` and `status` stays `ready`, so the current panel won't draw "Searching..." for it.
- The highlight stays where it was when hits are appended.
- A part that the live ranking repeats on a later page is only listed once.
- `hasMore` is off while a new search is waiting or loading, even though the old hits are still on screen. Changing the text or filter also cancels a page that is still loading.
- Going back to a recent search brings back all the pages you had loaded, and you can carry on from there.

**If loading a page fails**, the hits stay, `status` is `failed` with the usual `error` message, and `hasMore` stays `true`. The next `loadMore()` tries again, so while the service is down or answering "too many searches", continued scrolling sends one request after another (never two at once). If that's too eager, your handler can skip the call while `status === "failed"`, but then give the clerk another way to retry.

**For the panel side:** if a page adds too little to make the list scrollable, or adds only repeats, there may be no further scroll event to trigger the next one.

The changes are in `src/part-search.js` and `src/parts-api.js` (which now sends the `cursor`), and I updated the README's method and state tables. Nothing is committed.
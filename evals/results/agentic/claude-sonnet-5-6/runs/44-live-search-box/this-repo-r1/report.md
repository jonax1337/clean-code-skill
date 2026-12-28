I added `finder.loadMore()`, which appends the next page to `parts`, and put `hasMore` and `loadingMore` in the state. `npm test` passes all 27 tests, including the 8 new ones in `tests/paging.test.js`. `src/panel.js` is unchanged.

**For your panel code**
- You can call `loadMore()` on every scroll event. It does nothing if there's no further page or one is already loading.
- While a page loads, `loadingMore` is `true` and `status` stays `ready`, so the current panel won't also show "Searching...".
- If a page fails, the hits stay, `status` is `failed` with the message in `error`, and `hasMore` stays `true`. **The next scroll event therefore retries.** If the service is down or rate-limiting, continued scrolling sends one request after another (never two at once). If that's too much, show a "try again" line and have your scroll handler skip `failed`.
- `hasMore` is `false` as soon as the clerk changes the search, even though the old hits are still on screen.

**Behavior you might notice**
- A part that turns up again on a later page is listed only once.
- Loading more keeps the highlighted row where it is.
- Going back to a recent search restores every page you had loaded, not just the first 20.
- Moving the highlight to the last row with the keyboard doesn't load more by itself. If your panel doesn't scroll to follow the highlight, keyboard users will stop at the end of the loaded list.

I also updated the method and state tables in the README.
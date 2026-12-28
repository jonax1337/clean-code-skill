I added `finder.loadMore()`, which appends the next 20 hits to `parts`, and `hasMore` and `loadingMore` to the state. `npm test` passes all 23 tests, 4 of them new, and `src/panel.js` is unchanged.

**What your scroll handler can rely on**
- You can call `loadMore()` on every scroll event. It does nothing if a page is already loading or there's nothing more.
- While a page loads, `loadingMore` is `true` and `status` stays `ready`, so the panel won't show "Searching..." for it.
- `hasMore` is `false` while a new search is waiting or running, even though the old hits are still on screen. This stops the old search's next page being loaded after the text has changed.
- Appending keeps the highlighted row. A part that the live ranking repeats on a later page is listed only once.
- Going back to a recent search brings back all the pages you had loaded, and continues from there.

**When a page fails**
The hits stay, `status` becomes `failed` with the error message (your current panel already shows it), and `hasMore` stays `true`. The next `loadMore()` retries the same page.

This means continued scrolling near the bottom sends one retry after another, though never two at once. That includes when the API answers 429 ("too many searches"). If that's a problem, have the handler skip the call while `status` is `failed`, and offer a retry there instead.

I also passed the page cursor through in `src/parts-api.js` and documented the new method and fields in the README.
The finder now has a `loadMore()` that appends the next page to `parts`, and the state has `hasMore` and `loadingMore`. All tests pass, including the new ones in `tests/load-more.test.js`. I didn't touch `src/panel.js`, and I added the method and both fields to the README.

What to expect on the panel side:

- **Calling it:** you can call `loadMore()` on every scroll event. It does nothing if there are no more pages, or if one is already loading.
- **While a page loads:** `status` stays `ready`, so the existing "Searching..." line won't appear. Use `loadingMore` for that.
- **When a page fails:** the hits stay, and `status` becomes `failed` with the usual `error` sentence, which the panel already shows. `hasMore` stays `true`, and the next `loadMore()` retries the same page. That means scrolling near the bottom retries by itself, so if the service is struggling you may want a retry button or a short delay.
- **When the text or filter changes:** `hasMore` goes to `false` until the new hits arrive, even though the old ones are still on screen. A page still loading for the old search is dropped.

The list also behaves sensibly in these cases:

- **Repeated parts:** the API can return the same part on two pages. It is listed only once and keeps its original place, so a page may add fewer than 20 rows.
- **Highlight:** it stays where it is when a page is added.
- **Recent searches:** going back to one restores all the pages already loaded, and you can keep loading from there.

A page can occasionally add few or no rows, and a restored list may already be at the bottom. In both cases no scroll event may follow, so I'd also check "near the bottom and `hasMore`" after each redraw. Skip that check while `status` is `failed`, or it will retry in a loop.
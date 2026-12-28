I added `finder.loadMore()`, which appends the next page to `parts`, and put `hasMore` and `loadingMore` in the state. `npm test` passes (24 tests, 5 of them new), and `src/panel.js` is unchanged.

**What your scroll handler can rely on**
- You can call it on every scroll event. It does nothing if there's no further page or one is already loading.
- While a page loads, `loadingMore` is `true` and `status` stays `ready`, so the panel won't show "Searching..." for it.
- The highlight stays where it is, and parts that the live ranking repeats on a later page are only listed once.
- When the text or stock filter changes, `hasMore` goes `false` until the new hits arrive, even though the old ones are still on screen. A page still loading for the old search is aborted.
- Going back to a recent search brings back all the pages you had loaded and continues from there.

**Watch out for failures on the panel side:** if a page fails, `status` becomes `failed`, `error` is set, the hits stay and `hasMore` stays `true`. The next `loadMore()` retries, so a handler that fires on every scroll will keep retrying, one request at a time, while the clerk is near the bottom. That includes after a "too many searches" (429) answer. If you don't want that, have the handler hold off while `status` is `failed`, and give the clerk another way to retry.

I also let `searchParts` in `src/parts-api.js` accept a `cursor`, and documented the new method and state fields in the README.
The finder now has `loadMore()`, which appends the next page to `parts`, and the state has `hasMore` and `loadingMore`. All 31 tests pass. The 12 new ones fail without the change. `src/panel.js` is untouched, the README is updated, and nothing is committed.

**What it does**
- **Scroll handler:** you can call `loadMore()` on every scroll event. It does nothing when there is no next page or one is already loading.
- **Repeated parts:** the API can return a part again on a later page. It stays listed once, in its original place with the price and stock shown first.
- **Highlight:** it stays where it is when a page is appended.
- **New text or filter:** a page still loading is dropped. The old hits stay on screen as before, but `hasMore` is `false` until the new hits arrive, so the old list can't be extended by mistake.
- **Recent searches:** going back to one restores all the pages already loaded, and you can carry on from there.

**For your panel work**
- **While a page loads:** `status` stays `ready`, so the panel won't show "Searching..." until you draw something for `loadingMore`.
- **When a page fails:** `status` becomes `failed` with the usual `error`, which the panel already prints below the hits. `hasMore` stays `true`, and the next `loadMore()` retries the same page.
- **Retries have no delay:** if the service is down or answers 429 (too many searches), scrolling near the bottom sends a new request as soon as the last one has failed. You may want to stop calling it on `failed` and offer a "try again" instead.
- **Little or nothing to scroll:** a tall screen may show all 20 hits without a scrollbar, and a page of only repeats adds no lines. No scroll event fires in either case, so also check whether you're near the bottom after drawing. Skip that check on `failed`, or it will retry in a loop.
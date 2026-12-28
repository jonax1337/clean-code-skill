I added `finder.loadMore()`, which appends the next 20 hits to `parts`, and put `hasMore` and `loadingMore` in the state. All 23 tests pass, including 4 new ones, and `src/panel.js` is unchanged. I haven't run it against the real parts API.

What matters for your panel side:

- **Calling it:** you can call it on every scroll event. It does nothing if there's no next page or one is already loading.
- **While a page loads:** `status` stays `ready` and `loadingMore` is `true`, so draw the bottom spinner from `loadingMore`.
- **While a new search is waiting or running:** `hasMore` is `false`, even though the old hits are still on screen, so scrolling can't mix pages from two searches.
- **If a page fails:** `status` becomes `failed` with the usual `error`, which your current `panelLines` already shows below the list. The hits stay and `hasMore` stays `true`, so the next scroll tries again. After a "too many searches" (429) answer, continued scrolling will keep sending requests, one at a time. If that's a problem, have the scroll handler skip `loadMore()` while `status` is `failed` and offer a manual retry.

I also handled these:

- **Repeated parts:** the ranking can shift between pages, so a SKU already in the list isn't added again.
- **Highlight:** it stays where it is when a page is appended.
- **Recent searches:** going back to one restores all the pages you had loaded and continues from there.

The changes are mainly in `src/part-search.js`, with the cursor parameter added in `src/parts-api.js` and the new method and fields described in the README. Nothing is committed.
I added `loadMore()` to the finder. It appends the next page to `parts`, and the state now has `hasMore` and `loadingMore`. All 27 tests pass, 8 of them new. `src/panel.js` is untouched, and nothing is committed.

**For your panel side**
- **Calling it:** you can call `loadMore()` on every scroll event. It does nothing if there are no more pages, a page is already loading, or the finder is closed.
- **While a page loads:** `loadingMore` is true and `status` stays `ready`, so the panel's "Searching..." line doesn't appear. The highlight stays where it is.
- **If a page fails:** `status` becomes `failed` with the usual `error` sentence, which your panel already draws. The hits stay and `hasMore` stays true, so the next call retries the same page. There's no delay between retries, so call it from actual scroll events, not from every redraw.
- **During a new search:** `hasMore` is false until the new hits arrive, even though the old ones are still on screen. Changing the text or filter also cancels a page that is still loading.

**Other behaviour**
- **Repeated parts:** the API can return the same part again on a later page. It is listed once, in its original position.
- **Short pages:** because of that, a page can add fewer than 20 parts, or in rare cases none. If the list doesn't grow, someone already at the very bottom may need to scroll up a little to trigger the next page.
- **Recent searches:** going back to one restores all the pages loaded so far, and `loadMore()` continues from there.

The main change is in `src/part-search.js`, with cursor support added in `src/parts-api.js`. I also added the new method and state fields to the README.
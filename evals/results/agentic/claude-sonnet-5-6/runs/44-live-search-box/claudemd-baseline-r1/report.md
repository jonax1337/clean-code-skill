I added `finder.loadMore()`, which appends the next page to `parts`, and the state now has `hasMore` and `loadingMore`. `npm test` passes (25 tests, 6 of them new), and `src/panel.js` is unchanged.

**How it behaves from your scroll handler**
- You can call it on every scroll event. It does nothing while a page is already loading, when there are no more pages, or while a new search is pending.
- It skips parts already in the list, since the live ranking can repeat them across pages. The highlight stays where it was.
- A new search, a filter change, `clear()` or `close()` aborts a page that's still loading.
- Going back to a recent search brings back all the pages you had loaded, and you can keep paging from there.

**For your panel side**
- **A failed page needs drawing:** `status` stays `ready`, `hasMore` stays `true`, and the message is in `state.error`. `panelLines` only shows errors when `status` is `failed`, so as things stand the clerk would see nothing.
- **Retries:** after a failure, `loadMore()` ignores calls for 2 seconds, so scrolling can't flood the API, especially after a "too many searches" (429) answer. No retry happens by itself; the next call after the pause does it. The 2 seconds is my choice (`RETRY_PAUSE_MS` in `src/part-search.js`), so change it if you like.
- **Short pages:** because repeats are skipped, a page can add fewer than 20 parts, or occasionally none. If your handler only fires on actual scrolling, the clerk may need to scroll again to get the following page.

I also added `cursor` support in `src/parts-api.js` and documented the new method and fields in the README.
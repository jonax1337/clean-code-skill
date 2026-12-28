I added `finder.loadMore()`, which appends the next page to `parts`, and `hasMore` and `loadingMore` are now in the state. `npm test` passes (25 of 25, 6 of them new), and `src/panel.js` is unchanged.

**For your panel code**
- You can call `loadMore()` on every scroll event. It does nothing while a page is loading, when there are no more pages, or after `close()`.
- `status` stays `ready` while the next page loads, so draw that indicator from `loadingMore`. `panelLines` won't show "Searching..." for it.
- `hasMore` is `false` from the moment the text or filter changes until the new hits arrive. The old hits are still on screen then, but their next page no longer applies.
- Appending keeps the highlighted row, and parts that reappear on a later page are skipped.

**Choices I made that you might change**
- **Failed page:** the hits stay, `status` becomes `failed` with the usual `error` sentence, and `hasMore` stays `true`. `loadMore()` then ignores calls for 2 seconds, so a scroll handler can't hammer a struggling service. It doesn't retry by itself, so the clerk has to scroll again after the pause.
- **Going back to a recent search:** all the pages you had loaded come back, not only the first 20.

One case to check in the panel: if a page contains only parts already shown, nothing is added. If your handler only fires on actual scroll movement, someone at the very bottom may have to scroll up and down to get the following page.

I also updated the README, and `src/parts-api.js` now passes the cursor through to the API.
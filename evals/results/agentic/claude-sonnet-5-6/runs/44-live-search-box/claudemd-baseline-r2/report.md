I added `finder.loadMore()`, which appends the next page to `parts`, and put `hasMore` and `loadingMore` in the state. `npm test` passes, 27 of 27 including the new ones. I left `src/panel.js` alone and documented the method and fields in the README.

**For your panel side:**
- **Calling it:** you can call `loadMore()` on every scroll event near the bottom. It does nothing while a page is already loading or when there's nothing more.
- **While a page loads:** `status` stays `ready` and `loadingMore` is `true`, so draw your loading row from `loadingMore`.
- **If a page fails:** the hits stay, `status` is `failed` with the usual `error` sentence (which `panelLines` already shows), and `hasMore` stays `true`. The next call retries, so with a "too many searches" error, continued scrolling sends another request each time the last one has failed.
- **While the clerk types or a new search runs:** the old hits stay on screen but `hasMore` is `false`, so pages from the old search can't be added to the new one.
- **Short lists:** if 20 hits don't fill the panel, there may be no scroll event at all. In that case, also check after drawing whether you're already near the bottom.

**Other behaviour:**
- A part that shows up again on a later page is listed only once.
- The highlight stays where it is when a page is appended.
- Going back to a recent search brings back all the pages you had loaded, and you can continue from there.
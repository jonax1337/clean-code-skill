I added `finder.loadMore()`, which appends the next page to `parts`, and put `hasMore` and `loadingMore` in the state. `npm test` passes (24 of 24, including new tests for paging), and `src/panel.js` is unchanged.

**What the panel can rely on**
- **Calling it on scroll:** it does nothing while a page is already loading or when there's nothing more, so you don't need your own guard.
- **New searches:** typing, switching the stock filter or clearing aborts a page that's still loading. `hasMore` stays off until the new results are in, even though the old hits are still on screen.
- **Repeated parts:** the ranking is live, so a later page can repeat a part. Repeats are skipped, which means a page can add fewer than 20 rows, or none.
- **Going back to a recent search:** it returns with all the pages you had loaded, and can carry on from there.
- **Highlight:** appending a page leaves it where it is.

**Failed pages, to handle in the panel**
If loading a page fails, the hits stay, `status` becomes `failed` with the usual `error` sentence, and `hasMore` stays on. The next `loadMore()` tries again.

That means a scroll handler will retry on every scroll event near the bottom, one request at a time. If the service is down or answering "too many searches", that's a lot of requests. You could skip the automatic call while `status === "failed"` and offer a "try again" line that calls `loadMore()`.

I also passed the cursor through in `src/parts-api.js` and added the method and the two fields to the README.
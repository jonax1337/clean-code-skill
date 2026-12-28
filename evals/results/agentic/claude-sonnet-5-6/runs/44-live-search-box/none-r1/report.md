I added `finder.loadMore()`, which appends the next page to `parts`, and put `hasMore` and `loadingMore` in the state. `npm test` passes all 25 tests, 6 of them new ones in `tests/load-more.test.js`. I left `src/panel.js` as it is.

**How it behaves**
- Your scroll handler can call it on every event. It does nothing while a page is already loading, when there's no further page, or unless `status` is `ready`.
- The highlight stays where it is when a page is appended.
- A part that turns up again on a later page is listed only once.
- Changing the text or stock filter, clearing or closing aborts a page that's still loading.
- Going back to a recent search brings back all the pages you had loaded for it.

I also made the small change in `src/parts-api.js` to send the cursor, and updated the README.

**For your panel code**
- **A failed page doesn't set `status: "failed"`.** `status` stays `ready`, `hasMore` stays `true` and `error` holds the message. `panelLines` only shows `error` when the status is `failed`, so you'll need to draw it yourself at the bottom of the list.
- **Retries:** after a failure, the next `loadMore()` tries again. While someone keeps scrolling near the bottom during an outage or a "too many searches" response, that means one request after another. If that's a problem, have the handler skip the call while `error` is set and offer a retry instead.
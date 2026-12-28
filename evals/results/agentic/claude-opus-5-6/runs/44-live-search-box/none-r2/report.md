`finder.loadMore()` is in: it appends the next page to `parts`, and the state now has `hasMore` and `loadingMore`. All 25 tests pass, including the new ones for this. `src/panel.js` is untouched.

For your panel side:

- **Calling it:** you can call it on every scroll event. It does nothing while a page is already on its way or when there is nothing more to load.
- **While a page loads:** `loadingMore` is `true` and `status` stays `ready`, so the panel's "Searching..." line doesn't appear. You'll need to draw your own line for this.
- **If a page fails:** the hits stay, `status` becomes `failed` and `error` holds the sentence, which the panel already shows below the list. `hasMore` stays `true`, and the next `loadMore()` retries the same page. If the service is down, every scroll near the bottom will therefore send another request, so you may want to hold off while `status` is `failed`.
- **When the text or filter changes:** `hasMore` goes to `false` until the new hits arrive, even though the old ones are still on screen. Any page still loading is aborted.

Some behaviour you might not expect:

- **Repeated parts:** a part that turns up again on a later page is skipped, so each SKU appears once. A page can therefore add fewer than 20 parts, or in rare cases none. If none are added, the list doesn't grow, and the clerk has to scroll again to get the next page.
- **Highlight:** it stays where it is when a page is appended.
- **Recent searches:** going back to one brings back all the pages loaded so far, and `loadMore()` continues from there.

I also added the method and both fields to the README. Until your panel change is in, the counter will still see only the first 20 hits.
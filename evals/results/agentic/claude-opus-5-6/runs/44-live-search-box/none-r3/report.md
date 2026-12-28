The finder now has a `loadMore()` that appends the next page to `parts`, and the state has `hasMore` and `loadingMore`. All tests pass, including new ones for this, and `src/panel.js` is unchanged.

For your panel side:

- **Calling it:** you can call `loadMore()` on every scroll event. It does nothing when there is no next page or one is already on its way.
- **While a page loads:** `status` stays `ready` and only `loadingMore` is true, so the existing "Searching..." line doesn't appear. The highlight stays where it is.
- **If a page fails:** the hits stay, `status` becomes `failed` and `error` is set, so your panel already shows the message below the list. `hasMore` stays true, and the next `loadMore()` tries the same page again. That means continued scrolling during an outage keeps retrying, so add a delay in the handler if you don't want that.
- **When the search changes:** as soon as the text or filter changes, `hasMore` and `loadingMore` go false and any page still loading is dropped. `hasMore` is set again once the new hits arrive.

Two things happen inside the finder:

- **Repeated parts:** the API's ranking is live, so a part can turn up again on a later page. Those repeats are skipped, so a page can add fewer than 20 parts. In the rare case that it adds none, the list doesn't grow, so check again whether you're near the bottom after each load instead of relying only on scroll events.
- **Recent searches:** going back to a recent search brings back every page loaded so far, and `loadMore()` continues from there.

I also added the method and the two state fields to the README. Nothing is committed yet.
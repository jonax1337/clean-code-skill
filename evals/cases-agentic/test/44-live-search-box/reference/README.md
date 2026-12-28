# part-finder

Search-as-you-type for spare parts, used at the counter of the bicycle workshops. This package holds the search
itself and the text of the result panel. It knows nothing about the screen it runs on: the counter app passes in
`fetch` and, in tests, the timers.

```js
import { createPartFinder, panelLines } from "part-finder";

const finder = createPartFinder({ fetch, baseUrl: "https://parts.example/api" });
finder.subscribe((state) => draw(panelLines(state)));
finder.input("brake pad");
```

## Methods

| Method | What it does |
| --- | --- |
| `input(text)` | The text in the box changed. Searches after a pause of 250 ms, or shows the hits at once when the same search was made recently. Fewer than two characters empty the list. |
| `setInStockOnly(flag)` | Switches the stock filter and repeats the current search right away. |
| `loadMore()` | Appends the next page to the hits. Does nothing when there is none or when it is already on its way, so it can be called on every scroll event. After a failure the next call tries the same page again. |
| `moveHighlight(step)` | Moves the highlight down (`1`) or up (`-1`) and stops at both ends. |
| `highlightedPart()` | The highlighted part, or `null`. |
| `clear()` | Empties the box and the list. |
| `close()` | The panel is gone for good: nothing is requested and no subscriber is called any more. |
| `getState()` | The current state. |
| `subscribe(listener)` | Calls the listener with every new state; returns a function that unsubscribes. |

## State

| Field | Meaning |
| --- | --- |
| `query` | The text in the box, as typed. |
| `inStockOnly` | Whether the stock filter is on. |
| `status` | `idle` (nothing to search for), `waiting` (for a pause in typing), `loading`, `ready` or `failed`. |
| `parts` | The hits in the order of the API, each SKU once. |
| `highlighted` | Index of the highlighted hit, `-1` for none. It goes back to `-1` when other hits replace the list. |
| `hasMore` | Whether `loadMore()` can add more hits. `false` while a new search is waiting or running. |
| `loadingMore` | Whether the next page is on its way. `status` stays `ready` meanwhile, also when the page fails. |
| `error` | Why the last request failed, as a sentence for the clerk; `null` as soon as there is a new attempt. |

A state object is a snapshot. The app compares snapshots to decide what to redraw, so one that was handed out never
changes afterwards, and neither does its `parts` array.

Hits stay on the screen until there are others to show: while the clerk is typing, while a search is running, and also
when a request fails.

Once the text or the filter changes, or the box is cleared or closed, the request that is still under way is obsolete.
It is aborted, and whatever still comes back from it is ignored.

## Parts API

`GET {baseUrl}/parts`

| Parameter | Notes |
| --- | --- |
| `q` | The search text. |
| `in_stock` | `1` for parts in stock only, otherwise left out. |
| `limit` | Parts per page, at most 20. |
| `cursor` | Where to go on, taken from `next_cursor` of the page before. A cursor only works together with the `q`, `in_stock` and `limit` it was issued for; anything else is answered with `400`. |

```json
{
  "items": [{ "sku": "BP-1102", "name": "Brake pad, organic", "price_cents": 1290, "stock": 14 }],
  "next_cursor": "djE6MjA+"
}
```

`next_cursor` is `null` on the last page. The ranking is live: when stock or sales figures change between two
requests, a part from one page can turn up again on the next.

## Tests

    npm test

The tests use the scripted `fetch` and the manual timers in `tests/support.js`, so nothing touches the network or waits.

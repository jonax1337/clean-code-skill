# potting-shed-stock

Stock levels for the garden centre's shop. The depot sends us pots, soil and plants several times a day. This
service reads the depot's goods receipts every 15 minutes, books them into our stock and prints a shelf label for
every line, so the pallet can go straight from the truck to the shelf.

    DEPOT_URL=https://depot.example DEPOT_KEY=... npm start

## API

The tills and the stockroom tablet use this API. Bodies are JSON, errors are `{ "error": "<message>" }`.

| Route | Answer |
| --- | --- |
| `GET /stock` | All stock levels, `{ "levels": { "<sku>": <quantity> } }`. |
| `GET /stock/<sku>` | One level, `{ "sku", "quantity" }`, or 404 for a product we never received. |
| `GET /sync` | `{ "intervalMinutes", "lastRun" }`. `lastRun` is the most recent finished sync run: `startedAt`, `finishedAt`, `outcome` (`ok` or `failed`), `receipts` (how many were booked) and `error`. It is `null` until a run has finished. |
| `POST /sync` | Runs the sync now and answers like `GET /sync` when it is done, or 502 if the run failed. If a run is already in progress, it waits for that one instead of starting another. |

## How the sync works

- `src/depot-client.js` reads receipts from the depot, oldest first, in pages. Receipt numbers only ever go up,
  so we ask for everything after the last number we booked.
- `src/receipt-sync.js` is one run: read the new receipts, book each one, print its labels.
- `src/sync-runner.js` starts runs, one at a time, and keeps the last run and the count of failures. Scheduled and
  manual runs both go through it.
- `src/scheduler.js` asks for a run every 15 minutes, counted from the end of the previous scheduled one.
- `src/stock-store.js` keeps the levels and the last booked number together in one JSON file.
- `src/app.js` puts the parts together and answers requests; `src/server.js` is the HTTP layer around it.

What the shop relies on:

- Every receipt is booked once and its labels are printed once. Staff restock by label, so a second set of labels
  means a second trip and a wrong count.
- A failed run books nothing twice either. The next run carries on after the last booked receipt.
- Three failed runs in a row page whoever is on call. A single failure is only logged, the depot restarts nightly.
- Stopping the service (`app.close()`) lets a run that has started finish before the store is closed. No receipt is
  left booked without its labels.

The depot gives every customer one reader. If a second read starts while another one is still paging, the depot
drops both with a 409.

## Tests

    npm test

The tests drive the app with the fakes in `test/support/`: a depot that can be held or taken down, a printer that
remembers its labels, and timers that only fire when told to. Nothing waits and nothing touches the network.

# workorder-panel

The state behind the work order screen of the maintenance app: a board with all open orders, and next to it a panel
with the comments on the selected one. There is no framework and no DOM in here. The UI subscribes to the stores and
renders whatever `getState()` returns.

- `src/thread.ts`: `ThreadStore`, the comments of one work order and the composer below them.
- `src/board.ts`: `BoardStore`, the list of orders with their comment badges.
- `src/composer.ts`: what the UI derives from the thread state (title, status line, whether Send is enabled).
- `src/drafts.ts`: unsent text per order, in the browser's storage.
- `src/poller.ts`: refreshes the open thread every 20 seconds.
- `src/api.ts`: the HTTP client. Requests time out after 10 seconds.

## Behaviour to keep in mind

- What people type is theirs. The text of a comment is in the composer or in the thread, and a send that did not work
  leaves it in the composer, so pressing Send again is the retry.
- A comment is in the thread as soon as it is sent, with `pending: true` until the server has confirmed it. Several can
  be pending at once. One that fails goes back to the composer, below anything typed there in the meantime.
- Drafts are saved per order. Closing the panel and opening it again (a new `ThreadStore`) brings the text back.
- The badge on the board and the title of the open panel show the same number.

## Comments API

| Call | Notes |
| --- | --- |
| `GET /orders/{id}/comments` | The newest 50 comments, oldest first, and `total`, the number of all comments. |
| `POST /orders/{id}/comments` | Takes `body` and `clientKey` and returns the new comment. When a comment with this `clientKey` exists already, that one is returned and nothing is created, so a send whose answer got lost can be repeated with the same key. |

Every comment carries the `clientKey` it was sent with, or `null` when it was written in the back office.

## Setup and tests

```
npm install
npm test            # node --test
npm run typecheck   # tsc --noEmit
```

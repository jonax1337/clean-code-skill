# running-order

A small terminal editor for the running order of a radio show: what goes on air, in which order, and for how
long. The producer keeps it open during the broadcast and changes the plan as the evening goes.

```
npm start -- shows/late-shift.json [playout.log]
```

## Commands

| Command | What it does |
| --- | --- |
| `show` | Print the running order with planned times |
| `add <kind> <m:ss> <title>` | Add a segment after the selected one, or at the end |
| `remove <id> [<id> ...]` | Remove one or more segments |
| `move <id> up\|down` | Move a segment by one place |
| `rename <id> <title>` | Change a segment's title |
| `length <id> <m:ss>` | Change a segment's planned length |
| `select <id>` | Select the segment that `add` inserts after |
| `opener` | Put the hour opener (jingle, news, weather) at the top |
| `undo` | Take back the last change to the running order; again to go back further |
| `help` | List the commands |

Kinds are `music`, `talk`, `news` and `jingle`.

## How it works

One line of input is one command. `src/session.ts` looks it up in the table in `src/commands.ts`, and the
command dispatches actions to the store (`src/store.ts`). All state changes go through the reducer in
`src/state.ts`, which returns the same state object when an action changes nothing.

The state holds three kinds of things:

- `segments` is the running order itself, the producer's work.
- `selectedId` is the cursor. Moving it does not change the show.
- `airedAt` is what the studio's playout system reported as broadcast. It is a record of what happened, and the
  royalty statement is made from it.

The playout system runs on its own and appends to its log while the producer is typing. The editor catches up
with that log before each command (`src/playout.ts`). Playout knows a segment by its id only, so an id is never
given out twice, not even when its segment is gone from the running order.

The show file is saved after every change (`src/show-file.ts`), so a crashed laptop loses nothing.

`undo` (`src/history.ts`) goes back by whole commands and restores `segments` only: what playout reported stays,
and the ids of undone segments stay used up.

## Setup and tests

```
npm install
npm test            # node --test
npm run typecheck   # tsc --noEmit
```

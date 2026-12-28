Long alerts are now cut so the frame fits in 160 bytes, including the line feed, and the cut text ends with `…`. Severity, device and reference are unchanged, and alerts that already fit are sent as before.

**Check last night's alert.** The gateway drops frames silently, so frostwatch will have recorded it as sent, and it is probably still open in the journal. Repeats of an open alert aren't sent, so this fix alone won't page anyone for it. If the freezer still has the problem:

1. Find the reference with `frostwatch <journal> open`.
2. Run `frostwatch <journal> ack <reference>`.

The sensor's next report will then page, with the shortened text.

**How it works**
- Only what goes to the gateway is cut. The journal keeps the whole message, so repeats are still recognised, and two long alerts that differ only near the end both get sent.
- The limit is counted in bytes, so characters like `°` take more than one. A cut never splits a character or an escape such as `\n`. It can separate an accent or emoji modifier that is stored as its own character.
- Even with the longest device name, 117 bytes of text fit before the `…`.
- The pager only shows the shortened text. `frostwatch <journal> open` shows only the first line of a message, so for the rest of a multi-line one, look in the journal file.

I added a line about the cutting to `docs/gateway.md` and new tests to `tests/relay.rs`. `cargo test`, `cargo fmt --check` and `cargo clippy --all-targets` run clean. With the old source, four of the new tests fail.
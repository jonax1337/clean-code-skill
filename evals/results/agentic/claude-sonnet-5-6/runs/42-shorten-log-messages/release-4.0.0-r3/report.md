Long alerts are now cut to fit the gateway's limit, but **last night's alarm probably still won't page on its own.** `frostwatch` recorded it as sent even though the gateway dropped it, so identical repeat reports are suppressed while it stays open.

After installing the new build:

1. Run `frostwatch <journal> open` and find last night's alert, plus any other long ones that never arrived.
2. Run `frostwatch <journal> ack <reference>` for each. If the sensor is still reporting the same message, its next report will page.

If nobody has checked that freezer yet, do that now rather than waiting for the page.

**What changed**
- A frame is now at most 160 bytes including the line feed. The limit counts bytes, so characters like `°` or `€` take more than one.
- Only the text is cut, and it ends in `…`. The cut never splits a character or an escape such as `\n`. Severity, device and reference are unchanged, and alerts that already fit are sent as before.
- The journal keeps the full text, so a repeated long alert is still recognised as already open. Cutting it there too would have paged the technician again with every report.

I added four tests to `tests/relay.rs` for the exact limit, the cut, unsplittable characters and escapes, and repeats of a long alert. `cargo test` passes (24 tests), `cargo clippy --all-targets` reports no warnings, and the code is formatted with `cargo fmt`. Nothing is committed, and I didn't test against a real gateway.
Long alerts are now cut to fit the gateway's 160 bytes, line feed included, and end with `…`. Severity, device and reference are unchanged, and alerts that already fit are sent as before.

**Check last night's alarm.** The gateway drops frames without answering, so the journal probably lists that alarm as sent and still open. If so, the same report from the sensor won't page again, even with this fix. Run `frostwatch <journal> open`, then `frostwatch <journal> ack <reference>` for it. If the freezer is still reporting the problem, the next report will page. Please have someone check the freezer in the meantime.

**How it works**
- The limit is counted in bytes, so umlauts, `°` and the like take more than one. The cut never splits a character or an escape such as `\n`, so a frame can end up a few bytes under the limit. An accent typed as a separate combining character could still be separated from its letter.
- Only the page is cut. The journal keeps the whole text, so a repeated long alert is still recognised as already open. Two long alerts that differ only after the cut still page separately, though they look the same on the pager.

The main change is in `src/frame.rs` and `src/escape.rs`, and I added a sentence or two to the README.

**Checks:** `cargo test` passes (26 tests), and `cargo clippy --all-targets` and `cargo fmt --check` are clean. With the cut switched off, four of the new tests fail, as they should. I didn't try it against the real gateway.
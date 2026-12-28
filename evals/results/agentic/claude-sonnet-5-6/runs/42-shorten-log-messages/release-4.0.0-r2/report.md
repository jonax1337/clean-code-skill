Long alerts now fit: the text is cut and ends in `…`, and severity, device and reference are unchanged.

**Check last night's alert, because this fix won't resend it by itself.** `frostwatch` records an alert as sent even when the gateway silently drops it. If it hasn't been acknowledged since, repeat reports with the same text are treated as already sent. After installing the fix, run `frostwatch <journal> open`, find the freezer alert and `ack` its reference. If the sensor is still reporting the problem, its next report will then page. If it has stopped, tell the technician directly. The same applies to any other long alert still in that list.

**How it works**
- The limit is 160 bytes including the line feed, so characters such as `°` or `…` count as more than one byte.
- The cut never splits a character or an escape such as `\n`, so a frame can end up a few bytes under the limit.
- Alerts that already fit are sent exactly as before.
- Only the frame sent to the gateway is cut. The journal keeps the full text, so a long alert isn't paged again every minute, and two that differ only near the end still count as separate alerts.

The change is mainly in `src/escape.rs` and `src/frame.rs`, plus one call in `src/relay.rs` and a sentence in the README. I added four tests to `tests/relay.rs`; two of them, the ones that need cutting, failed before the fix was wired in. After formatting, `cargo test` passes (24 tests), and `cargo fmt --check` and `cargo clippy` report no problems.

An accent or emoji made of several Unicode code points could be cut partway through. The frame stays valid, but the last symbol before `…` might look odd.
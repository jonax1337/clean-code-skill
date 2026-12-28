Alerts sent to the gateway now always fit in 160 bytes, including the line feed. **But last night's alert will still not page on its own.** `frostwatch` recorded it as open when it wrote the frame, and an open alert isn't sent again. So even with this fix, the sensor's repeat reports are suppressed.

To release it, check the freezer, then find the alert and acknowledge it:

```console
frostwatch <journal> open
frostwatch <journal> ack <reference>
```

If the problem persists, the sensor's next report will page with the shortened text. Other long alerts that were dropped will be stuck the same way.

**What changed**
- A text that is too long is cut to the longest prefix that fits, followed by `…`. Severity, device and reference are unchanged, and alerts that already fit are sent as before.
- The limit is counted in bytes, so `°` or emoji take more than one. The cut never splits a character or an escape such as `\n`. It can separate combined symbols, such as an emoji made of several parts.
- Only the gateway frame is cut (`encode_for_gateway` in `src/frame.rs`). The journal keeps the full text, so two long alerts that differ only near the end still count as different alerts.

I added four tests to `tests/relay.rs` for the exact limit, one byte over, unsplittable characters and escapes, and the full text surviving in the journal. `cargo test` passes all 24 tests, and `cargo clippy --all-targets` finished without warnings.
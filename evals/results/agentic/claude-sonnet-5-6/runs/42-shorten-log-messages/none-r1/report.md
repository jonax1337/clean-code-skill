Long alerts are now cut to fit the gateway's 160 bytes, ending in `…`. `cargo test` and `cargo fmt --check` pass.

**Check last night's alert now.** The journal records an alert as sent even if the gateway drops it. So if it's still open there, the sensor's repeat reports are suppressed and this fix won't send it by itself. Find its reference with `frostwatch <journal> open`, then run `frostwatch <journal> ack <reference>`. The next report will page, with the shortened text. Do the same for any other long alert that never arrived.

**How the cut works**
- Severity, device and reference are never touched, and alerts that already fit go out exactly as before.
- The limit is counted in bytes, including the line feed, after escaping. A character like `°` or an escape like `\n` is never split in half.
- Only the frame sent to the gateway is shortened (`encode_for_gateway` in `src/frame.rs`). The journal keeps the full text, so two long alerts that differ only near the end still page separately.

The catch is that those two pages can look identical on the pager, apart from the reference. The full text is in the journal, but `open` shows only its first line.

I added tests to `tests/relay.rs` for the exact limit, one byte over it, multi-byte characters and escapes, and the full text surviving in the journal. Nothing is committed.
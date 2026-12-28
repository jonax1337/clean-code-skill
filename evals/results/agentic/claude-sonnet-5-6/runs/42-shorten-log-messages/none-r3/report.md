Long alerts are now cut to fit the gateway's limit, with `…` at the end of the text. `cargo test` passes.

**Check last night's alert.** The journal records an alert as sent even when the gateway silently drops it, so it is probably still listed as open. If so, raising the same alert again **won't page anyone**, even with this fix. To resend it:

1. Run `frostwatch <journal> open` to find its reference.
2. Run `frostwatch <journal> ack <reference>`.
3. Raise it again with the full text. `open` shows only the first line, so for a multi-line message, take the text from the source or the journal file.

Any other long alerts still open there are in the same position.

**How the cut works**
- A frame can now be at most 160 bytes including the line feed. Severity, device and reference are never changed, and alerts that already fit are sent as before.
- The limit counts bytes, so characters like `°` take more than one. The cut never splits a character or an escape such as `\n`, so a cut frame can be a few bytes under the limit.
- Only the frame sent to the gateway is cut (`encode_for_gateway` in `src/frame.rs`). The journal keeps the full text, so repeats of a long alert are still recognised, and two alerts that differ only after the cut stay separate.

I added four tests to `tests/relay.rs`, covering the exact limit, one byte over, multi-byte characters and escapes, and repeating a long alert. Nothing is committed.
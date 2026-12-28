Alerts sent to the pager gateway now always fit its limit of 160 bytes, including the line feed. If the text is too long, it is cut and ends in `…`. All 25 tests pass, and the format check and clippy are clean. I haven't tried it against the real gateway, and nothing is committed yet.

- **What gets cut:** only the text. Severity, device and reference stay as they are, and alerts that already fit are sent unchanged.
- **How the limit is counted:** in bytes, as the gateway does, so `°` or `ü` counts as two. A character or an escape such as `\n` is never split, so a cut alert can end up a byte or so under the limit.
- **Journal:** it keeps the full text. That way a sensor repeating the same long message every minute still doesn't page again, and two long messages that differ only after the cut still count as separate alerts.

The cutting is in `src/escape.rs` and `src/frame.rs`, and `src/relay.rs` uses it when sending. I added five tests:
- a frame of exactly 160 bytes
- a text one byte too long
- cuts next to escapes and multi-byte characters
- the same kinds of text in full frames, with the longest device name
- repeat alerts with a long text

I also added a short note on this to the README.
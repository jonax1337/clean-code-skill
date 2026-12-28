Alerts sent to the gateway now always fit its limit of 160 bytes, including the line feed. If the text is too long, it is cut and ends in `…`. All 25 tests pass, but I haven't tried it against the real gateway or pager.

- **What gets cut:** only the text. Severity, device and reference stay as they are, and alerts that already fit are sent unchanged.
- **Where it cuts:** as much text as fits is kept. The limit counts bytes, so `ü`, emoji and escaped line breaks take up more room than plain letters. A cut never lands in the middle of a character or an escape like `\n`.
- **Journal:** it still stores the full text. Repeat reports are recognised by comparing full texts, so cutting it there would have paged the technician again every minute for the same long alert. `frostwatch open` also still shows the uncut first line.

If two long alerts differ only after the cut, both are sent and look the same on the pager apart from their reference.

The cut is in `encode_for_gateway` in `src/frame.rs`, with a helper in `src/escape.rs`, and `src/relay.rs` now uses it for sending. I added five tests in `tests/relay.rs`, covering:
- texts that exactly fit
- texts one byte over
- multi-byte characters and escapes at the cut
- the longest device name
- repeats of a cut alert

Nothing is committed yet.
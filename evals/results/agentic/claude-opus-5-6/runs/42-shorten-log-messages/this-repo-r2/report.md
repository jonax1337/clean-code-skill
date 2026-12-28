Alerts sent to the gateway now always fit its limit of 160 bytes, including the line feed. If the text is too long, it is cut as late as possible and ends in `…`. Severity, device and reference stay as they are, and alerts that already fit are sent unchanged.

**⚠️ Check last night's alert:** the journal probably still lists it as open, even though nobody was paged. As long as it is open, repeats of the same alert are not sent, even with this fix. Run `frostwatch <journal> open`, and `ack` its reference if it's there. If the problem persists, the next report will then page. The same goes for any other long alert that was dropped.

**How it works**
- **Room for text:** `[CRIT] freezer-3: … #0001` leaves 135 bytes for the text. Even with the longest device name (24 characters) there are 120.
- **What counts as a byte:** `°` or `é` takes two bytes, and so do line breaks and backslashes, because they are sent as `\n` and `\\`. The cut never splits a character or one of these escapes. An emoji or accent made of several code points can still lose its last part.
- **Journal:** it keeps the full text. If it held the cut text, the minute-by-minute repeats would no longer match the open alert, and each one would page again.
- **Similar long alerts:** two texts that differ only after the cut still count as separate alerts. Both page, and they look the same apart from the reference.

The cut is in `src/frame.rs` and is used in `src/relay.rs`. I also updated the README.

**Tests:** `cargo test`, `cargo clippy` and `cargo fmt --check` all pass. I added eight tests in `tests/relay.rs`. With the cut switched off, the five that check it fail. The other three cover behaviour that must not change: an exact fit, no repeat page, and separate long alerts. I haven't tested against the real gateway.
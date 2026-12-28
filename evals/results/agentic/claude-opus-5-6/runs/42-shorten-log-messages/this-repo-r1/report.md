Alerts now always fit the gateway's limit. If the frame would be over 160 bytes, the end of the text is cut and replaced with `…`. Severity, device and reference stay as they are, and alerts that already fit are sent unchanged.

**Do this now:** last night's alert is probably still open in the journal, because frostwatch recorded it as sent. While it's open, repeats of the same message aren't paged again, even with this fix. Find it with `frostwatch <journal> open` and acknowledge it with `frostwatch <journal> ack <reference>`. If the problem is still there, the sensor's next report will then page. Check for other long alerts that were dropped the same way.

**How the cut works**
- **Limit:** the 160 bytes include the line feed and count the text after escaping. For `[CRIT] freezer-3`, that leaves 135 bytes for the text, or 132 plus the `…` when it's cut. With the longest device name (24 characters), it's 120, or 117 plus the `…`.
- **Special characters:** a cut never splits a character like `°` or an escape like `\n`. In those cases the frame can end up a few bytes under 160.
- **Journal:** only the pager gets the shortened text; the journal keeps all of it. Repeated reports are still recognized, and two long messages that differ only after the cut are still sent as separate alerts.

The cut is in `src/frame.rs`, with a helper in `src/escape.rs`, and `src/relay.rs` uses it when sending. I also updated the README.

**Tests:** `cargo test` passes, and `cargo clippy` and `cargo fmt --check` are clean. I added nine tests. The six that check the cut fail without the change; the other three cover behavior that must stay the same. I haven't tried it against the real gateway.

**Known limit:** a symbol made of several Unicode characters, such as some emoji or a letter with a separate accent, can still lose its last part at the cut. The frame stays valid, and avoiding this would need an extra dependency.
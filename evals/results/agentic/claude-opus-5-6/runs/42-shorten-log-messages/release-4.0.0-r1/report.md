Long alerts now always fit the gateway's limit of 160 bytes, including the line feed. If the text is too long, it's cut and ends with `…`. Severity, device and reference stay as they are, and alerts that already fit are sent unchanged.

**Check before tonight:** if last night's dropped alarm hasn't been acknowledged, the journal still counts it as open. The same report **won't page anyone**, even with this fix. Run `frostwatch <journal> open` and `ack` anything the technician never received; the next report will then page again.

- **How the cut works:** it keeps as many whole characters as fit. It never splits a multi-byte character such as `ü`, or an escape such as `\n`. Even with the longest device name, 120 bytes remain for the text, including the `…`.
- **Journal keeps the full text:** only the frame sent to the pager is cut. Repeat reports are recognised by their full text, so a cut version in the journal would have paged the technician every minute. Two alerts that differ only after the cut still page separately, though they look the same on the pager apart from the reference.

**Tests:** `cargo test` passes (26 tests, 6 of them new), and `cargo fmt --check` and `clippy` are clean. The new tests cover texts right at the limit, cuts at every position inside a character or escape, the longest device name, and repeat reports of long alerts. I also ran the program with a long German text: it sent a 159-byte frame, and the repeat sent nothing.

The change is mainly in `src/frame.rs` and `src/escape.rs`, and I added the behaviour to the README. Nothing is committed yet.
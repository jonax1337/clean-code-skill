Alerts now always fit the gateway's 160-byte limit, line feed included. If the text is too long, it is cut and ends with `…`. Severity, device and reference are never touched, and alerts that already fit go out unchanged. `cargo test` passes (27 tests, 7 of them new), and `cargo fmt --check` and clippy are clean.

- **How much text fits:** for a `CRIT` from `freezer-3`, up to 135 bytes go out whole. Longer texts keep up to 132 bytes plus the `…`, which takes 3 bytes itself. With the longest allowed device name (24 characters), up to 117 bytes are kept.
- **Bytes, not characters:** `ü` or `°` count double, and line breaks and backslashes also take 2 bytes because they are sent escaped. The cut never splits a character or an escape. An emoji made of several characters can still lose a part.
- **Journal keeps the full text:** only the frame sent to the pager is cut. The journal is how repeat reports are recognised, so with a cut text there, an open long alert would have paged again every minute. `frostwatch open` also still works from the full text.
- **Similar long alerts:** two alerts that differ only after the cut are both sent. They look the same on the pager apart from the reference.

**Check last night's alert:** if it is still open in the journal, the same report won't be sent again, because it counts as already sent. Look at `frostwatch <journal> open` and acknowledge it there; the sensor's next report will then page with the cut text.

The cutting is in `src/escape.rs` and the size limit in `src/frame.rs`. I also added the new behaviour to the README. Nothing is committed yet.
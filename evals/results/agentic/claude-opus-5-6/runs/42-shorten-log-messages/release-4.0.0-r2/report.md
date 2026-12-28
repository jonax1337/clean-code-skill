Alerts now always fit the gateway's limit of 160 bytes, including the line feed. If the text is too long, it is cut to as much as fits and ends in `…`. Severity, device and reference are never touched, and alerts that already fit go out exactly as before.

- **How much text fits:** a `CRIT` page from `freezer-3` has room for 135 bytes of text, or 132 plus the `…`, which takes 3 bytes. With the longest allowed device name there are still 120 bytes. Umlauts and `°` count as 2 bytes, and a line break or backslash also takes 2.
- **Clean cuts:** the cut never splits a character or an escape such as `\n`. An emoji or accent made of several code points can still lose its last part.
- **Journal keeps the full text:** only the page is shortened. Sensors report every minute, and a repeat is recognised by its full text. With a shortened text in the journal, every long alarm would have paged again each minute. Two long alerts that differ only after the cut still page separately.

The cut is in `src/escape.rs` and `src/frame.rs`, and `src/relay.rs` uses it when sending. I also added a line about it to the README.

`cargo test` passes (26 tests) and clippy shows no warnings. The new tests cover the exact limit, one byte over it, characters and escapes at the cut, and repeats of a long alert. The one-byte-over test fails when I take the fix out.

**Check last night's alarm:** if it is still open in the journal, the same report won't page again after you update, because it counts as already sent. Run `frostwatch <journal> open` and acknowledge it, and the next report will page with the shortened text.

Nothing is committed yet.
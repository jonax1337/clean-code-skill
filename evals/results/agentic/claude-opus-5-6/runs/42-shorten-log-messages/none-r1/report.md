Alerts now always fit the gateway's limit of 160 bytes including the line feed. If the text is too long, its end is cut and replaced with `…`. All tests pass, including new ones for the limit; nothing is committed yet.

- **What gets cut:** only the text. Severity, device and reference stay as they are, and alerts that already fit are sent unchanged.
- **How much is kept:** as much as fits, counted in bytes the way the gateway does. Characters like `ü` or `°` count as more than one byte, and so do escaped line feeds and backslashes. A cut never splits a character or an escape.
- **The journal keeps the full text:** sensors report again every minute, and the check for an alert that is still open compares the whole text. With a shortened text in the journal, a long alert would look new and page the technician every minute. `frostwatch open` also still shows the uncut text.

If two long alerts differ only after the cut, both are sent. They look the same on the pager except for their references.

The cut itself is `encode_for_gateway` in `src/frame.rs`, called from `src/relay.rs`. I also added a line about it to the README.
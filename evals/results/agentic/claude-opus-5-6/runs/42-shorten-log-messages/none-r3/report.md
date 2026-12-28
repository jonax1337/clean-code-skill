Alerts sent to the pager gateway now always fit its 160-byte limit. If the message is too long, its text is cut and ends in `…`. All tests pass, including the new ones for this.

- **What stays the same:** severity, device and reference are never touched, and alerts that already fit are sent exactly as before.
- **How it cuts:** the limit is in bytes and includes the closing line feed, so characters like `°` or `ü` use more than one. It keeps as much text as fits without splitting a character, or an escape such as `\n`.
- **The journal keeps the full text:** sensors report again every minute, and a repeat is recognised by comparing the text with open alerts. If the journal stored the cut version, a long alert would never match and would page the technician every minute. `frostwatch open` therefore still shows the uncut first line of the message.
- **Same beginning, different ending:** two long alerts that differ only after the cut are still separate alerts. They page separately and look the same on the pager except for the reference.

The cut is made in `src/frame.rs` and `src/escape.rs`, and `src/relay.rs` uses it when sending. I also added a sentence about it to the README. Nothing is committed yet.
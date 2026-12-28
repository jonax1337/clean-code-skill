Long alerts are now cut to fit the gateway's 160-byte frame, with `…` at the end of the text. `cargo test` passes after the last edit.

**Check last night's alert.** `frostwatch` recorded it as sent, because the gateway drops frames without answering. If it's still open in the journal, repeat reports of the same alert won't page anyone, even with this fix. Find it with `frostwatch <journal> open`, then run `frostwatch <journal> ack <reference>`. If the problem persists, the next sensor report will page with the shortened text. Any other long alert still open there needs the same.

**What changed**
- **Cutting:** only the text is shortened; severity, device and reference stay as they are. The limit is counted in bytes, including the line feed, and a cut never splits a character such as `°` or an escape such as `\n`. Alerts that already fit are sent as before.
- **Journal:** it keeps the full text, and only the page is cut. Otherwise two long messages that differ only near the end, say in a temperature reading, would count as the same alert and the second wouldn't page. `frostwatch open` therefore still shows the whole first line.
- **Tests and docs:** I added tests for the exact limit, one byte over, cuts next to multi-byte characters and escapes, and the journal keeping the full text. I also updated one sentence in the README about what the journal stores.

The technician won't see whatever comes after the `…`. If your sensors put the important value at the end of the message, it's worth moving it to the front.
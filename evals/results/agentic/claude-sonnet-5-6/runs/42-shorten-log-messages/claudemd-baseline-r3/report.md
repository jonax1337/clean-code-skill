Long alerts are now cut to fit the gateway's 160 bytes, including the line feed, with `…` at the end of the text. `cargo test` passes after the change, including four new tests. I haven't tried it against the real gateway.

**Check last night's alert.** The gateway drops frames without answering, so the journal will have recorded that alert as sent. If it's still open there, sensor reports with the same severity, device and text are treated as already sent, and **the technician still won't be paged, even with this fix**. After deploying, find it and acknowledge it so the next report goes out:

```console
frostwatch <journal> open
frostwatch <journal> ack <reference>
```

How the cut works:
- **What stays:** severity, device and reference are unchanged, and alerts that already fit are sent as before.
- **Where it cuts:** it keeps as many whole characters as fit, and never splits a multi-byte character such as `°` or an escape such as `\n`.
- **Journal:** it keeps the full text, so `open` still reads the whole first line, and a repeated long alert doesn't page twice.

The new function is `encode_for_gateway` in `src/frame.rs`, and `src/relay.rs` now uses it. The changes are not committed.
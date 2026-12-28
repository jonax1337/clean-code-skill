Long alerts are now cut so the frame fits in 160 bytes, including the line feed, with `…` at the end of the text. `cargo test` passes (25 tests, 5 of them new).

**Check last night's alert.** The journal records an alert once it has been written to the gateway, and the gateway drops frames without answering. So it is probably still listed as open, and raising it again would send nothing. To page it now:

```
frostwatch <journal> open
frostwatch <journal> ack <reference>
frostwatch <journal> raise <severity> <device> <text>
```

It goes out under a new reference. Any other long alert that was dropped and is still open needs the same.

**How the cut works**
- Severity, device and reference are unchanged, and alerts that already fit are sent exactly as before.
- The cut keeps as many whole characters as fit and never splits one like `°` or an escape like `\n`. It can fall in the middle of a word.
- Only the frame sent to the gateway is cut (`encode_for_gateway` in `src/frame.rs`). The journal keeps the full text, so repeating a long alert still doesn't page twice, and two long alerts that differ only after the cut both get sent.
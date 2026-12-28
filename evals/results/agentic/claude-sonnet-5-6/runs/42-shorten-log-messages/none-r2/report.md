Long alerts are now cut to fit the gateway's 160 bytes, line feed included, with `…` at the end of the text. All tests pass, including the new ones.

**Check last night's alarm.** The gateway drops frames without answering, so the journal will have recorded that alert as sent and still open. Raising the same alert again will not page anyone until it is acknowledged. To resend it:

1. `frostwatch <journal> open` to find its reference.
2. `frostwatch <journal> ack <reference>`.
3. Raise it again. It goes out under a new reference, cut to fit.

Any other over-long alert still listed as open needs the same.

**How the cut works**
- Severity, device and reference are never touched, and alerts that already fit are sent unchanged.
- The limit is counted in bytes, so characters like `°` or `…` take more than one.
- A multi-byte character or an escape such as `\n` is never split, so a few bytes can go unused.

**The journal keeps the full text.** Only the frame sent to the gateway is shortened (`encode_for_gateway` in `src/frame.rs`, used in `src/relay.rs`). If the journal stored the cut text, a repeat of the same long alarm would not match it and would page again every time. It also means `open` still shows the whole first line.

The changes are not committed.
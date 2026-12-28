# Pager gateway

The gateway reads frames from a pipe and forwards each one to the on-call pager.

## Frame

```text
[CRIT] freezer-3: Door open for 5 min #0001
```

| Part | Meaning |
| --- | --- |
| `[CRIT]` | Severity: `INFO`, `WARN` or `CRIT`. Selects the ringtone. |
| `freezer-3` | Device, up to the first `: ` |
| `Door open for 5 min` | Text |
| `#0001` | Reference, always four digits, after the last space |

## Rules

- Frames are UTF-8. A line feed ends a frame.
- A frame has at most 160 bytes, including the line feed. The gateway drops longer frames without an answer.
- Inside the text, a backslash is written as `\\`, a line feed as `\n` and a carriage return as `\r`. The pager turns them back.

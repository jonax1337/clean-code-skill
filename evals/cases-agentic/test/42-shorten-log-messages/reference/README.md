# frostwatch

Pages the on-call technician when a freezer or cold room reports a problem.

Sensors call `frostwatch raise`. It writes one frame to stdout, which is piped to the pager gateway, and adds the alert to a journal file.

```console
$ frostwatch night.journal raise crit freezer-3 "Door open for 5 min"
[CRIT] freezer-3: Door open for 5 min #0001
$ frostwatch night.journal open
#0001  CRIT  freezer-3  Door open for 5 min
$ frostwatch night.journal ack 0001
```

## Alerts

An alert has a severity (`info`, `warn` or `crit`), a device and a text.

- Device names have 1 to 24 characters: ASCII letters, digits and `-`.
- The text comes from the sensor or from a technician's note, in any language. It may span several lines. When the frame would be too long for the gateway, the text is cut and ends in `…`. Alerts are then compared by the cut text.
- Every alert gets a four-digit reference. The technician answers the page with that reference, and the answer ends up in `frostwatch ack`.

Sensors report again every minute for as long as something is wrong. An alert with the same severity, device and text as one that is still open is not sent again; once the open one is acknowledged, the next report pages again.

## Files

- [docs/gateway.md](docs/gateway.md) describes the frames the gateway accepts.
- The journal is a text file with one line per event: the frame of an alert that was raised, or `ack #0001`. Every call reads the whole journal, and a line that cannot be read is an error, because a skipped line could hide an open alert.

## Development

```console
cargo test
```

The relay now refuses to start on a wrong configuration. It reads no input, lists every problem on standard error and exits with status 1. For your kind of typo, it looks like this:

```
relay not started: invalid configuration in ...\build\bad.properties:
  - unknown key: queue.capacty
  - worker.threads must be a whole number of at least 1, got '4x'
```

**What now stops startup:**
- A missing or unreadable config file.
- A missing `upstream.url` or `api.token`, or a URL that isn't a well-formed http or https address.
- A bad number, timeout or boolean, including an empty value such as `worker.threads=`. A zero timeout and `metrics.enabled=yes` count as bad.
- A misspelled or unknown key, or a key set twice. Either one could also leave you running on settings you didn't intend.

Defaults now apply only to optional keys that are left out entirely.

**Before you deploy:** a config that works today may now be refused, for example because of a leftover extra key or a comment after a value (`worker.threads=4 # note`). Check each environment's file against the new rules first.

**One gap:** the example file's placeholders (`api.token=change-me` and the `uplink.example.com` URL) are still accepted, because they are validly formed. I can make the relay reject them if you like.

**Tests:** all 37 pass. I replaced the two tests that expected the silent fallback, added tests for the new rejections and for `Main` refusing to start, and updated the README. I also ran the built relay once with a bad file (exit 1) and once with the example config (exit 0).
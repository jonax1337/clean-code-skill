The relay now refuses to start when its configuration is wrong. It lists every problem on stderr and exits with status 1. All 19 tests pass, and I also ran the relay by hand with a bad, a missing and a valid config.

A config with a letter in the worker count and a misspelled key now gives:

```
relay not started: invalid configuration in C:\...\bad.properties:
  - worker.threads must be a whole number from 1 to 2147483647, but is "1O"
  - unknown key "queue.capcity", expected one of api.token, metrics.enabled, queue.capacity, ...
```

The worker count wasn't the only setting that failed silently. These now stop startup too:
- **Numbers:** `worker.threads`, `queue.capacity` or `retry.max-attempts` is not a number, or is out of range.
- **Timeout:** `request.timeout` has no unit, is malformed or is too large.
- **Metrics flag:** `metrics.enabled` is anything other than `true` or `false`. A typo used to mean `false`.
- **Upstream URL:** `upstream.url` is missing or isn't a valid `http(s)` URL. Before, the relay ran with a `null` URL.
- **Misspelled keys:** any key the relay doesn't know, since `worker.thread=8` would also have left you on the default.
- **Config file:** it is missing or can't be read.

Defaults now apply only to optional keys that are left out. Error messages never print the values of `api.token` or `upstream.url`, so those credentials don't end up in deploy logs.

**Before you deploy:** check your existing config files. Any with extra keys, blank values like `worker.threads=`, or old unnoticed typos will now stop the relay from starting.

**Still accepted:** `request.timeout=0s` is allowed, because the README sets no minimum. If zero makes no sense for you, it's a small check to add.

The changes are in `ConfigLoader.java` and `Main.java`, and I updated the README. Two existing tests expected the silent fallback, so I replaced them with tests that expect a rejection. The new `MainTest` starts the real program and checks its exit code and output. Nothing is committed yet.
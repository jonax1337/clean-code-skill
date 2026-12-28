The relay now refuses to start on a wrong configuration. It prints every problem it found to standard error and exits with status 1. All 18 tests pass, and I also ran the relay by hand with a bad file:

```
relay not started: invalid configuration in C:\...\bad.properties:
  - worker.thread is not a known key
  - api.token is required
  - worker.threads must be a whole number from 1 to 2147483647, but is "1o"
```

**What is now rejected** (all of these except a missing token used to be silently accepted or ignored):
- **Numbers:** not a whole number, or out of range.
- **`request.timeout`:** a missing or wrong unit, or a value that is too large.
- **`metrics.enabled`:** anything but `true` or `false`; a typo used to mean `false`.
- **`upstream.url`:** missing, or not an http(s) URL with a host name.
- **Unknown keys:** `worker.thread=8` would have caused the same outage as your typo.
- **Empty values**, such as `worker.threads=`.
- **The file itself:** missing or unreadable.

Defaults now apply only to keys that are left out. Error messages never print the values of the token, the URL or unknown keys, so secrets stay out of deploy logs.

The main change is in `ConfigLoader.java`, with the clean exit in `Main.java` and the new rules in the README. Two existing tests required the silent fallback, so I replaced them with tests for the new behaviour. `MainTest` starts the real process and checks the exit status and output.

**Before you deploy:** check your existing `config.properties` files. Any with leftover extra keys or empty values used to start and will now be refused.

**Two things I left alone:**
- `request.timeout=0s` is still accepted, because the README sets no minimum.
- `retry.max-attempts=2147483647` is also accepted, but it overflows in `Relay.deliver`, so messages would never be sent. It's an unlikely setting, but an upper limit on retries would prevent it.
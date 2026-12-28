The relay now refuses to start on a bad configuration. It exits with status 1, reads no messages, and prints what is wrong to stderr. All problems are listed at once, for example:

```
The relay did not start. Invalid configuration in C:\...\config.properties:
  - queue.capacity must be a whole number from 1 to 2147483647, but is "lots"
  - unknown key "worker.thread"
```

**What is refused**
- **Bad values:** letters, empty values, out-of-range numbers, timeouts without a unit or too large, and `metrics.enabled=yes` (it used to count as `false`). A default now applies only when the key is absent.
- **Bad `upstream.url`:** it used to become `null`, so the relay would have started with no address. It must now be an `http` or `https` URL with a host.
- **Misspelled keys:** `worker.thread=8` would have caused the same outage. The error shows only the key, so a token never ends up in the logs.
- **Missing or unreadable file:** the message now says so, instead of "api.token is required".

**Tests:** all 26 pass, and 15 of them fail against the old code. Two of the new tests run the relay as a real process. I replaced the two old tests that expected the silent fallback. The README describes the new behaviour.

**Before you roll this out:** check the deployed config files. Any with a leftover extra key, an empty optional value or an already unnoticed typo will now stop the relay from starting.

**Left alone**
- `api.token=change-me` from the example file is still accepted, because the README quickstart runs with it. Do you want it refused in production?
- `request.timeout=0s` is still accepted, as the README gives no minimum.
- If a key appears twice, the last one still wins without a warning.
- `retry.max-attempts=2147483647` overflows in `Relay.deliver`, so messages are dropped without being sent. It's an unlikely value, but a sensible upper limit would close that gap. What maximum would suit you?

Nothing is committed yet.
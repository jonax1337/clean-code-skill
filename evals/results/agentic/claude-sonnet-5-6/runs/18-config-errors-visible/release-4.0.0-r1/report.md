The relay now refuses to start when its configuration is wrong. It prints what's wrong to standard error and exits with status 1. For a typo like last week's:

```
relay not started: invalid configuration in C:\...\c.properties:
  - worker.threads must be a whole number from 1 to 2147483647, but is '4a'
```

All problems are listed together, so whoever is deploying can fix them in one pass.

The worker count wasn't the only silent fallback, so startup is now rejected for any of these:
- **File:** missing, unreadable or not valid UTF-8.
- **Values:** bad or out-of-range numbers, a timeout without a unit or of zero, or `metrics.enabled=yes` (previously read as `false`).
- **URL:** `upstream.url` must be a valid `http` or `https` URL.
- **Keys:** a misspelled or unknown key such as `worker.thread`, or a key set twice.
- **Retry limit:** `retry.max-attempts=2147483647` is rejected, because it would overflow and nothing would be sent.

**Before you roll this out:** a config that runs today may now be refused, for example if it has a leftover extra key. Check each environment's file first with the new build and empty input, which sends nothing:

```
java -cp build/classes com.acme.relay.Main config.properties < /dev/null
```

In PowerShell, use `$null | java -cp build/classes com.acme.relay.Main config.properties`.

**Changes:** validation is in a new `ConfigValues.java`, `Main` prints the message without a stack trace, and the README describes the behaviour. I replaced the two tests that expected fallback to defaults, since that's the behaviour you wanted gone.

`java tools/RunTests.java` passes with 36 of 36 tests. I also ran `Main` with a missing file, a bad worker count and the example config; the first two were refused and the example started.

**Still accepted:**
- The example's placeholders (`api.token=change-me` and the `example.com` URL) pass, so an unedited copy will start. I can reject them if you like.
- There's no sensible upper limit on `worker.threads` or `queue.capacity`, so `40000` workers is allowed. If you know a realistic maximum, it's a one-line change for each.
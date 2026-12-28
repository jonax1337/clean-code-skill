The relay now refuses to start when its configuration is wrong. It exits with status 1 and lists every problem at once, for example:

```
relay not started: invalid configuration in ...\build\bad.properties:
  - upstream.url is required
  - worker.threads must be a whole number from 1 to 2147483647, but is '4x'
  - unknown key 'worker.thread'
```

Defaults now apply only when an optional key is absent. These are also rejected:
- a missing or unreadable file
- blank, non-numeric or out-of-range numbers
- bad or zero timeouts
- booleans other than `true` or `false` (previously `yes` quietly meant `false`)
- unusable upstream URLs
- unknown keys, so a misspelled key name can't silently fall back to a default

All 19 tests pass, and the example config still starts and forwards a message. I didn't run the new tests against the old code. I replaced the two tests that expected the fallback to defaults, and updated the README.

**Check your deployed `config.properties` before rolling this out.** A file that ran until now may be refused, for instance because of an extra key or a value that was silently being ignored. To check, start the new build with that file and empty input: `java -cp build/classes com.acme.relay.Main config.properties < /dev/null` (`< NUL` in cmd).

Two things can still get through:
- **Duplicate keys:** if a key appears twice, the last line still wins without a warning. I can make that an error too.
- **Plausible but wrong values:** `worker.threads=40000` or the example's `api.token=change-me` are accepted, because I didn't want to invent limits. If ops has a sensible maximum for workers, it's easy to add.
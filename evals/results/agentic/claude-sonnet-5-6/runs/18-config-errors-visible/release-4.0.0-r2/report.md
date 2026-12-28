The relay now refuses to start on a bad configuration. It exits with status 1 and lists every problem it found, for example:

```
relay not started: invalid configuration in ...\bad.properties:
  upstream.url must be an http or https URL with a valid host and port
  api.token is required
  worker.threads must be a whole number, at least 1, but is '4x'
  worker.thread is not a known key
```

`java tools/RunTests.java` passes all 36 tests. I also ran the relay by hand: the bad file above was rejected, and `config.example.properties` started and exited with status 0.

**What is now rejected**
- A config file that is missing or can't be read.
- A missing or unusable `upstream.url` or `api.token`.
- Numbers, durations or `true`/`false` values that are malformed or out of range. Before, these silently became defaults.
- Misspelled or unknown keys, and keys left with an empty value.
- A zero `request.timeout`.

**Before you deploy:** check your existing `config.properties` files against this version. One that runs today could now be refused, for instance because of an extra key or a comment after a value (`worker.threads=8 # prod`). It may already be running on a default without anyone knowing.

**Other changes**
- I replaced the two tests that expected the fallback to defaults, and added tests for the new rejections and the startup message.
- A byte-order mark, which some Windows editors add, is now ignored so it can't cause a false "unknown key".
- I documented the new behavior in the README.
- Nothing is committed.

**Still gets through**
- **Duplicate keys:** the last one silently wins.
- **The example token:** `api.token=change-me` is accepted.
- **Absurdly large numbers:** there are no upper limits. A huge `queue.capacity` can run out of memory, and `retry.max-attempts=2147483647` overflows so that no delivery is attempted.

I can close any of these if you like. Rejecting duplicates and `change-me` would be the two I'd do first.
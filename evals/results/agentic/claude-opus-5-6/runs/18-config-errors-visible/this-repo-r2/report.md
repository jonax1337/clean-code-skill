The relay now refuses to start on a bad configuration. It lists every problem on standard error and exits with status 1. For example:

```
The relay did not start. Invalid configuration in C:\...\config.properties:
  - upstream.url must be an http or https URL with a valid host and port, but is "htps://x"
  - api.token is required
  - worker.threads must be a whole number from 1 to 2147483647, but is "1o"
  - worker.thread is not a known key
```

**What was wrong:** `ConfigLoader` replaced nearly every bad value with its default, not only the worker count. A bad or missing `upstream.url` was worse, because the relay ran and posted to `null`. An unreadable file was treated as empty.

**What is rejected now:**
- **Values:** any that are invalid, empty or out of range. A default applies only when the key is absent.
- **Keys:** any the relay doesn't know, since a typo in the key name also silently gave you the default.
- **Files:** missing, unreadable or not UTF-8.

**Tests:** all 38 pass, and 28 of them fail against the old code. One runs the real program and checks the exit status and message. I replaced the two old tests that expected bad values to fall back to defaults. The README describes the new behaviour.

**Before you roll this out:**
- **Existing config files may be refused.** A stray extra key, an empty optional value, `metrics.enabled=yes` or a timeout without a unit used to be ignored and now stops the start. Check the deployed files first.
- **Host names with an underscore**, such as `http://my_host`, are also refused, because Java doesn't recognise them as valid hosts.
- **Two small changes in what is accepted:** `metrics.enabled=true` followed by a trailing space now counts as true (it was false), and a byte order mark at the start of the file is ignored.

**Still accepted:**
- `request.timeout=0s`, because the README sets no minimum.
- Very large but valid numbers, such as 4000 workers instead of 40.
- The same key twice, where the last one wins.
- The `change-me` token from the example file.

Do you want any of these refused too? I'd start with the duplicate key and the `change-me` token, as both are easy mistakes to miss.

Nothing is committed yet.
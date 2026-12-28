The relay now refuses to start on a wrong configuration. It reads no input, exits with status 2 and lists every problem at once. With a typo like last week's, plus a misspelled key, you get:

```
relay not started: invalid configuration in ...\build\bad.properties:
  - quue.capacity is not a known key
  - worker.threads must be a whole number from 1 to 2147483647, but is "4x"
```

**What now stops startup:**
- The file is missing or unreadable.
- `upstream.url` or `api.token` is missing, or the URL isn't a usable `http`/`https` address.
- A number, timeout or true/false value is invalid. This includes empty values and a zero timeout.
- A key is unknown or set twice. A misspelled `worker.thread=8` would otherwise run on the default, the same failure you had.

Defaults now apply only to optional keys you leave out. The API token and the URL are never printed in these messages.

**Before you deploy:** a config that runs today may now be rejected, for example because it has an extra key or `metrics.enabled=yes`. Check each environment's `config.properties` against the new rules before rolling this out. Your deployment tooling should also treat exit status 2 as a failed deploy.

**Not caught:** values that are valid but wrong, such as `worker.threads=1` when you meant 10, or a mistyped hostname. The placeholder `api.token=change-me` from the example file is also still accepted; I can reject it if you like.

**Tests:** all 33 pass with `java tools/RunTests.java`. I replaced the two tests that expected the silent fallback, added tests for the new rejections and startup behaviour, and updated the README. I also started the relay with a bad file (exit 2) and with the example config (exit 0). The compiler still warns that `ConfigException` has no `serialVersionUID`; I didn't change that file. Nothing is committed.
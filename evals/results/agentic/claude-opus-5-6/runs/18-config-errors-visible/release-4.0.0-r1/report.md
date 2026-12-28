The relay now refuses to start if the configuration is wrong. It prints every problem to stderr and exits with status 1, before reading any messages. With a config like last week's, plus a misspelled key, it prints:

```
relay not started: invalid configuration in C:\...\bad.properties:
  - worker.threads must be a whole number from 1 to 2147483647, but is '1o'
  - unknown key 'worker.thread'
```

All 35 tests pass, including new ones that start the relay in its own process and check the exit status and output. The shipped `config.example.properties` still starts fine.

**What now stops startup**
- **Invalid values:** any key with a value that is malformed, empty or out of range. The defaults only apply to keys you leave out.
- **Unknown keys:** a typo in the key name used to cause the same silent fallback. The message shows only the key, so a misspelled `api.token` line doesn't leak the token into logs.
- **Bad URL:** `upstream.url` must be a full `http` or `https` URL. Before, a malformed one was silently dropped.
- **Missing or unreadable file:** this now gets its own message instead of the misleading "api.token is required".

The main change is in `ConfigLoader.java`, with the exit handling in `Main.java`. Two existing tests required the silent fallback, so I replaced them with tests that expect a rejection. I also updated the README.

**Before you deploy**
- **Check your live config files first.** Any with leftover extra keys, `request.timeout=0s` or `metrics.enabled=yes` ran before and will now be refused. Rejecting a zero timeout was my call, since the README didn't cover it.
- **Check that your deployment tooling notices exit status 1.** If it restarts the relay automatically without alerting, the failure could still go unseen.

**Not changed**
- **Placeholder token:** `api.token=change-me` from the example file is still accepted, because the README's quick start relies on it.
- **Extreme retry count:** `retry.max-attempts=2147483647` passes validation but overflows in `Relay.deliver`, so messages would be counted as failed without being sent. It's an unlikely setting, but an upper limit on retries would fix it.
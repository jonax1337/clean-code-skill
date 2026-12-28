The relay now refuses to start when its configuration is wrong. It prints every problem at once to stderr and exits with status 1 before reading any messages. For example:

```
relay not started: invalid configuration in C:\...\bad.properties:
  - upstream.url must be an http or https URL with a valid host, but is "htps://x"
  - worker.threads must be a whole number from 1 to 2147483647, but is "1x"
  - unknown key "worker.thread"
```

**Cause:** `ConfigLoader` replaced any bad value with its default. It also ignored a missing or unreadable file.

**What it now rejects:**
- **Bad values:** wrong or out-of-range numbers, timeouts, `metrics.enabled` and `upstream.url`, plus keys left empty.
- **Unknown keys:** a typo like `worker.thread=8` would otherwise have quietly kept the default too. Only the key is printed, in case the value is a secret.
- **Missing or unreadable files.**

Optional keys that you leave out still use their defaults.

**Tests:** all 36 pass. They include runs of the real program with a valid and an invalid config. Two old tests required the silent fallback to defaults, so I replaced them with tests that expect a rejection. I also updated the README.

**Before you deploy:** check your live config files, because some that used to start will now be refused:
- `metrics.enabled=yes` used to mean `false`.
- `request.timeout=30` (no unit) used to mean the default 30s.
- `request.timeout=0s` used to be accepted. I treated a zero time limit as a mistake.
- Any extra keys the relay doesn't know.

Also make sure your deployment tooling treats exit status 1 as a failure, and doesn't just keep restarting the relay.

**Not changed:**
- **Valid but unwise values:** `worker.threads=40` instead of `4` still starts, as there are no documented upper limits. At the extreme, `retry.max-attempts=2147483647` overflows in `Relay.deliver`, so nothing would be sent.
- **Duplicate keys:** if a key appears twice, the last one still wins without a warning.
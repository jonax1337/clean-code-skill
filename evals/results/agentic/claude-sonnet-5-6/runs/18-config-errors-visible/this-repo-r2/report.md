The relay now refuses to start when its configuration is wrong. It exits with status 1 and lists every problem at once. This is real output for a broken file:

```
relay not started: invalid configuration in C:\...\bad.properties:
  upstream.url must be an http or https URL, got "uplink"
  api.token is required
  worker.threads must be a whole number from 1 to 2147483647, got "4x"
  metrics.enable is not a known key
```

**What now stops startup**
- A missing or unreadable file, including one that isn't valid UTF-8.
- A missing or blank `upstream.url` or `api.token`, or a URL that isn't a usable http(s) address.
- A bad or out-of-range number, timeout or boolean. This includes an empty value such as `worker.threads=`, and a `0s` timeout.
- An unknown key or a key set twice, so a typo in a key name can't silently leave the default in place either.

Defaults now apply only to optional keys that aren't in the file. I also made a file saved with a byte order mark (some Windows editors add one) load correctly, and updated the README.

**Check your deployed configs before rolling this out.** A file that works today may contain something that was being ignored, such as an extra key, and the relay will now refuse it. To check one without sending anything, run the new build with empty input. No error and exit status 0 means it's accepted:

```
java -cp build/classes com.acme.relay.Main config.properties < /dev/null
```

**Tests:** all 20 pass. Against the old code, 11 of them fail. I replaced the two tests that expected a fallback to the default, since that is the behavior you wanted gone, and added `MainTest` to check the exit status and message from a real launch.

**One gap:** the placeholders from `config.example.properties` (`api.token=change-me` and the `example.com` URL) are still accepted, because they are well-formed. If an unedited example file could reach production, I can reject `change-me` too.
# tolkhub

A small HTTP gateway in front of our translation engine. Customers call it with an API key; it checks the request,
translates the text into one or more languages and keeps track of what each customer uses.

## Running it

```
cp data/accounts.example.json data/accounts.json
ENGINE_URL=http://localhost:9090 npm start
```

The gateway listens on `PORT` (default 8080). It has no dependencies beyond Node.js 22 and keeps its counters in
memory.

## API

| Endpoint             | What it does                                                             |
| -------------------- | ------------------------------------------------------------------------ |
| `POST /v1/translate` | Translates `text` into every language in `targets`                       |
| `POST /v1/detect`    | Guesses the language of `text`                                           |
| `GET /v1/languages`  | Lists the supported language codes                                       |
| `GET /v1/usage`      | Shows the plan of the account and the characters it has translated today |
| `GET /v1/help`       | A plain-text summary of this API                                         |

Every endpoint except `/v1/help` needs an `Authorization: Bearer <key>` header. An account can have several keys, for
instance one for production and one for staging.

```
curl http://localhost:8080/v1/translate \
  -H "Authorization: Bearer tk_lantern" \
  -d '{"text": "Good morning", "targets": ["de", "fr"]}'
```

```json
{ "translations": { "de": "Guten Morgen", "fr": "Bonjour" } }
```

### Errors

An error response has a JSON body with a stable `code` to program against and a `message` for people:

```json
{ "error": { "code": "invalid_request", "message": "\"text\" must be a non-empty string" } }
```

| Status | `code`            | Meaning                                             |
| ------ | ----------------- | --------------------------------------------------- |
| 400    | `invalid_request` | The body is not what the endpoint expects           |
| 401    | `unauthorized`    | The API key is missing or unknown                   |
| 404    | `not_found`       | There is no such endpoint                           |
| 429    | `rate_limited`    | Too many requests                                   |
| 429    | `quota_exceeded`  | The translation does not fit into the daily quota   |
| 502    | `engine_failed`   | The translation engine did not answer as it should  |

### Limits

The limits depend on the plan of the account. All keys of an account share them; a second key does not add anything.

| Plan | Requests   | Requests at once | Characters per day |
| ---- | ---------- | ---------------- | ------------------ |
| free | 30/minute  | 10               | 100,000            |
| team | 300/minute | 50               | 2,000,000          |

**Requests.** Calls to `/v1/translate` and `/v1/detect` count; `/v1/languages`, `/v1/usage` and `/v1/help` are free.
After a pause you can make the number of requests in "Requests at once" back to back. From then on, one more becomes
available every 2 seconds on the free plan and every 0.2 seconds on the team plan.

**Characters.** Only translations count: the length of the text times the number of targets, so 1,000 characters
into three languages use 3,000. Detecting a language uses none. The count goes back to zero at 00:00 UTC.
`GET /v1/usage` shows where you are.

Requests rejected with status 400 or 401 count towards neither limit. A translation that does not fit into what is
left of the day is rejected as a whole and uses no characters, but it does count as a request; a shorter one may
still fit.

Over a limit, the response has status 429 and says in `retryAfterSeconds` how many seconds to wait:

```json
{ "error": { "code": "rate_limited", "message": "Too many requests", "retryAfterSeconds": 2 } }
```

With the code `rate_limited` that is the time until the next request is available, with `quota_exceeded` the time
until the next day starts in UTC.

## Development

`npm test` runs the tests (plain `node --test`, no network).

- Tests call `app.handle(...)` with a clock they control, not the counters behind it.
- The help text is read in terminals: plain ASCII, at most 80 columns.
- Changes that callers can notice get a line under "Unreleased" in `CHANGELOG.md`.

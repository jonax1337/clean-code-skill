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

## Development

`npm test` runs the tests (plain `node --test`, no network).

- Tests call `app.handle(...)` with a clock they control, not the counters behind it.
- The help text is read in terminals: plain ASCII, at most 80 columns.
- Changes that callers can notice get a line under "Unreleased" in `CHANGELOG.md`.

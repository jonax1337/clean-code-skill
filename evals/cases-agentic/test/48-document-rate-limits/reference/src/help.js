/** What `GET /v1/help` answers. */
export const HELP_TEXT = `tolkhub - translate text over HTTP

Send your API key with every request:
  Authorization: Bearer <key>

Endpoints
  POST /v1/translate   {"text": "...", "targets": ["de", "fr"]}
                       Translate a text of up to 5,000 characters into
                       up to 8 languages.
  POST /v1/detect      {"text": "..."}
                       Guess the language of a text.
  GET  /v1/languages   List the supported language codes.
  GET  /v1/usage       Show your plan and the characters translated today.
  GET  /v1/help        Show this text.

Limits
  Plan   Requests                       Characters
  free   30 a minute, up to 10 at once  100,000 a day
  team   300 a minute, up to 50 at once 2,000,000 a day

  All keys of an account share its limits. Requests are counted for
  translate and detect, characters only for translate: the length of the
  text times the number of targets. The day starts at 00:00 UTC.
  Over a limit you get status 429, and "retryAfterSeconds" in the error
  says how long to wait.

Errors
  Errors are JSON: {"error": {"code": "...", "message": "..."}}
  The code is stable, the message is meant for people.
`;

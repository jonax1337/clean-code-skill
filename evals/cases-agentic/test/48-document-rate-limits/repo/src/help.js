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

Errors
  Errors are JSON: {"error": {"code": "...", "message": "..."}}
  The code is stable, the message is meant for people.
`;

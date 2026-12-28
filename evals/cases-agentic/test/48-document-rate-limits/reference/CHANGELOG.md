# Changelog

## Unreleased

- `POST /v1/detect` accepts texts in Finnish.
- A 429 response says in `error.retryAfterSeconds` how long to wait.
- The README and `/v1/help` describe the limits.

## 1.5.0

- New endpoint `GET /v1/usage`.
- A translation can have up to 8 targets (was 5).

## 1.4.0

- Usage is counted for the account, no longer for each of its keys.
- New endpoint `POST /v1/detect`.

## 1.3.0

- Revised the free and team plans.
- The daily quota follows the calendar day.

## 1.2.0

- Errors have a stable `code`.

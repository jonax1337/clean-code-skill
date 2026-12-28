import { CharacterQuota } from "./character-quota.js";
import { ApiError } from "./errors.js";
import { HELP_TEXT } from "./help.js";
import { LANGUAGES } from "./languages.js";
import { PLANS } from "./plans.js";
import { RequestLimiter } from "./request-limiter.js";
import { errorResponse, ok } from "./responses.js";
import { parseDetection, parseTranslation } from "./validation.js";

/**
 * The gateway without the HTTP server around it.
 *
 * `handle` takes `{ method, path, headers, body }` with a parsed body and resolves to `{ status, body }`.
 * `now` returns the current time in milliseconds since the epoch.
 */
export function createApp({ accounts, engine, now = Date.now }) {
  const limiter = new RequestLimiter(now);
  const quota = new CharacterQuota(now);

  const routes = {
    "POST /v1/translate": translate,
    "POST /v1/detect": detect,
    "GET /v1/languages": languages,
    "GET /v1/usage": usage,
    "GET /v1/help": () => ok(HELP_TEXT),
  };

  async function handle(request) {
    try {
      const route = routes[`${request.method} ${request.path}`];
      if (!route) {
        throw new ApiError(404, "not_found", `There is no ${request.method} ${request.path}`);
      }
      return await route(request);
    } catch (error) {
      if (!(error instanceof ApiError)) {
        throw error;
      }
      return errorResponse(error);
    }
  }

  async function translate(request) {
    const account = accounts.authenticate(request.headers);
    const { text, targets } = parseTranslation(request.body);
    admitRequest(account);
    const characters = [...text].length * targets.length;
    if (!quota.tryUse(account.id, characters, PLANS[account.plan].charactersPerDay)) {
      const message = "The translation does not fit into the daily character quota";
      throw limitError("quota_exceeded", message, quota.msUntilReset());
    }
    const translated = await Promise.all(targets.map((target) => engine.translate(text, target)));
    return ok({ translations: Object.fromEntries(targets.map((target, i) => [target, translated[i]])) });
  }

  async function detect(request) {
    const account = accounts.authenticate(request.headers);
    const { text } = parseDetection(request.body);
    admitRequest(account);
    return ok({ language: await engine.detect(text) });
  }

  function languages(request) {
    accounts.authenticate(request.headers);
    return ok({ languages: LANGUAGES });
  }

  function usage(request) {
    const account = accounts.authenticate(request.headers);
    return ok({ plan: account.plan, charactersToday: quota.used(account.id) });
  }

  function admitRequest(account) {
    const plan = PLANS[account.plan];
    if (!limiter.tryTake(account.id, plan)) {
      throw limitError("rate_limited", "Too many requests", limiter.msUntilToken(account.id, plan));
    }
  }

  return { handle };
}

function limitError(code, message, waitMs) {
  return new ApiError(429, code, message, { retryAfterSeconds: Math.ceil(waitMs / 1000) });
}

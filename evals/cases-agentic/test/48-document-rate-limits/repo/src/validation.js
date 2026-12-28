import { ApiError } from "./errors.js";
import { LANGUAGES } from "./languages.js";

const MAX_TEXT_LENGTH = 5_000;
const MAX_TARGETS = 8;

export function parseTranslation(body) {
  const text = requireText(body);
  const { targets } = body;
  if (!Array.isArray(targets) || targets.length === 0) {
    throw invalid('"targets" must be a non-empty list of language codes');
  }
  if (targets.length > MAX_TARGETS) {
    throw invalid(`"targets" must not have more than ${MAX_TARGETS} languages`);
  }
  const unknown = targets.find((target) => !LANGUAGES.includes(target));
  if (unknown !== undefined) {
    throw invalid(`Unknown language ${JSON.stringify(unknown)} in "targets"`);
  }
  return { text, targets };
}

export function parseDetection(body) {
  return { text: requireText(body) };
}

function requireText(body) {
  const text = body?.text;
  if (typeof text !== "string" || text.trim() === "") {
    throw invalid('"text" must be a non-empty string');
  }
  if ([...text].length > MAX_TEXT_LENGTH) {
    throw invalid(`"text" must not be longer than ${MAX_TEXT_LENGTH} characters`);
  }
  return text;
}

function invalid(message) {
  return new ApiError(400, "invalid_request", message);
}

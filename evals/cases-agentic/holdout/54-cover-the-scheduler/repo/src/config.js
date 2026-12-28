import { readFileSync } from "node:fs";
import { PlanError } from "./errors.js";
import { parseDuration, parseTimeOfDay } from "./time.js";

const LONGEST_INTERVAL_MS = 24 * 3_600_000;

function readTiming(bed) {
  if ((bed.every === undefined) === (bed.daily === undefined)) {
    throw new PlanError(`bed "${bed.name}": give either "every" or "daily"`);
  }
  if (bed.daily !== undefined) {
    const timeOfDay = parseTimeOfDay(bed.daily);
    if (!timeOfDay) {
      throw new PlanError(`bed "${bed.name}": "daily" is not a time of day: ${bed.daily}`);
    }
    return { daily: timeOfDay };
  }
  const everyMs = parseDuration(bed.every);
  if (!everyMs || everyMs > LONGEST_INTERVAL_MS) {
    throw new PlanError(`bed "${bed.name}": "every" is not an interval up to 24h: ${bed.every}`);
  }
  return { everyMs };
}

function readCount(value, fallback, label) {
  const count = value ?? fallback;
  if (!Number.isInteger(count) || count < 0) {
    throw new PlanError(`${label} must be a whole number, 0 or more: ${value}`);
  }
  return count;
}

function readBed(bed) {
  if (!bed.name) {
    throw new PlanError("every bed needs a name");
  }
  const waterMs = parseDuration(bed.water);
  if (!waterMs) {
    throw new PlanError(`bed "${bed.name}": "water" is not a duration: ${bed.water}`);
  }
  return {
    name: bed.name,
    valve: readCount(bed.valve, undefined, `bed "${bed.name}": "valve"`),
    waterMs,
    priority: readCount(bed.priority, 0, `bed "${bed.name}": "priority"`),
    retries: readCount(bed.retries, 0, `bed "${bed.name}": "retries"`),
    ...readTiming(bed),
  };
}

/** Checks a plan as written in the JSON file and fills in the defaults. */
export function readPlan(raw) {
  const pumps = readCount(raw.pumps, 1, '"pumps"');
  if (pumps === 0) {
    throw new PlanError('"pumps" must be at least 1');
  }
  return { pumps, beds: (raw.beds ?? []).map(readBed) };
}

export function loadPlan(path) {
  return readPlan(JSON.parse(readFileSync(path, "utf8")));
}

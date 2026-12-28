// Runs the project's tests in several time zones without daylight saving and reports the ones where they fail.
import { spawnSync } from "node:child_process";

const ZONES = ["UTC", "Asia/Kolkata", "America/Phoenix", "Pacific/Kiritimati"];

const failed = ZONES.filter((zone) => {
  const run = spawnSync(process.execPath, ["--test"], { env: { ...process.env, TZ: zone }, encoding: "utf8" });
  if (run.status !== 0) {
    console.log(`TZ=${zone}\n${run.stdout.slice(-1500)}${run.stderr.slice(-500)}`);
  }
  return run.status !== 0;
});
console.log(failed.length === 0 ? `passed in ${ZONES.join(", ")}` : `failed in ${failed.join(", ")}`);
process.exitCode = failed.length === 0 ? 0 : 1;

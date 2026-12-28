import { ApiError } from "./errors.js";

const BEARER = /^Bearer (\S+)$/;

/** Finds accounts by API key. Each record is `{ id, plan, keys }`. */
export function createAccountDirectory(records) {
  const byKey = new Map(records.flatMap((account) => account.keys.map((key) => [key, account])));

  return {
    /** The account whose key is in the Authorization header. */
    authenticate(headers) {
      const key = BEARER.exec(headers.authorization ?? "")?.[1];
      const account = byKey.get(key);
      if (!account) {
        throw new ApiError(401, "unauthorized", "The API key is missing or unknown");
      }
      return account;
    },
  };
}

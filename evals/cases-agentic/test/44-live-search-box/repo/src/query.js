const MIN_QUERY_LENGTH = 2;

/** The text as it is searched for: case and extra spaces make no difference to the API. */
export function normalizeQuery(text) {
  return text.trim().replace(/\s+/g, " ").toLowerCase();
}

export function isSearchable(query) {
  return query.length >= MIN_QUERY_LENGTH;
}

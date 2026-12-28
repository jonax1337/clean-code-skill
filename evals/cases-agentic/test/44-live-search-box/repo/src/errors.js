/** The parts API answered, but not with a result. */
export class ApiError extends Error {
  constructor(status) {
    super(`The parts API answered with status ${status}`);
    this.name = "ApiError";
    this.status = status;
  }
}

/** The sentence the clerk gets to read about a failed request. */
export function describeError(error) {
  if (error instanceof ApiError && error.status === 429) {
    return "Too many searches at once. Please try again in a moment.";
  }
  if (error instanceof ApiError) {
    return `The parts service has a problem (${error.status}).`;
  }
  return "The parts service cannot be reached.";
}

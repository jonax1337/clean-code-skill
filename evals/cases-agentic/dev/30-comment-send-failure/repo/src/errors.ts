export type ApiErrorKind = "offline" | "timeout" | "rejected" | "server";

export class ApiError extends Error {
  readonly kind: ApiErrorKind;

  constructor(kind: ApiErrorKind, message: string, options?: ErrorOptions) {
    super(message, options);
    this.name = "ApiError";
    this.kind = kind;
  }
}

/** The sentence the panel shows for a failed request. */
export function describeError(error: unknown): string {
  if (!(error instanceof ApiError)) {
    return "Something went wrong. Please try again.";
  }
  switch (error.kind) {
    case "offline":
      return "You are offline. Please try again when you have a connection.";
    case "timeout":
      return "The server did not answer in time. Please try again.";
    case "rejected":
      return `The server did not accept this: ${error.message}`;
    case "server":
      return "The server has a problem. Please try again later.";
  }
}

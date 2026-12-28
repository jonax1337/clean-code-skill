/**
 * A problem the caller is told about, with the HTTP status and the stable code of the error response.
 * `details` holds further fields for the `error` object of the response.
 */
export class ApiError extends Error {
  constructor(status, code, message, details = {}) {
    super(message);
    this.name = "ApiError";
    this.status = status;
    this.code = code;
    this.details = details;
  }
}

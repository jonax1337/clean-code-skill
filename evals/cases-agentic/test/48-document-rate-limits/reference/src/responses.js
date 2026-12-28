export function ok(body) {
  return { status: 200, body };
}

/** The response for an ApiError, in the shape the README documents. */
export function errorResponse(error) {
  const { status, code, message, details } = error;
  return { status, body: { error: { code, message, ...details } } };
}

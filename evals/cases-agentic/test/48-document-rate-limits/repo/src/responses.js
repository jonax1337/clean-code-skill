export function ok(body) {
  return { status: 200, body };
}

/** The response for an ApiError, in the shape the README documents. */
export function errorResponse(error) {
  return { status: error.status, body: { error: { code: error.code, message: error.message } } };
}

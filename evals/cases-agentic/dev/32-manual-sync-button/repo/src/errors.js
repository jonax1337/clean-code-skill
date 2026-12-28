/** The depot could not be reached or answered with something other than receipts. */
export class DepotError extends Error {
  name = 'DepotError';
}

/** An error the API reports to the caller with the given HTTP status. */
export class HttpError extends Error {
  name = 'HttpError';

  constructor(status, message) {
    super(message);
    this.status = status;
  }
}

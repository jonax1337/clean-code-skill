/** The plan cannot be used as written. The message names the bed and the field. */
export class PlanError extends Error {
  constructor(message) {
    super(message);
    this.name = "PlanError";
  }
}

/** The controller board refused a command or did not answer. */
export class BoardError extends Error {
  constructor(message, options) {
    super(message, options);
    this.name = "BoardError";
  }
}

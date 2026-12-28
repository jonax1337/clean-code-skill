/** Something the producer typed cannot be done. The message is shown to them as it is. */
export class UserError extends Error {
  override name = "UserError";
}

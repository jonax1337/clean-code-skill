function timestamp(at) {
  return new Date(at).toISOString().replace(".000Z", "Z");
}

/** One log line for a scheduler event. */
export function formatEvent(event) {
  const start = `${timestamp(event.at)} ${event.job} ${event.type}`;
  if (event.type !== "failed") {
    return start;
  }
  const outlook = event.retryAt === null ? "no retry" : `retry at ${timestamp(event.retryAt)}`;
  return `${start}: ${event.error.message} (${outlook})`;
}

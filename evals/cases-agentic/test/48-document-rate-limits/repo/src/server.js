import http from "node:http";

const MAX_BODY_BYTES = 256 * 1024;

/** Connects the app to Node's HTTP server. Everything about the API itself is in app.js. */
export function createServer(app) {
  return http.createServer(async (incoming, outgoing) => {
    try {
      const response = await app.handle({
        method: incoming.method,
        path: new URL(incoming.url, "http://gateway").pathname,
        headers: incoming.headers,
        body: parseJson(await readBody(incoming)),
      });
      send(outgoing, response);
    } catch (error) {
      console.error(error);
      send(outgoing, { status: 500, body: { error: { code: "internal", message: "Internal error" } } });
    }
  });
}

function send(outgoing, { status, body }) {
  const isText = typeof body === "string";
  outgoing.writeHead(status, { "content-type": isText ? "text/plain; charset=utf-8" : "application/json" });
  outgoing.end(isText ? body : JSON.stringify(body));
}

async function readBody(incoming) {
  const chunks = [];
  let size = 0;
  for await (const chunk of incoming) {
    size += chunk.length;
    if (size > MAX_BODY_BYTES) {
      return "";
    }
    chunks.push(chunk);
  }
  return Buffer.concat(chunks).toString("utf8");
}

/** The parsed body, or undefined when it is not JSON; the validation then rejects the request. */
function parseJson(text) {
  try {
    return JSON.parse(text);
  } catch {
    return undefined;
  }
}

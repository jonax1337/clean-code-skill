import { createServer } from 'node:http';

/** An HTTP server that passes every request to the app. */
export function createHttpServer(app) {
  return createServer(async (request, response) => {
    request.resume();
    const { pathname } = new URL(request.url, 'http://localhost');
    const { status, body } = await app.handle({ method: request.method, path: pathname });
    response.writeHead(status, { 'content-type': 'application/json' });
    response.end(JSON.stringify(body));
  });
}

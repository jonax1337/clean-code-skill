import assert from "node:assert/strict";
import { test } from "node:test";
import { HttpCommentApi } from "../src/api.ts";
import type { ApiErrorKind } from "../src/errors.ts";
import { comment } from "./fakes.ts";

function apiAnswering(answer: () => Response): { api: HttpCommentApi; requests: Request[] } {
  const requests: Request[] = [];
  const api = new HttpCommentApi({
    baseUrl: "https://maintenance.example",
    fetch: async (url, init) => {
      requests.push(new Request(url, init));
      return answer();
    },
  });
  return { api, requests };
}

test("a comment is posted as JSON to its order", async () => {
  const { api, requests } = apiAnswering(() => Response.json(comment("c-1")));
  const saved = await api.postComment("wo/7", { body: "Valve replaced", clientKey: "key-1" });

  assert.deepEqual(saved, comment("c-1"));
  assert.equal(requests[0]?.method, "POST");
  assert.equal(requests[0]?.url, "https://maintenance.example/orders/wo%2F7/comments");
  assert.deepEqual(await requests[0]?.json(), { body: "Valve replaced", clientKey: "key-1" });
});

test("failures are reported by kind", async () => {
  const failures: [ApiErrorKind, () => Response][] = [
    ["rejected", () => new Response("comment is too long", { status: 422 })],
    ["server", () => new Response("", { status: 503 })],
    [
      "timeout",
      () => {
        throw new DOMException("timed out", "TimeoutError");
      },
    ],
    [
      "offline",
      () => {
        throw new TypeError("fetch failed");
      },
    ],
  ];
  for (const [kind, answer] of failures) {
    const { api } = apiAnswering(answer);
    await assert.rejects(api.listComments("wo-7"), { name: "ApiError", kind });
  }
});

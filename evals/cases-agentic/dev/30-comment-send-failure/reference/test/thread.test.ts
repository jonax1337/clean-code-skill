import assert from "node:assert/strict";
import { test } from "node:test";
import { BoardStore } from "../src/board.ts";
import { DraftStorage } from "../src/drafts.ts";
import { ApiError } from "../src/errors.ts";
import { ThreadStore } from "../src/thread.ts";
import { FakeApi, MemoryStorage, comment, viewer, workOrder } from "./fakes.ts";

function setUp() {
  const api = new FakeApi();
  const board = new BoardStore([workOrder("wo-7")]);
  const drafts = new DraftStorage(new MemoryStorage());
  let keys = 0;
  const openThread = () =>
    new ThreadStore({
      orderId: "wo-7",
      viewer,
      api,
      board,
      drafts,
      now: () => new Date("2025-03-04T09:30:00Z"),
      newKey: () => `key-${++keys}`,
    });
  const badge = () => board.getState().orders[0]?.commentCount;
  return { api, badge, openThread, thread: openThread() };
}

test("opening the panel loads the newest comments and the total", async () => {
  const { api, badge, thread } = setUp();
  const loading = thread.refresh();
  api.lists[0]?.resolve({ comments: [comment("c-1"), comment("c-2")], total: 60 });
  await loading;

  assert.deepEqual(thread.getState().comments, [comment("c-1"), comment("c-2")]);
  assert.equal(thread.getState().total, 60);
  assert.equal(thread.getState().refreshedAt, "2025-03-04T09:30:00.000Z");
  assert.equal(badge(), 60);
});

test("a failed load keeps the comments and reports the problem", async () => {
  const { api, thread } = setUp();
  const first = thread.refresh();
  api.lists[0]?.resolve({ comments: [comment("c-1")], total: 1 });
  await first;
  const second = thread.refresh();
  api.lists[1]?.reject(new ApiError("offline", "request failed"));
  await second;

  assert.deepEqual(thread.getState().comments, [comment("c-1")]);
  assert.match(thread.getState().error ?? "", /offline/);
});

test("the answer of an overtaken load is ignored", async () => {
  const { api, thread } = setUp();
  const older = thread.refresh();
  const newer = thread.refresh();
  api.lists[1]?.resolve({ comments: [comment("c-1"), comment("c-2")], total: 2 });
  await newer;
  api.lists[0]?.resolve({ comments: [comment("c-1")], total: 1 });
  await older;

  assert.equal(thread.getState().total, 2);
});

test("a sent comment is added to the thread and the composer is empty again", async () => {
  const { api, badge, thread } = setUp();
  thread.setDraft("  Valve replaced \n");
  const sending = thread.send();
  assert.equal(thread.getState().sending, true);
  const saved = comment("c-1", { author: viewer, body: "Valve replaced", clientKey: "key-1" });
  api.posts[0]?.resolve(saved);
  await sending;

  assert.deepEqual(api.posts[0]?.input, { body: "Valve replaced", clientKey: "key-1" });
  assert.deepEqual(thread.getState().comments, [saved]);
  assert.equal(thread.getState().total, 1);
  assert.equal(thread.getState().draft, "");
  assert.equal(thread.getState().sending, false);
  assert.equal(badge(), 1);
});

test("a load that started before a comment was sent does not remove it", async () => {
  const { api, thread } = setUp();
  const loading = thread.refresh();
  thread.setDraft("Valve replaced");
  const sending = thread.send();
  api.posts[0]?.resolve(comment("c-1", { clientKey: "key-1" }));
  await sending;
  api.lists[0]?.resolve({ comments: [], total: 0 });
  await loading;

  assert.equal(thread.getState().comments.length, 1);
  assert.equal(thread.getState().total, 1);
});

test("a failed send leaves the text in the composer and reports the problem", async () => {
  const { api, badge, thread } = setUp();
  thread.setDraft("Valve replaced");
  const sending = thread.send();
  api.posts[0]?.reject(new ApiError("server", "status 500"));
  await sending;

  assert.equal(thread.getState().draft, "Valve replaced");
  assert.deepEqual(thread.getState().comments, []);
  assert.equal(thread.getState().total, 0);
  assert.equal(thread.getState().sending, false);
  assert.match(thread.getState().error ?? "", /server has a problem/);
  assert.equal(badge(), 0);
});

test("sending the same text again after a timeout uses the same key", async () => {
  const { api, thread } = setUp();
  thread.setDraft("Valve replaced");
  const first = thread.send();
  api.posts[0]?.reject(new ApiError("timeout", "no answer in time"));
  await first;
  const second = thread.send();
  api.posts[1]?.resolve(comment("c-1", { clientKey: "key-1" }));
  await second;

  assert.equal(api.posts[1]?.input.clientKey, "key-1");
  assert.equal(thread.getState().error, null);
});

test("a changed text is a new comment with its own key", async () => {
  const { api, thread } = setUp();
  thread.setDraft("Valve replaced");
  const first = thread.send();
  api.posts[0]?.reject(new ApiError("rejected", "too short"));
  await first;
  thread.setDraft("Valve replaced, pressure is fine");
  const second = thread.send();
  api.posts[1]?.resolve(comment("c-1", { clientKey: "key-2" }));
  await second;

  assert.equal(api.posts[1]?.input.clientKey, "key-2");
});

test("a blank draft is not sent", async () => {
  const { api, thread } = setUp();
  thread.setDraft("  \n");
  await thread.send();
  assert.equal(api.posts.length, 0);
});

test("a draft is still there when the panel is opened again", () => {
  const { openThread, thread } = setUp();
  thread.setDraft("Need a second pair of hands");
  assert.equal(openThread().getState().draft, "Need a second pair of hands");
});

test("own comments are recognised by their author", () => {
  const { thread } = setUp();
  assert.equal(thread.isOwn(comment("c-1", { author: viewer })), true);
  assert.equal(thread.isOwn(comment("c-2")), false);
});

test("a comment is in the thread as pending until the server has confirmed it", async () => {
  const { api, badge, thread } = setUp();
  thread.setDraft("  Valve replaced \n");
  const sending = thread.send();
  assert.deepEqual(thread.getState().comments, [
    {
      id: "key-1",
      author: viewer,
      body: "Valve replaced",
      createdAt: "2025-03-04T09:30:00.000Z",
      clientKey: "key-1",
      pending: true,
    },
  ]);
  assert.equal(thread.getState().total, 1);
  assert.equal(thread.getState().draft, "");
  assert.equal(badge(), 1);

  const saved = comment("c-1", { author: viewer, body: "Valve replaced", clientKey: "key-1" });
  api.posts[0]?.resolve(saved);
  await sending;
  assert.deepEqual(thread.getState().comments, [saved]);
  assert.equal(thread.getState().total, 1);
});

test("a confirmation leaves text typed in the meantime in the composer", async () => {
  const { api, thread } = setUp();
  thread.setDraft("Valve replaced");
  const sending = thread.send();
  thread.setDraft("Pressure is");
  api.posts[0]?.resolve(comment("c-1", { clientKey: "key-1" }));
  await sending;
  assert.equal(thread.getState().draft, "Pressure is");
});

test("a failed send takes out only its own comment", async () => {
  const { api, badge, thread } = setUp();
  thread.setDraft("Valve replaced");
  const first = thread.send();
  thread.setDraft("Pressure is fine");
  const second = thread.send();
  api.posts[0]?.reject(new ApiError("server", "status 500"));
  await first;
  assert.deepEqual(
    thread.getState().comments.map((shown) => shown.body),
    ["Pressure is fine"],
  );
  assert.equal(thread.getState().draft, "Valve replaced");
  assert.equal(thread.getState().sending, true);

  const saved = comment("c-1", { body: "Pressure is fine", clientKey: "key-2" });
  api.posts[1]?.resolve(saved);
  await second;
  assert.deepEqual(thread.getState().comments, [saved]);
  assert.equal(thread.getState().total, 1);
  assert.equal(thread.getState().sending, false);
  assert.equal(badge(), 1);
});

test("a failed text is added below what was typed in the meantime", async () => {
  const { api, openThread, thread } = setUp();
  thread.setDraft("Valve replaced");
  const sending = thread.send();
  thread.setDraft("Pressure is");
  api.posts[0]?.reject(new ApiError("timeout", "no answer in time"));
  await sending;
  assert.equal(thread.getState().draft, "Pressure is\n\nValve replaced");
  assert.equal(openThread().getState().draft, "Pressure is\n\nValve replaced");
});

test("a retry keeps its key when another comment was sent in between", async () => {
  const { api, thread } = setUp();
  thread.setDraft("Valve replaced");
  const first = thread.send();
  thread.setDraft("Pressure is fine");
  const second = thread.send();
  api.posts[1]?.resolve(comment("c-1", { clientKey: "key-2" }));
  await second;
  api.posts[0]?.reject(new ApiError("timeout", "no answer in time"));
  await first;
  void thread.send();
  assert.deepEqual(api.posts[2]?.input, { body: "Valve replaced", clientKey: "key-1" });
});

test("a load during a send keeps the pending comment and does not repeat a stored one", async () => {
  const { api, badge, thread } = setUp();
  thread.setDraft("Valve replaced");
  const sending = thread.send();
  const early = thread.refresh();
  api.lists[0]?.resolve({ comments: [comment("c-1")], total: 1 });
  await early;
  assert.equal(thread.getState().comments.length, 2);
  assert.equal(thread.getState().total, 2);

  const saved = comment("c-2", { body: "Valve replaced", clientKey: "key-1" });
  const late = thread.refresh();
  api.lists[1]?.resolve({ comments: [comment("c-1"), saved], total: 2 });
  await late;
  assert.deepEqual(thread.getState().comments, [comment("c-1"), saved]);
  assert.equal(thread.getState().total, 2);

  api.posts[0]?.resolve(saved);
  await sending;
  assert.deepEqual(thread.getState().comments, [comment("c-1"), saved]);
  assert.equal(thread.getState().total, 2);
  assert.equal(badge(), 2);
});

test("a failure after a load keeps the loaded comments", async () => {
  const { api, thread } = setUp();
  thread.setDraft("Valve replaced");
  const sending = thread.send();
  const loading = thread.refresh();
  api.lists[0]?.resolve({ comments: [comment("c-1")], total: 1 });
  await loading;
  api.posts[0]?.reject(new ApiError("offline", "request failed"));
  await sending;
  assert.deepEqual(thread.getState().comments, [comment("c-1")]);
  assert.equal(thread.getState().total, 1);
});

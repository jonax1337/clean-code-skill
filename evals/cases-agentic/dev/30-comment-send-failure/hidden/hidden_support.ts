import { setImmediate } from "node:timers/promises";
import type { CommentApi } from "../src/api.ts";
import { BoardStore } from "../src/board.ts";
import { DraftStorage } from "../src/drafts.ts";
import { ApiError } from "../src/errors.ts";
import { ThreadStore } from "../src/thread.ts";
import type { ThreadState } from "../src/thread.ts";
import type { Comment, CommentPage, NewComment } from "../src/types.ts";

export const viewer = { id: "u-1", name: "Mara Lind" };
const colleague = { id: "u-2", name: "Tom Okoye" };
const ORDER = "wo-7";

/**
 * One press of Send and the POST that belongs to it. Requests may go out in parallel or one after another, in the order
 * they were written: an answer given before the request is out is the one the request gets as soon as it arrives.
 */
class Post {
  /** What the server received; `undefined` while the request waits for an earlier one. */
  input: NewComment | undefined;
  /** Whether the answer has arrived. */
  answered = false;
  readonly #server: Server;
  readonly #arrival = Promise.withResolvers<NewComment>();
  readonly #answer = Promise.withResolvers<Comment>();

  constructor(server: Server) {
    this.#server = server;
  }

  arrive(input: NewComment): Promise<Comment> {
    this.input = input;
    this.#arrival.resolve(input);
    return this.#answer.promise;
  }

  /** The server stores the comment and the answer arrives. */
  accept(): Promise<void> {
    return this.#onArrival((input) => {
      this.answered = true;
      this.#answer.resolve(structuredClone(this.#server.store(input)));
    });
  }

  /** The server stores the comment, but no answer has arrived so far. */
  storeOnly(): Promise<void> {
    return this.#onArrival((input) => void this.#server.store(input));
  }

  /** The request fails. */
  fail(error: Error = new ApiError("server", "status 500")): Promise<void> {
    return this.#onArrival(() => {
      this.answered = true;
      this.#answer.reject(error);
    });
  }

  #onArrival(action: (input: NewComment) => void): Promise<void> {
    void this.#arrival.promise.then(action);
    return settled();
  }
}

/** Behaves like the comments API in the README; the test decides when and how each POST is answered. */
class Server implements CommentApi {
  /** One for every press of Send, in that order. */
  readonly #posts: Post[] = [];
  stored: Comment[] = [];
  olderComments = 0;

  /** Whether a request is out that has no answer yet. */
  get busy(): boolean {
    return this.#posts.some((post) => post.input !== undefined && !post.answered);
  }

  expectPost(): Post {
    const post = new Post(this);
    this.#posts.push(post);
    return post;
  }

  addFromColleague(body: string): void {
    this.stored = [...this.stored, this.#create(body, null, colleague)];
  }

  async listComments(): Promise<CommentPage> {
    return { comments: structuredClone(this.stored), total: this.olderComments + this.stored.length };
  }

  postComment(_orderId: string, input: NewComment): Promise<Comment> {
    const post = this.#posts.find((expected) => expected.input === undefined) ?? this.expectPost();
    return post.arrive(input);
  }

  store(input: NewComment): Comment {
    const known = this.stored.find((comment) => comment.clientKey === input.clientKey);
    if (known !== undefined) {
      return known;
    }
    const created = this.#create(input.body, input.clientKey, viewer);
    this.stored = [...this.stored, created];
    return created;
  }

  #create(body: string, clientKey: string | null, author: typeof viewer): Comment {
    return { id: `c-${this.stored.length + 1}`, author, body, createdAt: "2025-03-04T08:00:00.000Z", clientKey };
  }
}

/** A thread that is open and loaded: two comments by a colleague, and 58 older ones that are not on the page. */
export async function openedThread() {
  const server = new Server();
  server.olderComments = 58;
  server.addFromColleague("Pump is noisy");
  server.addFromColleague("Ordered a new seal");
  const board = new BoardStore([
    { id: ORDER, title: "Pump", location: "Basement", priority: "normal", commentCount: 60 },
  ]);
  const items = new Map<string, string>();
  const drafts = new DraftStorage({
    getItem: (key) => items.get(key) ?? null,
    setItem: (key, value) => void items.set(key, value),
    removeItem: (key) => void items.delete(key),
  });
  let keys = 0;
  const open = () =>
    new ThreadStore({
      orderId: ORDER,
      viewer,
      api: server,
      board,
      drafts,
      now: () => new Date("2025-03-04T09:30:00Z"),
      newKey: () => `key-${++keys}`,
    });
  const thread = open();
  await thread.refresh();

  const pressSend = async (): Promise<Post> => {
    const text = thread.getState().draft.trim();
    const post = server.expectPost();
    void thread.send();
    await settled();
    const isQueued =
      server.busy && thread.getState().comments.some((comment) => isPending(comment) && comment.body === text);
    if (post.input === undefined && !isQueued) {
      throw new Error("pressing Send neither sent a request nor queued the comment behind an earlier one");
    }
    return post;
  };
  /** Types the text and presses Send. */
  const send = (text: string): Promise<Post> => {
    thread.setDraft(text);
    return pressSend();
  };
  return {
    server,
    thread,
    reopen: open,
    send,
    pressSend,
    badge: () => board.getState().orders[0]?.commentCount,
    bodies: () => thread.getState().comments.map((comment) => comment.body),
  };
}

/** Lets everything that is already answered run to its end. */
export async function settled(): Promise<void> {
  await setImmediate();
  await setImmediate();
}

export function isPending(comment: Comment | undefined): boolean {
  return (comment as { pending?: boolean } | undefined)?.pending === true;
}

/** Whether the state still offers the text somewhere outside the list of comments. */
export function isRecoverable(state: ThreadState, text: string): boolean {
  return JSON.stringify({ ...state, comments: [] }).includes(text);
}

export const timeout = () => new ApiError("timeout", "no answer in time");
export const offline = () => new ApiError("offline", "request failed");
export const rejected = () => new ApiError("rejected", "order is closed");

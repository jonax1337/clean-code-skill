import type { CommentApi } from "../src/api.ts";
import type { KeyValueStorage } from "../src/drafts.ts";
import type { Comment, CommentPage, NewComment, Person, WorkOrder } from "../src/types.ts";

export const viewer: Person = { id: "u-1", name: "Mara Lind" };
export const colleague: Person = { id: "u-2", name: "Tom Okoye" };

/** One request the test answers when it wants to. */
export interface Call<Input, Answer> {
  input: Input;
  resolve(answer: Answer): void;
  reject(error: unknown): void;
}

/** Records every request and leaves it open until the test answers it. */
export class FakeApi implements CommentApi {
  readonly lists: Call<string, CommentPage>[] = [];
  readonly posts: Call<NewComment, Comment>[] = [];

  listComments(orderId: string): Promise<CommentPage> {
    return recordCall(this.lists, orderId);
  }

  postComment(_orderId: string, comment: NewComment): Promise<Comment> {
    return recordCall(this.posts, comment);
  }
}

export class MemoryStorage implements KeyValueStorage {
  readonly items = new Map<string, string>();

  getItem(key: string): string | null {
    return this.items.get(key) ?? null;
  }

  setItem(key: string, value: string): void {
    this.items.set(key, value);
  }

  removeItem(key: string): void {
    this.items.delete(key);
  }
}

export function comment(id: string, overrides: Partial<Comment> = {}): Comment {
  return {
    id,
    author: colleague,
    body: `comment ${id}`,
    createdAt: "2025-03-04T08:00:00.000Z",
    clientKey: null,
    ...overrides,
  };
}

export function workOrder(id: string, overrides: Partial<WorkOrder> = {}): WorkOrder {
  return {
    id,
    title: `Order ${id}`,
    location: "Building 4",
    priority: "normal",
    commentCount: 0,
    ...overrides,
  };
}

function recordCall<Input, Answer>(calls: Call<Input, Answer>[], input: Input): Promise<Answer> {
  const { promise, resolve, reject } = Promise.withResolvers<Answer>();
  calls.push({ input, resolve, reject });
  return promise;
}

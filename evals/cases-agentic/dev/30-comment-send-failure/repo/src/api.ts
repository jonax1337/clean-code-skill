import { ApiError } from "./errors.ts";
import type { Comment, CommentPage, NewComment } from "./types.ts";

export interface CommentApi {
  listComments(orderId: string): Promise<CommentPage>;
  postComment(orderId: string, comment: NewComment): Promise<Comment>;
}

export interface HttpCommentApiOptions {
  baseUrl: string;
  fetch?: typeof fetch;
  timeoutMs?: number;
}

const DEFAULT_TIMEOUT_MS = 10_000;

export class HttpCommentApi implements CommentApi {
  readonly #baseUrl: string;
  readonly #fetch: typeof fetch;
  readonly #timeoutMs: number;

  constructor(options: HttpCommentApiOptions) {
    this.#baseUrl = options.baseUrl;
    this.#fetch = options.fetch ?? globalThis.fetch.bind(globalThis);
    this.#timeoutMs = options.timeoutMs ?? DEFAULT_TIMEOUT_MS;
  }

  async listComments(orderId: string): Promise<CommentPage> {
    return (await this.#request("GET", orderId)) as CommentPage;
  }

  async postComment(orderId: string, comment: NewComment): Promise<Comment> {
    return (await this.#request("POST", orderId, comment)) as Comment;
  }

  async #request(method: string, orderId: string, payload?: NewComment): Promise<unknown> {
    const url = `${this.#baseUrl}/orders/${encodeURIComponent(orderId)}/comments`;
    try {
      const response = await this.#fetch(url, {
        method,
        headers: payload ? { "Content-Type": "application/json" } : {},
        body: payload ? JSON.stringify(payload) : null,
        signal: AbortSignal.timeout(this.#timeoutMs),
      });
      if (!response.ok) {
        throw await errorFor(response);
      }
      return await response.json();
    } catch (error) {
      throw asApiError(error);
    }
  }
}

async function errorFor(response: Response): Promise<ApiError> {
  const text = await response.text();
  return new ApiError(response.status >= 500 ? "server" : "rejected", text || `status ${response.status}`);
}

function asApiError(error: unknown): ApiError {
  if (error instanceof ApiError) {
    return error;
  }
  if (error instanceof DOMException && error.name === "TimeoutError") {
    return new ApiError("timeout", "no answer in time", { cause: error });
  }
  return new ApiError("offline", "request failed", { cause: error });
}

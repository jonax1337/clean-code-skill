import type { CommentApi } from "./api.ts";
import type { BoardStore } from "./board.ts";
import type { DraftStorage } from "./drafts.ts";
import { describeError } from "./errors.ts";
import { Observable } from "./observable.ts";
import type { Comment, Person } from "./types.ts";

export interface ThreadState {
  /** The newest comments, oldest first. */
  comments: Comment[];
  /** The number of all comments on the order, including older ones that are not in `comments`. */
  total: number;
  /** The text in the composer. */
  draft: string;
  /** True while a send is waiting for its answer. */
  sending: boolean;
  /** What went wrong with the latest request, ready to be shown. */
  error: string | null;
  /** When the comments were last loaded, as an ISO 8601 timestamp in UTC. */
  refreshedAt: string | null;
}

export interface ThreadOptions {
  orderId: string;
  /** The person using the app. */
  viewer: Person;
  api: CommentApi;
  board: BoardStore;
  drafts: DraftStorage;
  now?: () => Date;
  newKey?: () => string;
}

/** The comments of one work order and the composer below them. */
export class ThreadStore extends Observable<ThreadState> {
  readonly #orderId: string;
  readonly #viewer: Person;
  readonly #api: CommentApi;
  readonly #board: BoardStore;
  readonly #drafts: DraftStorage;
  readonly #now: () => Date;
  readonly #newKey: () => string;
  /** The key the current draft was sent with, so that sending it again cannot create a second comment. */
  #draftKey: string | null = null;
  /** Goes up whenever `comments` changes or a newer load starts, which makes a running load outdated. */
  #revision = 0;

  constructor(options: ThreadOptions) {
    super({
      comments: [],
      total: 0,
      draft: options.drafts.load(options.orderId),
      sending: false,
      error: null,
      refreshedAt: null,
    });
    this.#orderId = options.orderId;
    this.#viewer = options.viewer;
    this.#api = options.api;
    this.#board = options.board;
    this.#drafts = options.drafts;
    this.#now = options.now ?? (() => new Date());
    this.#newKey = options.newKey ?? (() => crypto.randomUUID());
  }

  /** Loads the newest comments. Called when the panel opens and then regularly. */
  async refresh(): Promise<void> {
    const revision = ++this.#revision;
    try {
      const page = await this.#api.listComments(this.#orderId);
      if (revision === this.#revision) {
        this.#showComments(page.comments, page.total);
        this.update({ refreshedAt: this.#now().toISOString() });
      }
    } catch (error) {
      if (revision === this.#revision) {
        this.update({ error: describeError(error) });
      }
    }
  }

  setDraft(text: string): void {
    if (text !== this.getState().draft) {
      this.#draftKey = null;
      this.#changeDraft(text);
    }
  }

  /** Sends the text in the composer. A failure is reported in `error`, not thrown. */
  async send(): Promise<void> {
    const body = this.getState().draft.trim();
    if (body === "" || this.getState().sending) {
      return;
    }
    this.#draftKey ??= this.#newKey();
    this.update({ sending: true, error: null });
    try {
      const comment = await this.#api.postComment(this.#orderId, { body, clientKey: this.#draftKey });
      this.#draftKey = null;
      this.#addComment(comment);
      this.#changeDraft("");
    } catch (error) {
      this.update({ error: describeError(error) });
    } finally {
      this.update({ sending: false });
    }
  }

  /** Whether the viewer wrote the comment; the UI aligns those to the right. */
  isOwn(comment: Comment): boolean {
    return comment.author.id === this.#viewer.id;
  }

  #addComment(comment: Comment): void {
    this.#revision++;
    const { comments, total } = this.getState();
    if (comments.some((known) => known.id === comment.id)) {
      return;
    }
    this.#showComments([...comments, comment], total + 1);
  }

  #showComments(comments: Comment[], total: number): void {
    this.update({ comments, total });
    this.#board.setCommentCount(this.#orderId, total);
  }

  #changeDraft(text: string): void {
    this.update({ draft: text });
    this.#drafts.save(this.#orderId, text);
  }
}

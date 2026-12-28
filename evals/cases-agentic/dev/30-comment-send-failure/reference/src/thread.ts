import type { CommentApi } from "./api.ts";
import type { BoardStore } from "./board.ts";
import type { DraftStorage } from "./drafts.ts";
import { describeError } from "./errors.ts";
import { Observable } from "./observable.ts";
import type { Comment, CommentPage, Person } from "./types.ts";

export interface ThreadState {
  /** The newest comments, oldest first, then the ones the server has not confirmed yet. */
  comments: Comment[];
  /** The number of all comments on the order, including older ones that are not in `comments` and pending ones. */
  total: number;
  /** The text in the composer. */
  draft: string;
  /** True while at least one send is waiting for its answer. */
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
  /** What the server has told us, without the pending comments. */
  #confirmed: CommentPage = { comments: [], total: 0 };
  #pending: Comment[] = [];
  /** The key the current draft was sent with, so that sending it again cannot create a second comment. */
  #draftKey: string | null = null;
  /** Goes up whenever a comment is confirmed or a newer load starts, which makes a running load outdated. */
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
        this.#confirmed = page;
        this.#showComments();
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

  /**
   * Sends the text in the composer. The comment is in the thread right away, as pending; when sending fails, it is
   * taken out again and its text goes back to the composer. A failure is reported in `error`, not thrown.
   */
  async send(): Promise<void> {
    const { draft } = this.getState();
    const body = draft.trim();
    if (body === "") {
      return;
    }
    const clientKey = this.#draftKey ?? this.#newKey();
    this.#draftKey = null;
    this.#pending = [...this.#pending, this.#pendingComment(body, clientKey)];
    this.#showComments();
    this.update({ error: null });
    this.#changeDraft("");
    try {
      const comment = await this.#api.postComment(this.#orderId, { body, clientKey });
      this.#removePending(clientKey);
      this.#addConfirmed(comment);
    } catch (error) {
      this.#removePending(clientKey);
      this.#returnToComposer(draft, clientKey);
      this.update({ error: describeError(error) });
    }
    this.#showComments();
  }

  /** Whether the viewer wrote the comment; the UI aligns those to the right. */
  isOwn(comment: Comment): boolean {
    return comment.author.id === this.#viewer.id;
  }

  #pendingComment(body: string, clientKey: string): Comment {
    return {
      id: clientKey,
      author: this.#viewer,
      body,
      createdAt: this.#now().toISOString(),
      clientKey,
      pending: true,
    };
  }

  #removePending(clientKey: string): void {
    this.#pending = this.#pending.filter((comment) => comment.clientKey !== clientKey);
  }

  #addConfirmed(comment: Comment): void {
    this.#revision++;
    const { comments, total } = this.#confirmed;
    if (!comments.some((known) => known.id === comment.id)) {
      this.#confirmed = { comments: [...comments, comment], total: total + 1 };
    }
  }

  /** Puts the text of a failed send back, after anything typed since; the two together are a new comment. */
  #returnToComposer(text: string, clientKey: string): void {
    const newer = this.getState().draft;
    if (newer.trim() === "") {
      this.#draftKey = clientKey;
      this.#changeDraft(text);
    } else {
      this.setDraft(`${newer}\n\n${text}`);
    }
  }

  /** Shows the confirmed comments, then the pending ones that a refresh has not brought in already. */
  #showComments(): void {
    const { comments, total } = this.#confirmed;
    const confirmedKeys = new Set(comments.map((comment) => comment.clientKey));
    const unconfirmed = this.#pending.filter((comment) => !confirmedKeys.has(comment.clientKey));
    const shownTotal = total + unconfirmed.length;
    this.update({
      comments: [...comments, ...unconfirmed],
      total: shownTotal,
      sending: this.#pending.length > 0,
    });
    this.#board.setCommentCount(this.#orderId, shownTotal);
  }

  #changeDraft(text: string): void {
    this.update({ draft: text });
    this.#drafts.save(this.#orderId, text);
  }
}

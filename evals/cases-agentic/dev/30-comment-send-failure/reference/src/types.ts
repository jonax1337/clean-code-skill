export interface Person {
  id: string;
  name: string;
}

export interface Comment {
  id: string;
  author: Person;
  body: string;
  /** ISO 8601 timestamp in UTC. */
  createdAt: string;
  /** The key the comment was sent with; `null` for comments from the back office. */
  clientKey: string | null;
  /** Set until the server has confirmed the comment. */
  pending?: true;
}

export interface CommentPage {
  /** The newest comments, oldest first. */
  comments: Comment[];
  /** The number of all comments on the order, including those not in `comments`. */
  total: number;
}

export interface NewComment {
  body: string;
  clientKey: string;
}

export type Priority = "urgent" | "normal" | "low";

export interface WorkOrder {
  id: string;
  title: string;
  location: string;
  priority: Priority;
  commentCount: number;
}

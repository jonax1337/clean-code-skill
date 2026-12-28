/** The areas of the crew, in the order they are shown. */
export const AREAS = ["lighting", "sound", "set", "props"] as const;
export type Area = (typeof AREAS)[number];

/** Most urgent first. */
export const PRIORITIES = ["high", "normal", "low"] as const;
export type Priority = (typeof PRIORITIES)[number];

export interface Task {
  id: number;
  title: string;
  area: Area;
  priority: Priority;
  /** `YYYY-MM-DD`, or null when the task has no due date. */
  due: string | null;
  /** The crew member who does it, or null while nobody does. */
  assignee: string | null;
  done: boolean;
}

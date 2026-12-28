export const SEGMENT_KINDS = ["music", "talk", "news", "jingle"] as const;
export type SegmentKind = (typeof SEGMENT_KINDS)[number];

export interface Segment {
  readonly id: number;
  readonly kind: SegmentKind;
  readonly seconds: number;
  readonly title: string;
}

export type SegmentDraft = Omit<Segment, "id">;

export interface AppState {
  readonly segments: readonly Segment[];
  /** The id the next new segment gets. */
  readonly nextId: number;
  /** The id of a segment in `segments`, or null when none is selected. */
  readonly selectedId: number | null;
  /** When playout broadcast a segment, as `HH:MM:SS`, by segment id. */
  readonly airedAt: Readonly<Record<number, string>>;
}

/** The running order and the cursor in it, as they were at some point. */
export type RunningOrder = Pick<AppState, "segments" | "selectedId">;

export type Action =
  | { type: "segment_added"; draft: SegmentDraft; index: number }
  | { type: "segment_removed"; id: number }
  | { type: "segment_moved"; id: number; by: -1 | 1 }
  | { type: "segment_changed"; id: number; changes: Partial<Pick<Segment, "title" | "seconds">> }
  | { type: "segment_selected"; id: number }
  | { type: "segment_aired"; id: number; at: string }
  | { type: "segments_restored"; before: RunningOrder };

export function reduce(state: AppState, action: Action): AppState {
  switch (action.type) {
    case "segment_added": {
      const segment = { id: state.nextId, ...action.draft };
      return {
        ...state,
        segments: state.segments.toSpliced(action.index, 0, segment),
        nextId: state.nextId + 1,
        selectedId: segment.id,
      };
    }
    case "segment_removed":
      return withoutSegment(state, action.id);
    case "segment_moved":
      return withMovedSegment(state, action.id, action.by);
    case "segment_changed":
      return withChangedSegment(state, action.id, action.changes);
    case "segment_selected":
      return state.selectedId === action.id ? state : { ...state, selectedId: action.id };
    case "segment_aired":
      if (state.airedAt[action.id] === action.at) {
        return state;
      }
      return { ...state, airedAt: { ...state.airedAt, [action.id]: action.at } };
    case "segments_restored":
      return withRestoredSegments(state, action.before);
  }
}

/** Brings back an earlier running order. `nextId` stays, so the ids given out since are not used again. */
function withRestoredSegments(state: AppState, { segments, selectedId }: RunningOrder): AppState {
  const cursorIsValid = segments.some((segment) => segment.id === state.selectedId);
  // An undone `add` takes the cursor with it, so the next one goes to the same place.
  return { ...state, segments, selectedId: cursorIsValid ? state.selectedId : selectedId };
}

function withoutSegment(state: AppState, id: number): AppState {
  const index = state.segments.findIndex((segment) => segment.id === id);
  if (index === -1) {
    return state;
  }
  const segments = state.segments.toSpliced(index, 1);
  if (state.selectedId !== id) {
    return { ...state, segments };
  }
  // The cursor stays in place: on the segment that moved up, or on the new last one.
  const neighbour = segments[index] ?? segments.at(-1);
  return { ...state, segments, selectedId: neighbour?.id ?? null };
}

function withMovedSegment(state: AppState, id: number, by: -1 | 1): AppState {
  const from = state.segments.findIndex((segment) => segment.id === id);
  const segment = state.segments[from];
  const to = from + by;
  if (segment === undefined || to < 0 || to >= state.segments.length) {
    return state;
  }
  return { ...state, segments: state.segments.toSpliced(from, 1).toSpliced(to, 0, segment) };
}

function withChangedSegment(
  state: AppState,
  id: number,
  changes: Partial<Pick<Segment, "title" | "seconds">>,
): AppState {
  const index = state.segments.findIndex((segment) => segment.id === id);
  const segment = state.segments[index];
  if (segment === undefined) {
    return state;
  }
  const changed = { ...segment, ...changes };
  if (changed.title === segment.title && changed.seconds === segment.seconds) {
    return state;
  }
  return { ...state, segments: state.segments.with(index, changed) };
}

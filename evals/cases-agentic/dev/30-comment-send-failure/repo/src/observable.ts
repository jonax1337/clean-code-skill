export type Listener<State> = (state: State) => void;

/** Holds an immutable state object and tells subscribers when it is replaced. */
export class Observable<State extends object> {
  #state: State;
  readonly #listeners = new Set<Listener<State>>();

  constructor(initial: State) {
    this.#state = initial;
  }

  getState(): State {
    return this.#state;
  }

  /** Calls the listener after every change, until the returned function is called. */
  subscribe(listener: Listener<State>): () => void {
    this.#listeners.add(listener);
    return () => {
      this.#listeners.delete(listener);
    };
  }

  protected update(changes: Partial<State>): void {
    this.#state = { ...this.#state, ...changes };
    for (const listener of this.#listeners) {
      listener(this.#state);
    }
  }
}

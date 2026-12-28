/** Holds the current state and tells subscribers about every new one. */
export function createStore(initialState) {
  let state = Object.freeze({ ...initialState });
  const listeners = new Set();

  function update(changes) {
    state = Object.freeze({ ...state, ...changes });
    for (const listener of [...listeners]) {
      listener(state);
    }
  }

  function subscribe(listener) {
    listeners.add(listener);
    return () => listeners.delete(listener);
  }

  return { getState: () => state, update, subscribe };
}

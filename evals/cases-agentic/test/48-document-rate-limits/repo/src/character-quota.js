const DAY_MS = 24 * 60 * 60 * 1000;

/** Counts translated characters per API key over a rolling window of 24 hours. */
export class CharacterQuota {
  #usage = new Map();
  #now;

  constructor(now) {
    this.#now = now;
  }

  /** Adds the characters to the usage. Returns false, and adds nothing, when that would exceed the limit. */
  tryUse(id, characters, limit) {
    const total = this.used(id) + characters;
    if (total > limit) {
      return false;
    }
    this.#usage.set(id, { day: this.#today(), characters: total });
    return true;
  }

  used(id) {
    const usage = this.#usage.get(id);
    return usage?.day === this.#today() ? usage.characters : 0;
  }

  #today() {
    return Math.floor(this.#now() / DAY_MS);
  }
}

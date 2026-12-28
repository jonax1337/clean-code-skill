import { formatPrice, formatStock } from "./format.js";

const HIGHLIGHT_MARK = "> ";
const NO_MARK = "  ";

/** The result panel as lines of text, for the counter app to draw. */
export function panelLines(state) {
  return [...state.parts.map((part, index) => partLine(part, index === state.highlighted)), ...statusLines(state)];
}

function partLine(part, highlighted) {
  const mark = highlighted ? HIGHLIGHT_MARK : NO_MARK;
  return `${mark}${part.sku}  ${part.name}  ${formatPrice(part.priceCents)}  ${formatStock(part.stock)}`;
}

function statusLines({ status, parts, query, error }) {
  if (status === "failed") {
    return [error];
  }
  if (status === "loading") {
    return ["Searching..."];
  }
  if (status === "ready" && parts.length === 0) {
    return [`No parts found for "${query.trim()}".`];
  }
  return [];
}

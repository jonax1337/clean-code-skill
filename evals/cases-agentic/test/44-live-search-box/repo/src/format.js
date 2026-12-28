const LOW_STOCK = 3;

export function formatPrice(cents) {
  return `EUR ${(cents / 100).toFixed(2)}`;
}

export function formatStock(stock) {
  if (stock === 0) {
    return "out of stock";
  }
  return stock <= LOW_STOCK ? `only ${stock} left` : "in stock";
}

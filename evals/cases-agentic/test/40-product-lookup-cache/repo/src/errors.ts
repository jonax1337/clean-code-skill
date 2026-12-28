export class ProductNotFoundError extends Error {
  override name = "ProductNotFoundError";

  constructor(code: string) {
    super(`No product with the code ${code}`);
  }
}

export class DuplicateProductError extends Error {
  override name = "DuplicateProductError";

  constructor(code: string) {
    super(`Another product already uses the code ${code}`);
  }
}

export class PriceListError extends Error {
  override name = "PriceListError";

  constructor(lineNumber: number, line: string) {
    super(`Line ${lineNumber} of the price list is not "sku;price": ${JSON.stringify(line)}`);
  }
}

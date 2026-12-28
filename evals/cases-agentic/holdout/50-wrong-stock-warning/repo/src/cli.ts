import { join } from "node:path";
import { packingList } from "./packing.ts";
import { findOrder, loadStockroom } from "./stockroom.ts";
import { formatWarnings, lowStockWarnings } from "./warnings.ts";

const USAGE = "Usage: node src/cli.ts warnings | packing <order id>";
const DATA_DIRECTORY = join(import.meta.dirname, "..", "data");

function main([command, orderId]: string[]): string {
  if (command === "warnings") {
    return formatWarnings(lowStockWarnings(loadStockroom(DATA_DIRECTORY)));
  }
  if (command === "packing" && orderId !== undefined) {
    return packingList(findOrder(loadStockroom(DATA_DIRECTORY), orderId));
  }
  throw new Error(USAGE);
}

try {
  console.log(main(process.argv.slice(2)));
} catch (error) {
  console.error(error instanceof Error ? error.message : error);
  process.exitCode = 1;
}

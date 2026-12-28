import assert from "node:assert/strict";
import { test } from "node:test";
import { ErpError, HttpErpClient } from "../src/erp-client.ts";
import { gloves } from "./fake-erp.ts";

function clientAnswering(respond: () => Response): { client: HttpErpClient; requests: string[] } {
  const requests: string[] = [];
  const client = new HttpErpClient("http://erp.test", async (url, init) => {
    requests.push(`${init?.method} ${url}`);
    return respond();
  });
  return { client, requests };
}

test("looks products up by SKU and by barcode", async () => {
  const { client, requests } = clientAnswering(() => Response.json(gloves()));
  assert.deepEqual(await client.getProductBySku("GL-1040"), gloves());
  assert.deepEqual(await client.getProductByBarcode("4006001010404"), gloves());
  assert.deepEqual(requests, [
    "GET http://erp.test/products/GL-1040",
    "GET http://erp.test/barcodes/4006001010404/product",
  ]);
});

test("a product the ERP does not have is null", async () => {
  const { client } = clientAnswering(() => new Response(null, { status: 404 }));
  assert.equal(await client.getProductBySku("XX-1"), null);
});

test("any other failure is an ErpError", async () => {
  const { client } = clientAnswering(() => new Response(null, { status: 503 }));
  await assert.rejects(client.getProductBySku("GL-1040"), ErpError);
  await assert.rejects(client.deleteProduct("GL-1040"), ErpError);

  const unreachable = clientAnswering(() => {
    throw new TypeError("fetch failed");
  });
  await assert.rejects(unreachable.client.saveProduct(gloves()), ErpError);
});

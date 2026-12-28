import assert from 'node:assert/strict';
import { test } from 'node:test';

import { DepotClient } from '../src/depot-client.js';
import { DepotError } from '../src/errors.js';

const PAGE_SIZE = 50;

function clientFor(fetch) {
  return new DepotClient({ baseUrl: 'https://depot.example', key: 'k-1', fetch });
}

test('reads page after page until a short one', async () => {
  const all = Array.from({ length: PAGE_SIZE + 3 }, (_, index) => ({ number: index + 11, lines: [] }));
  const asked = [];
  const client = clientFor(async (url, { headers }) => {
    const after = Number(url.searchParams.get('after'));
    asked.push(after);
    assert.equal(headers.authorization, 'Bearer k-1');
    return Response.json({ receipts: all.filter(({ number }) => number > after).slice(0, PAGE_SIZE) });
  });

  assert.deepEqual(await Array.fromAsync(client.receiptsAfter(10)), all);
  assert.deepEqual(asked, [10, 60]);
});

test('reports an error answer and a lost connection as DepotError', async () => {
  const refusing = clientFor(async () => new Response(null, { status: 409 }));
  const offline = clientFor(async () => {
    throw new TypeError('fetch failed');
  });

  await assert.rejects(Array.fromAsync(refusing.receiptsAfter(0)), new DepotError('depot answered 409'));
  await assert.rejects(Array.fromAsync(offline.receiptsAfter(0)), new DepotError('depot is unreachable'));
});

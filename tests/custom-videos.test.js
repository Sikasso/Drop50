const test = require('node:test');
const assert = require('node:assert/strict');
const { createStore } = require('../dist/custom-videos');

function fakeIDB() {
  const values = new Map(); let failNext = false;
  const db = { createObjectStore() {}, transaction() {
    const tx = { objectStore() { return {
      get: (key) => request(() => values.get(key)),
      put: (value, key) => request(() => { values.set(key, value); }),
      delete: (key) => request(() => { values.delete(key); }),
    }; } };
    function request(operation) {
      const req = {};
      queueMicrotask(() => {
        if (failNext) { failNext = false; tx.error = Object.assign(new Error('full'), { name: 'QuotaExceededError' }); tx.onabort(); return; }
        req.result = operation(); req.onsuccess(); tx.oncomplete();
      });
      return req;
    }
    return tx;
  } };
  return { fail() { failNext = true; }, open() {
    const req = { result: db };
    queueMicrotask(() => { req.onupgradeneeded(); req.onsuccess(); });
    return req;
  } };
}
test('personal videos persist by exercise and removal leaves other videos intact', async () => {
  const idb = fakeIDB(), first = createStore(idb), second = createStore(idb);
  const curl = new Blob(['curl'], { type: 'video/mp4' }), press = new Blob(['press'], { type: 'video/mp4' });
  await first.put('curl', curl); await first.put('press', press);
  assert.equal(await (await second.get('curl')).text(), 'curl');
  await second.remove('curl');
  assert.equal(await first.get('curl'), undefined);
  assert.equal(await (await first.get('press')).text(), 'press');
});
test('failed transaction does not replace the saved video', async () => {
  const idb = fakeIDB(), store = createStore(idb);
  await store.put('curl', new Blob(['original']));
  idb.fail();
  await assert.rejects(store.put('curl', new Blob(['new'])), { name: 'QuotaExceededError' });
  assert.equal(await (await store.get('curl')).text(), 'original');
});
test('unavailable device storage fails cleanly', async () => {
  await assert.rejects(createStore(null).get('curl'), /unavailable/);
});

/* Personal videos remain on this device, separate from workout backups. */
(function (root) {
  function createStore(idb) {
    let dbPromise;
    function db() {
      if (!dbPromise) dbPromise = new Promise((resolve, reject) => {
        if (!idb) return reject(new Error('Device video storage is unavailable'));
        const request = idb.open('drop50-custom-videos', 1);
        request.onupgradeneeded = () => request.result.createObjectStore('videos');
        request.onsuccess = () => resolve(request.result);
        request.onerror = () => reject(request.error || new Error('Could not open video storage'));
        request.onblocked = () => reject(new Error('Video storage is blocked by another tab'));
      }).catch((error) => { dbPromise = null; throw error; });
      return dbPromise;
    }
    async function run(mode, action) {
      const database = await db();
      return new Promise((resolve, reject) => {
        const tx = database.transaction('videos', mode);
        const request = action(tx.objectStore('videos'));
        let result;
        request.onsuccess = () => { result = request.result; };
        tx.oncomplete = () => resolve(result);
        tx.onerror = tx.onabort = () => reject(tx.error || request.error || new Error('Could not save video'));
      });
    }
    return {
      get: (id) => run('readonly', (store) => store.get(id)),
      put: (id, blob) => run('readwrite', (store) => store.put(blob, id)),
      remove: (id) => run('readwrite', (store) => store.delete(id)),
    };
  }
  if (typeof module !== 'undefined' && module.exports) module.exports = { createStore };
  else root.CustomVideos = createStore(root.indexedDB);
})(typeof window === 'undefined' ? globalThis : window);

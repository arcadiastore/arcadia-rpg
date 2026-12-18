// www/js/assetLoader.js
const loadedAssets = new Map();

export async function loadModel(url, gltfLoader) {
  if (loadedAssets.has(url)) {
    return loadedAssets.get(url);
  }
  const gltf = await gltfLoader.loadAsync(url);
  loadedAssets.set(url, gltf);
  return gltf;
}

export function disposeZoneAssets(activeUrls = []) {
  const keep = new Set(activeUrls);
  for (const [url, gltf] of loadedAssets.entries()) {
    if (keep.has(url)) continue;
    gltf.scene?.traverse((obj) => {
      if (obj.geometry) obj.geometry.dispose();
      if (obj.material) {
        const mats = Array.isArray(obj.material) ? obj.material : [obj.material];
        mats.forEach((m) => m.dispose());
      }
    });
    loadedAssets.delete(url);
  }
}

export function prefetchModels(urls, gltfLoader) {
  const run = () => {
    urls.forEach((u) => {
      if (!loadedAssets.has(u)) {
        loadModel(u, gltfLoader).catch(() => {});
      }
    });
  };
  if ('requestIdleCallback' in window) {
    window.requestIdleCallback(run, { timeout: 3000 });
  } else {
    setTimeout(run, 1500);
  }
}

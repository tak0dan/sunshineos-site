const ASSET_PREFIX = "https://github.com/tak0dan/SunshineOS/releases/download/";

function validateRelease(release) {
  if (!release || typeof release.tag !== "string" || !/^[A-Za-z0-9._-]+$/.test(release.tag)) {
    throw new Error("This release has invalid download metadata.");
  }
  if (!Array.isArray(release.parts) || release.parts.length === 0) {
    throw new Error("This release does not have downloadable parts for the in-page engine.");
  }
  let total = 0;
  const parts = release.parts.map((part, index) => {
    if (!part || !Number.isSafeInteger(part.size) || part.size <= 0 || typeof part.url !== "string") {
      throw new Error(`Part ${index + 1} has invalid download metadata.`);
    }
    let url;
    try { url = new URL(part.url); } catch { throw new Error(`Part ${index + 1} has an invalid URL.`); }
    const prefix = ASSET_PREFIX + encodeURIComponent(release.tag) + "/";
    if (url.protocol !== "https:" || url.origin !== "https://github.com" || !url.href.startsWith(prefix) ||
        !/^SunshineOS_[A-Za-z0-9._-]+\.iso\.part[0-9]+$/.test(decodeURIComponent(url.pathname.split("/").pop()))) {
      throw new Error(`Part ${index + 1} is not a trusted SunshineOS release asset.`);
    }
    total += part.size;
    if (!Number.isSafeInteger(total)) throw new Error("The ISO size is outside the supported range.");
    return { url: url.href, size: part.size };
  });
  return { parts, total };
}

export async function streamIsoParts(release, { fetchImpl = fetch, writer, onProgress = () => {} } = {}) {
  if (!writer || typeof writer.write !== "function" || typeof writer.close !== "function") {
    throw new Error("The browser could not create a writable file.");
  }
  const { parts, total } = validateRelease(release);
  let loaded = 0;
  for (let i = 0; i < parts.length; i++) {
    let response;
    try { response = await fetchImpl(parts[i].url, { cache: "no-store", mode: "cors" }); }
    catch (error) {
      if (error?.name === "AbortError") throw error;
      throw new Error("The browser could not read this GitHub release part (network or cross-origin access was blocked). Use the Linux or Windows download script instead.");
    }
    if (!response.ok || !response.body?.getReader) {
      throw new Error(`Part ${i + 1} request failed (HTTP ${response.status || 0}). Use the Linux or Windows download script if this network blocks GitHub.`);
    }
    const reader = response.body.getReader();
    let partLoaded = 0;
    try {
      for (;;) {
        const { done, value } = await reader.read();
        if (done) break;
        if (!(value instanceof Uint8Array) || value.byteLength === 0) continue;
        partLoaded += value.byteLength;
        if (partLoaded > parts[i].size) throw new Error(`Part ${i + 1} is larger than expected; the partial ISO was discarded.`);
        await writer.write(value);
        loaded += value.byteLength;
        onProgress({ part: i + 1, parts: parts.length, loaded, total });
      }
    } finally { reader.releaseLock?.(); }
    if (partLoaded !== parts[i].size) throw new Error(`Part ${i + 1} has the wrong size; the partial ISO was discarded.`);
  }
  if (loaded !== total) throw new Error("The assembled ISO has the wrong size; the partial ISO was discarded.");
  await writer.close();
  return { loaded, total };
}

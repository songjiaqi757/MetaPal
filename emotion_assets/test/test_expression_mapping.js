export const REQUIRED_STRATEGIES = [
  "Encourage",
  "Correct",
  "Guide",
  "Comfort",
  "Redirect",
  "Refine",
  "Challenge"
];

export const REQUIRED_STATES = [
  "idle",
  "listening",
  "waiting",
  "thinking"
];

function pass(message) {
  return { ok: true, message };
}

function fail(message) {
  return { ok: false, message };
}

function normalizeCandidates(candidates) {
  if (!Array.isArray(candidates)) return [];
  return candidates
    .map((candidate) => {
      if (typeof candidate === "string") return candidate;
      if (candidate && candidate.file) return candidate.file;
      return null;
    })
    .filter(Boolean);
}

async function fileExists(url) {
  try {
    const head = await fetch(url, { method: "HEAD", cache: "no-store" });
    if (head.ok) return true;
  } catch (_) {
    // Some static servers do not support HEAD. Try a tiny GET below.
  }

  const response = await fetch(url, {
    method: "GET",
    headers: { Range: "bytes=0-0" },
    cache: "no-store"
  });
  return response.ok || response.status === 206;
}

export async function loadMapping(mappingUrl) {
  const response = await fetch(mappingUrl, { cache: "no-store" });
  if (!response.ok) {
    throw new Error(`Mapping load failed: ${response.status} ${response.statusText}`);
  }
  const mapping = await response.json();
  return {
    ...mapping,
    mapping_url: new URL(mappingUrl, window.location.href).href
  };
}

export async function runMappingTests(mappingUrl) {
  const results = [];
  const mapping = await loadMapping(mappingUrl);
  const strategyMap = mapping.strategy_map || {};
  const stateMap = mapping.state_map || {};

  for (const strategy of REQUIRED_STRATEGIES) {
    const candidates = normalizeCandidates(strategyMap[strategy]);
    results.push(
      candidates.length > 0
        ? pass(`strategy_map.${strategy} has ${candidates.length} candidate(s)`)
        : fail(`strategy_map.${strategy} is missing or empty`)
    );
  }

  for (const state of REQUIRED_STATES) {
    const candidates = normalizeCandidates(stateMap[state]);
    results.push(
      candidates.length > 0
        ? pass(`state_map.${state} has ${candidates.length} candidate(s)`)
        : fail(`state_map.${state} is missing or empty`)
    );
  }

  const allFiles = new Set();
  for (const candidates of Object.values(strategyMap)) {
    normalizeCandidates(candidates).forEach((file) => allFiles.add(file));
  }
  for (const candidates of Object.values(stateMap)) {
    normalizeCandidates(candidates).forEach((file) => allFiles.add(file));
  }

  const assetBasePath = mapping.asset_base_path || "";
  for (const file of allFiles) {
    const url = new URL(`${assetBasePath}${file}`, mapping.mapping_url).href;
    try {
      const exists = await fileExists(url);
      results.push(exists ? pass(`video exists: ${file}`) : fail(`video missing: ${file}`));
    } catch (error) {
      results.push(fail(`video check failed: ${file} (${error.message})`));
    }
  }

  return { mapping, results };
}

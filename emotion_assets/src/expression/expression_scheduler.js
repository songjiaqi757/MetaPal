const DEFAULT_CLIP_DURATION_SECONDS = 2;

function toCandidate(candidate) {
  if (typeof candidate === "string") {
    return { file: candidate };
  }
  if (candidate && typeof candidate === "object" && candidate.file) {
    return { ...candidate };
  }
  return null;
}

function normalizeCandidates(candidates) {
  if (!Array.isArray(candidates)) return [];
  return candidates.map(toCandidate).filter(Boolean);
}

function positiveNumber(value, fallback) {
  const number = Number(value);
  return Number.isFinite(number) && number > 0 ? number : fallback;
}

export async function loadExpressionMapping(mappingUrl) {
  const response = await fetch(mappingUrl, { cache: "no-store" });
  if (!response.ok) {
    throw new Error(`Failed to load mapping: ${response.status} ${response.statusText}`);
  }
  const mapping = await response.json();
  return {
    ...mapping,
    mapping_url: new URL(mappingUrl, window.location.href).href
  };
}

export class ExpressionScheduler {
  constructor(mapping, options = {}) {
    this.mapping = mapping || {};
    this.options = options;
    this.clipDuration = positiveNumber(
      options.clipDurationSeconds,
      positiveNumber(this.mapping.clip_duration_seconds, DEFAULT_CLIP_DURATION_SECONDS)
    );
    this.selection = options.selection || this.mapping.playback?.selection || "round_robin";
    this.avoidImmediateRepeat =
      options.avoidImmediateRepeat ?? this.mapping.playback?.avoid_immediate_repeat ?? true;
    this.cursors = new Map();
    this.lastFiles = new Map();
  }

  getStrategyCandidates(strategy) {
    const strategyMap = this.mapping.strategy_map || {};
    const fallbackStrategy = this.mapping.playback?.fallback_strategy || "Guide";
    const candidates = normalizeCandidates(strategyMap[strategy]);
    if (candidates.length > 0) return candidates;
    return normalizeCandidates(strategyMap[fallbackStrategy]);
  }

  getStateCandidates(state) {
    const stateMap = this.mapping.state_map || {};
    const fallbackState = this.mapping.playback?.fallback_state || "idle";
    const candidates = normalizeCandidates(stateMap[state]);
    if (candidates.length > 0) return candidates;
    return normalizeCandidates(stateMap[fallbackState]);
  }

  getStateBehavior(state) {
    const behaviorMap = this.mapping.state_behavior || {};
    return behaviorMap[state] || behaviorMap[this.mapping.playback?.fallback_state || "idle"] || {};
  }

  chooseCandidate(groupKey, candidates) {
    if (!candidates.length) {
      throw new Error(`No video candidates configured for ${groupKey}`);
    }

    if (this.selection === "random") {
      return this.chooseRandomCandidate(groupKey, candidates);
    }

    return this.chooseRoundRobinCandidate(groupKey, candidates);
  }

  chooseRoundRobinCandidate(groupKey, candidates) {
    const cursor = this.cursors.get(groupKey) || 0;
    const candidate = candidates[cursor % candidates.length];
    this.cursors.set(groupKey, cursor + 1);
    this.lastFiles.set(groupKey, candidate.file);
    return candidate;
  }

  chooseRandomCandidate(groupKey, candidates) {
    if (candidates.length === 1) {
      this.lastFiles.set(groupKey, candidates[0].file);
      return candidates[0];
    }

    const lastFile = this.lastFiles.get(groupKey);
    let candidate = candidates[Math.floor(Math.random() * candidates.length)];
    if (this.avoidImmediateRepeat && candidate.file === lastFile) {
      const alternatives = candidates.filter((item) => item.file !== lastFile);
      candidate = alternatives[Math.floor(Math.random() * alternatives.length)];
    }
    this.lastFiles.set(groupKey, candidate.file);
    return candidate;
  }

  buildSpeakingPlan({ strategy, audioDuration }) {
    const duration = Math.max(0, Number(audioDuration) || 0);
    const groupKey = `strategy:${strategy || "fallback"}`;
    const candidates = this.getStrategyCandidates(strategy);
    const afterState = this.mapping.playback?.after_speaking_state || "idle";

    if (duration <= 0) {
      const candidate = this.chooseCandidate(groupKey, candidates);
      return {
        type: "speaking",
        strategy,
        audioDuration: duration,
        segments: [{ ...candidate, duration: this.clipDuration }],
        afterState
      };
    }

    const segments = [];
    let remaining = duration;
    while (remaining > 0) {
      const candidate = this.chooseCandidate(groupKey, candidates);
      const segmentDuration = Math.min(this.clipDuration, remaining);
      segments.push({
        ...candidate,
        duration: Number(segmentDuration.toFixed(3))
      });
      remaining = Number((remaining - segmentDuration).toFixed(3));
    }

    return {
      type: "speaking",
      strategy,
      audioDuration: duration,
      segments,
      afterState
    };
  }

  buildStatePlan(state) {
    const resolvedState = state || this.mapping.playback?.fallback_state || "idle";
    const groupKey = `state:${resolvedState}`;
    const candidates = this.getStateCandidates(resolvedState);
    const candidate = this.chooseCandidate(groupKey, candidates);
    const behavior = this.getStateBehavior(resolvedState);

    return {
      type: "state",
      state: resolvedState,
      segments: [{ ...candidate, duration: this.clipDuration }],
      loop: Boolean(behavior.loop),
      nextState: behavior.next_state || null
    };
  }
}

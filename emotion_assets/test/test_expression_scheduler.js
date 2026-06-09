import { ExpressionScheduler } from "../src/expression/expression_scheduler.js";
import { loadMapping, REQUIRED_STRATEGIES, REQUIRED_STATES } from "./test_expression_mapping.js";

function pass(message) {
  return { ok: true, message };
}

function fail(message) {
  return { ok: false, message };
}

function sumDurations(segments) {
  return Number(segments.reduce((sum, segment) => sum + Number(segment.duration || 0), 0).toFixed(3));
}

export async function runSchedulerTests(mappingUrl) {
  const results = [];
  const mapping = await loadMapping(mappingUrl);
  const scheduler = new ExpressionScheduler(mapping, { selection: "round_robin" });

  for (const strategy of REQUIRED_STRATEGIES) {
    try {
      const plan = scheduler.buildSpeakingPlan({ strategy, audioDuration: 2 });
      results.push(
        plan.segments.length === 1 && plan.segments[0].file
          ? pass(`speaking plan for ${strategy}`)
          : fail(`invalid speaking plan for ${strategy}`)
      );
    } catch (error) {
      results.push(fail(`speaking plan failed for ${strategy}: ${error.message}`));
    }
  }

  for (const state of REQUIRED_STATES) {
    try {
      const plan = scheduler.buildStatePlan(state);
      results.push(
        plan.segments.length === 1 && plan.segments[0].file
          ? pass(`state plan for ${state}`)
          : fail(`invalid state plan for ${state}`)
      );
    } catch (error) {
      results.push(fail(`state plan failed for ${state}: ${error.message}`));
    }
  }

  const durationPlan = scheduler.buildSpeakingPlan({
    strategy: "Guide",
    audioDuration: 5.3
  });
  const durations = durationPlan.segments.map((segment) => segment.duration);
  const durationSum = sumDurations(durationPlan.segments);
  results.push(
    durationPlan.segments.length === 3
      ? pass("5.3s audio creates 3 speaking segments")
      : fail(`5.3s audio created ${durationPlan.segments.length} segment(s)`)
  );
  results.push(
    durations[0] === 2 && durations[1] === 2 && durations[2] === 1.3
      ? pass("last segment is truncated to 1.3s")
      : fail(`unexpected segment durations: ${durations.join(", ")}`)
  );
  results.push(
    durationSum === 5.3
      ? pass("segment durations match audio_duration")
      : fail(`duration sum ${durationSum} does not match 5.3`)
  );
  results.push(
    durationPlan.afterState === "idle"
      ? pass("speaking plan falls back to idle")
      : fail(`speaking plan falls back to ${durationPlan.afterState}`)
  );

  const fallbackPlan = scheduler.buildSpeakingPlan({
    strategy: "UnknownStrategy",
    audioDuration: 2
  });
  results.push(
    fallbackPlan.segments[0]?.file
      ? pass("unknown strategy falls back to configured strategy")
      : fail("unknown strategy fallback failed")
  );

  const fallbackStatePlan = scheduler.buildStatePlan("unknown_state");
  results.push(
    fallbackStatePlan.state === "unknown_state" && fallbackStatePlan.segments[0]?.file
      ? pass("unknown state falls back to idle candidates")
      : fail("unknown state fallback failed")
  );

  return { mapping, results };
}

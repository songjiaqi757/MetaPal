import { EmotionAvatarController } from "../src/expression/emotion_avatar_controller.js";

function pass(message) {
  return { ok: true, message };
}

function fail(message) {
  return { ok: false, message };
}

class FakeScheduler {
  constructor() {
    this.mapping = {
      playback: {
        after_speaking_state: "idle",
        fallback_state: "idle"
      },
      state_behavior: {
        listening: {
          next_state: "idle"
        }
      }
    };
  }

  getStateBehavior(state) {
    return this.mapping.state_behavior[state] || {};
  }

  buildSpeakingPlan(input) {
    return {
      type: "speaking",
      strategy: input.strategy,
      audioDuration: input.audioDuration,
      segments: [{ file: "mock.mp4", duration: input.audioDuration || 2 }]
    };
  }

  buildStatePlan(state) {
    return {
      type: "state",
      state,
      segments: [{ file: "mock.mp4", duration: 2 }]
    };
  }
}

class FakePlayer {
  constructor() {
    this.scheduler = new FakeScheduler();
    this.mapping = this.scheduler.mapping;
    this.calls = [];
  }

  async playState(state) {
    this.calls.push({ type: "state", state });
  }

  async playSpeaking(input) {
    this.calls.push({
      type: "speaking",
      strategy: input.strategy,
      audioDuration: input.audioDuration
    });
  }

  async preloadPlan(plan) {
    this.calls.push({ type: "preload", planType: plan.type });
  }

  stop() {
    this.calls.push({ type: "stop" });
  }
}

export async function runControllerTests() {
  const results = [];
  const player = new FakePlayer();
  const controller = new EmotionAvatarController({
    player,
    autoStart: false
  });

  await controller.setState("waiting");
  await controller.setState("waiting");
  const waitingCalls = player.calls.filter((call) => call.type === "state" && call.state === "waiting");
  results.push(
    waitingCalls.length === 1
      ? pass("duplicate state request is ignored")
      : fail(`waiting state played ${waitingCalls.length} time(s)`)
  );

  await controller.speak({ strategy: "Encourage", audioDuration: "5.3" });
  const speakingCall = player.calls.find((call) => call.type === "speaking");
  results.push(
    speakingCall?.strategy === "Encourage" && speakingCall.audioDuration === 5.3
      ? pass("speak accepts strategy and audio_duration")
      : fail("speak did not pass strategy/audio_duration")
  );

  const afterSpeak = controller.snapshot();
  results.push(
    afterSpeak.mode === "state" && afterSpeak.state === "idle" && !afterSpeak.isSpeaking
      ? pass("controller returns to idle after speaking")
      : fail(`unexpected snapshot after speaking: ${JSON.stringify(afterSpeak)}`)
  );

  await controller.update({ speech_state: "listening" });
  const afterListening = controller.snapshot();
  results.push(
    afterListening.state === "idle"
      ? pass("speech_state can drive non-speaking state")
      : fail(`listening did not resolve to idle: ${JSON.stringify(afterListening)}`)
  );

  await controller.update({ strategy: "Correct", audio_duration: "2.4" });
  const latestSpeaking = player.calls.filter((call) => call.type === "speaking").at(-1);
  results.push(
    latestSpeaking?.strategy === "Correct" && latestSpeaking.audioDuration === 2.4
      ? pass("update routes strategy to speaking playback")
      : fail("update did not route strategy to speaking playback")
  );

  await controller.preload({ strategy: "Guide", audioDuration: 1.2 });
  results.push(
    player.calls.at(-1)?.type === "preload"
      ? pass("controller can preload upcoming plan")
      : fail("controller preload did not call player preload")
  );

  controller.stop();
  results.push(
    player.calls.at(-1)?.type === "stop" && controller.snapshot().mode === "stopped"
      ? pass("controller stop releases current playback")
      : fail("controller stop failed")
  );

  return { results };
}

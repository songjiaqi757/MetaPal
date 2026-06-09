import { ExpressionPlayer } from "./expression_player.js";

const DEFAULT_STATE = "idle";
const DEFAULT_STRATEGY = "Guide";

function nonEmptyString(value, fallback) {
  return typeof value === "string" && value.trim() ? value.trim() : fallback;
}

function nonNegativeNumber(value, fallback = 0) {
  const number = Number(value);
  return Number.isFinite(number) && number >= 0 ? number : fallback;
}

function pickAudioDuration(input) {
  return nonNegativeNumber(input.audioDuration ?? input.audio_duration, 0);
}

function pickSpeechState(input) {
  return input.speechState ?? input.speech_state ?? input.state;
}

export class EmotionAvatarController {
  constructor(options = {}) {
    const {
      player,
      videoElement,
      bufferVideoElement,
      mappingUrl,
      assetBaseUrl,
      logger,
      defaultState = DEFAULT_STATE,
      defaultStrategy = DEFAULT_STRATEGY,
      initialState,
      autoStart = true,
      schedulerOptions,
      ...playerOptions
    } = options;

    this.player = player || null;
    this.videoElement = videoElement;
    this.bufferVideoElement = bufferVideoElement;
    this.mappingUrl = mappingUrl;
    this.assetBaseUrl = assetBaseUrl;
    this.logger = typeof logger === "function" ? logger : () => {};
    this.defaultState = nonEmptyString(defaultState, DEFAULT_STATE);
    this.defaultStrategy = nonEmptyString(defaultStrategy, DEFAULT_STRATEGY);
    this.initialState = nonEmptyString(initialState, this.defaultState);
    this.autoStart = autoStart !== false;
    this.schedulerOptions = schedulerOptions;
    this.playerOptions = playerOptions;

    this.readyPromise = this.player ? Promise.resolve(this.player) : null;
    this.operationToken = 0;
    this.currentMode = "stopped";
    this.currentState = null;
    this.currentStrategy = null;
    this.isSpeaking = false;
  }

  static async create(options = {}) {
    const controller = new EmotionAvatarController(options);
    await controller.init();
    return controller;
  }

  async init() {
    await this.ensurePlayer();
    if (this.autoStart && !this.currentState && !this.isSpeaking) {
      await this.setState(this.initialState, { force: true, reason: "init" });
    }
    return this;
  }

  async ensurePlayer() {
    if (this.player) return this.player;
    if (!this.mappingUrl) {
      throw new Error("EmotionAvatarController requires mappingUrl when player is not provided");
    }

    if (!this.readyPromise) {
      this.readyPromise = ExpressionPlayer.create({
        videoElement: this.videoElement,
        bufferVideoElement: this.bufferVideoElement,
        mappingUrl: this.mappingUrl,
        assetBaseUrl: this.assetBaseUrl,
        schedulerOptions: this.schedulerOptions,
        logger: (name, detail) => this.emit(name, detail),
        ...this.playerOptions
      }).catch((error) => {
        this.readyPromise = null;
        throw error;
      });
    }

    this.player = await this.readyPromise;
    return this.player;
  }

  async setState(state = this.defaultState, options = {}) {
    const resolvedState = nonEmptyString(state, this.defaultState);
    const force = Boolean(options.force);

    if (
      !force &&
      !this.isSpeaking &&
      this.currentMode === "state" &&
      this.currentState === resolvedState
    ) {
      return this.snapshot();
    }

    const token = ++this.operationToken;
    this.currentMode = "state";
    this.currentState = resolvedState;
    this.currentStrategy = null;
    this.isSpeaking = false;
    this.emit("controller:state", {
      state: resolvedState,
      reason: options.reason || "manual"
    });

    const player = await this.ensurePlayer();
    if (token !== this.operationToken) return this.snapshot();

    await player.playState(resolvedState);
    if (token !== this.operationToken) return this.snapshot();

    this.currentState = this.resolveStateAfterPlayback(player, resolvedState);
    return this.snapshot();
  }

  async speak(input = {}) {
    const strategy = nonEmptyString(input.strategy, this.defaultStrategy);
    const audioDuration = pickAudioDuration(input);
    const token = ++this.operationToken;

    this.currentMode = "speaking";
    this.currentState = null;
    this.currentStrategy = strategy;
    this.isSpeaking = true;
    this.emit("controller:speak", { strategy, audioDuration });

    const player = await this.ensurePlayer();
    if (token !== this.operationToken) return this.snapshot();

    try {
      await player.playSpeaking({ strategy, audioDuration });
    } catch (error) {
      this.emit("controller:error", { error, strategy, audioDuration });
      if (token === this.operationToken) {
        await this.setState(this.defaultState, { force: true, reason: "speak_error" });
      }
      throw error;
    }

    if (token !== this.operationToken) return this.snapshot();

    const afterState = this.resolveAfterSpeakingState(player);
    this.currentMode = "state";
    this.currentState = afterState;
    this.currentStrategy = null;
    this.isSpeaking = false;
    this.emit("controller:state", {
      state: afterState,
      reason: "after_speaking"
    });

    return this.snapshot();
  }

  async update(input = {}) {
    if (input.strategy) {
      return this.speak(input);
    }

    const state = pickSpeechState(input);
    return this.setState(state || this.defaultState, { reason: "speech_state" });
  }

  async preload(input = {}) {
    const player = await this.ensurePlayer();
    const plan = input.strategy
      ? player.scheduler.buildSpeakingPlan({
          strategy: nonEmptyString(input.strategy, this.defaultStrategy),
          audioDuration: pickAudioDuration(input)
        })
      : player.scheduler.buildStatePlan(nonEmptyString(pickSpeechState(input), this.defaultState));

    await player.preloadPlan(plan);
    this.emit("controller:preloaded", { plan });
    return plan;
  }

  stop() {
    this.operationToken += 1;
    this.currentMode = "stopped";
    this.currentState = null;
    this.currentStrategy = null;
    this.isSpeaking = false;
    this.player?.stop();
    this.emit("controller:stopped", {});
    return this.snapshot();
  }

  snapshot() {
    return {
      mode: this.currentMode,
      state: this.currentState,
      strategy: this.currentStrategy,
      isSpeaking: this.isSpeaking
    };
  }

  resolveAfterSpeakingState(player) {
    return (
      player?.mapping?.playback?.after_speaking_state ||
      player?.scheduler?.mapping?.playback?.after_speaking_state ||
      this.defaultState
    );
  }

  resolveStateAfterPlayback(player, state) {
    const behavior = player?.scheduler?.getStateBehavior?.(state) || {};
    return behavior.next_state || state;
  }

  emit(name, detail) {
    this.logger(name, detail);
  }
}

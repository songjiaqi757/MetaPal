import { ExpressionScheduler, loadExpressionMapping } from "./expression_scheduler.js";

function sleep(ms) {
  return new Promise((resolve) => setTimeout(resolve, ms));
}

function numberOr(value, fallback) {
  const number = Number(value);
  return Number.isFinite(number) ? number : fallback;
}

function setupVideoElement(video) {
  video.muted = true;
  video.playsInline = true;
  video.preload = "auto";
  video.controls = false;
  video.removeAttribute("controls");
  video.removeAttribute("controlsList");
  video.removeAttribute("disablepictureinpicture");
  video.setAttribute("playsinline", "");
  video.setAttribute("webkit-playsinline", "");
}

export class ExpressionPlayer {
  constructor({
    videoElement,
    bufferVideoElement,
    scheduler,
    mapping,
    assetBaseUrl,
    logger,
    crossfadeMs,
    preloadTimeoutMs,
    transitionLeadMs,
    firstFrameSeekSeconds,
    framePresentTimeoutMs,
    canvasFallbackEnabled
  } = {}) {
    if (!videoElement) {
      throw new Error("ExpressionPlayer requires a videoElement");
    }
    if (!scheduler) {
      throw new Error("ExpressionPlayer requires a scheduler");
    }

    this.scheduler = scheduler;
    this.mapping = mapping || scheduler.mapping || {};
    this.assetBaseUrl = assetBaseUrl || this.mapping.asset_base_path || "";
    this.logger = logger || (() => {});
    this.crossfadeMs = Number(crossfadeMs ?? this.mapping.playback?.crossfade_ms ?? 160);
    this.preloadTimeoutMs = Number(
      preloadTimeoutMs ?? this.mapping.playback?.preload_timeout_ms ?? 3000
    );
    this.transitionLeadMs = Math.max(
      0,
      numberOr(transitionLeadMs ?? this.mapping.playback?.transition_lead_ms, this.crossfadeMs + 80)
    );
    this.firstFrameSeekSeconds = Math.max(
      0,
      numberOr(firstFrameSeekSeconds ?? this.mapping.playback?.first_frame_seek_seconds, 0.03)
    );
    this.framePresentTimeoutMs = Math.max(
      50,
      numberOr(framePresentTimeoutMs ?? this.mapping.playback?.frame_present_timeout_ms, 260)
    );
    this.canvasFallbackEnabled =
      canvasFallbackEnabled ?? this.mapping.playback?.canvas_fallback_enabled ?? true;
    this.canvasChromaKeyEnabled =
      this.mapping.playback?.canvas_chroma_key_enabled ?? true;
    this.canvasChromaKeyThreshold = Math.max(
      0,
      numberOr(this.mapping.playback?.canvas_chroma_key_threshold, 24)
    );
    this.canvasChromaKeyFeather = Math.max(
      1,
      numberOr(this.mapping.playback?.canvas_chroma_key_feather, 24)
    );
    this.canvasRenderFrame = null;
    this.canvasRenderVideo = null;
    this.playToken = 0;
    this.currentPlan = null;
    this.dispatchTarget = videoElement;
    this.preloadCache = new Map();

    this.videos = [
      videoElement,
      bufferVideoElement || this.createBufferVideo(videoElement)
    ];
    this.fallbackCanvas = this.canvasFallbackEnabled
      ? this.createFallbackCanvas(videoElement)
      : null;
    this.activeIndex = 0;
    this.setupLayers();
  }

  static async create({
    videoElement,
    bufferVideoElement,
    mappingUrl,
    assetBaseUrl,
    logger,
    schedulerOptions,
    crossfadeMs,
    preloadTimeoutMs,
    transitionLeadMs,
    firstFrameSeekSeconds,
    framePresentTimeoutMs,
    canvasFallbackEnabled
  } = {}) {
    const mapping = await loadExpressionMapping(mappingUrl);
    const scheduler = new ExpressionScheduler(mapping, schedulerOptions);
    return new ExpressionPlayer({
      videoElement,
      bufferVideoElement,
      scheduler,
      mapping,
      assetBaseUrl,
      logger,
      crossfadeMs,
      preloadTimeoutMs,
      transitionLeadMs,
      firstFrameSeekSeconds,
      framePresentTimeoutMs,
      canvasFallbackEnabled
    });
  }

  createBufferVideo(videoElement) {
    const buffer = document.createElement("video");
    buffer.className = videoElement.className;
    buffer.setAttribute("aria-hidden", "true");
    videoElement.insertAdjacentElement("afterend", buffer);
    return buffer;
  }

  createFallbackCanvas(videoElement) {
    const canvas = document.createElement("canvas");
    canvas.setAttribute("aria-hidden", "true");
    videoElement.parentElement?.insertBefore(canvas, videoElement);
    return canvas;
  }

  setupLayers() {
    const parent = this.videos[0].parentElement;
    if (parent) {
      const position = window.getComputedStyle(parent).position;
      if (position === "static") {
        parent.style.position = "relative";
      }
      parent.style.overflow = parent.style.overflow || "hidden";
    }

    if (this.fallbackCanvas) {
      this.fallbackCanvas.style.position = "absolute";
      this.fallbackCanvas.style.inset = "0";
      this.fallbackCanvas.style.width = "100%";
      this.fallbackCanvas.style.height = "100%";
      this.fallbackCanvas.style.opacity = "0";
      this.fallbackCanvas.style.transition = "opacity 80ms ease";
      this.fallbackCanvas.style.pointerEvents = "none";
      this.fallbackCanvas.style.zIndex = "2";
    }

    this.videos.forEach((video, index) => {
      setupVideoElement(video);
      video.style.position = "absolute";
      video.style.inset = "0";
      video.style.width = "100%";
      video.style.height = "100%";
      video.style.objectFit = "contain";
      video.style.opacity = this.canvasChromaKeyEnabled
        ? "0"
        : index === this.activeIndex
          ? "1"
          : "0";
      video.style.transition = `opacity ${this.crossfadeMs}ms ease`;
      video.style.pointerEvents = "none";
      video.style.background = "transparent";
      video.style.zIndex = "1";
    });
  }

  resolveVideoUrl(file) {
    const mappingUrl = this.mapping.mapping_url || window.location.href;
    return new URL(`${this.assetBaseUrl}${file}`, mappingUrl).href;
  }

  emit(name, detail) {
    this.logger(name, detail);
    this.dispatchTarget.dispatchEvent(new CustomEvent(`expression:${name}`, { detail }));
  }

  stop() {
    this.playToken += 1;
    this.stopCanvasRender();
    for (const video of this.videos) {
      video.pause();
      video.loop = false;
    }
    this.hideFallbackCanvas(0);
  }

  async playState(state) {
    const plan = this.scheduler.buildStatePlan(state);
    this.currentPlan = plan;
    const token = ++this.playToken;

    try {
      await this.preloadPlan(plan);
      await this.playStatePlan(plan, token);
    } catch (error) {
      this.emit("error", { error, plan });
      if (state !== "idle") {
        await this.playState("idle");
      }
    }
  }

  async playSpeaking({ strategy, audioDuration }) {
    const plan = this.scheduler.buildSpeakingPlan({ strategy, audioDuration });
    this.currentPlan = plan;
    const token = ++this.playToken;

    try {
      this.emit("plan", plan);
      await this.preloadPlan(plan);
      await this.playSpeakingPlan(plan, token);

      if (token !== this.playToken) return;
      this.emit("completed", plan);
      if (plan.afterState) {
        await this.playState(plan.afterState);
      }
    } catch (error) {
      this.emit("error", { error, plan });
      await this.playState("idle");
    }
  }

  async preloadPlan(plan) {
    const files = new Set((plan.segments || []).map((segment) => segment.file));
    await Promise.all([...files].map((file) => this.preloadFile(file)));
  }

  preloadFile(file) {
    if (this.preloadCache.has(file)) {
      return this.preloadCache.get(file);
    }

    const promise = new Promise((resolve) => {
      const video = document.createElement("video");
      setupVideoElement(video);
      video.src = this.resolveVideoUrl(file);

      const done = () => {
        cleanup();
        resolve({ file, ok: true });
      };
      const failSoft = () => {
        cleanup();
        resolve({ file, ok: false });
      };
      const cleanup = () => {
        clearTimeout(timer);
        video.removeEventListener("canplay", done);
        video.removeEventListener("canplaythrough", done);
        video.removeEventListener("error", failSoft);
      };
      const timer = setTimeout(failSoft, this.preloadTimeoutMs);

      video.addEventListener("canplay", done, { once: true });
      video.addEventListener("canplaythrough", done, { once: true });
      video.addEventListener("error", failSoft, { once: true });
      video.load();
    });

    this.preloadCache.set(file, promise);
    return promise;
  }

  async playStatePlan(plan, token) {
    this.emit("plan", plan);
    const segment = plan.segments[0];

    if (plan.loop) {
      await this.startLoopingStatePlan(plan, token);
      return;
    }

    await this.showSegment(segment, token, {
      loop: false,
      plan
    });

    if (token !== this.playToken) return;

    await sleep(this.getSwitchDelayMs(segment.duration, Boolean(plan.nextState)));
    if (token !== this.playToken) return;
    this.emit("completed", plan);

    if (plan.nextState) {
      await this.playState(plan.nextState);
    }
  }

  async playSpeakingPlan(plan, token) {
    const segments = plan.segments || [];
    if (!segments.length) return;

    await this.showSegment(segments[0], token, { loop: false, plan });

    for (let index = 0; index < segments.length; index += 1) {
      if (token !== this.playToken) return;

      const currentSegment = segments[index];
      const nextSegment = segments[index + 1];
      if (nextSegment) {
        this.prepareUpcomingSegment(nextSegment, token, { loop: false });
      }

      await sleep(this.getSwitchDelayMs(currentSegment.duration, Boolean(nextSegment || plan.afterState)));
      if (token !== this.playToken) return;

      if (nextSegment) {
        await this.showSegment(nextSegment, token, { loop: false, plan });
      }
    }
  }

  async startLoopingStatePlan(plan, token) {
    const segment = plan.segments[0];
    await this.showSegment(segment, token, { loop: false, plan });
    if (token !== this.playToken) return;

    this.runLoopingStatePlan(plan, token).catch((error) => {
      if (token === this.playToken) {
        this.emit("error", { error, plan });
      }
    });
  }

  async runLoopingStatePlan(plan, token) {
    const segment = plan.segments[0];
    while (token === this.playToken) {
      this.prepareUpcomingSegment(segment, token, { loop: false });
      await sleep(this.getSwitchDelayMs(segment.duration, true));
      if (token !== this.playToken) return;
      await this.showSegment(segment, token, { loop: false, plan });
    }
  }

  getSwitchDelayMs(duration, hasNextVisual) {
    const durationMs = Math.max(0, numberOr(duration, 0) * 1000);
    if (!hasNextVisual || durationMs <= 0) return durationMs;

    const maxLeadMs = durationMs * 0.35;
    const leadMs = Math.min(this.transitionLeadMs, maxLeadMs);
    return Math.max(0, durationMs - leadMs);
  }

  prepareUpcomingSegment(segment, token, { loop }) {
    setTimeout(() => {
      if (token !== this.playToken) return;

      const nextIndex = this.activeIndex === 0 ? 1 : 0;
      const video = this.videos[nextIndex];
      if (this.videos[this.activeIndex] === video) return;

      video.pause();
      video.style.opacity = "0";

      const url = this.resolveVideoUrl(segment.file);
      this.prepareVideo(video, url, loop, token).catch((error) => {
        if (token === this.playToken) {
          this.emit("preload-error", { error, segment });
        }
      });
    }, this.crossfadeMs);
  }

  async showSegment(segment, token, { loop, plan }) {
    const nextIndex = this.activeIndex === 0 ? 1 : 0;
    const previousIndex = this.activeIndex;
    const nextVideo = this.videos[nextIndex];
    const previousVideo = this.videos[previousIndex];
    const url = this.resolveVideoUrl(segment.file);

    await this.prepareVideo(nextVideo, url, loop, token);
    if (token !== this.playToken) return nextVideo;

    this.emit("started", {
      file: segment.file,
      url,
      duration: segment.duration,
      plan
    });

    this.captureFallbackFrame(previousVideo);
    await nextVideo.play();
    this.startCanvasRender(nextVideo);
    await this.waitForPresentedFrame(nextVideo, token);
    if (token !== this.playToken) return nextVideo;

    nextVideo.style.opacity = this.canvasChromaKeyEnabled ? "0" : "1";
    previousVideo.style.opacity = "0";
    this.activeIndex = nextIndex;

    this.releasePreviousVideo(previousVideo, token);
    return nextVideo;
  }

  releasePreviousVideo(video, token) {
    setTimeout(() => {
      if (token !== this.playToken) return;
      if (this.videos[this.activeIndex] === video) return;
      video.pause();
      video.loop = false;
      if (!this.canvasChromaKeyEnabled) {
        this.hideFallbackCanvas();
      }
    }, this.crossfadeMs);
  }

  captureFallbackFrame(video) {
    if (!this.fallbackCanvas || video.readyState < HTMLMediaElement.HAVE_CURRENT_DATA) return false;
    if (!video.videoWidth || !video.videoHeight) return false;

    const parent = this.fallbackCanvas.parentElement;
    const rect = parent?.getBoundingClientRect();
    const pixelRatio = window.devicePixelRatio || 1;
    const width = Math.max(1, Math.round((rect?.width || video.clientWidth || video.videoWidth) * pixelRatio));
    const height = Math.max(1, Math.round((rect?.height || video.clientHeight || video.videoHeight) * pixelRatio));

    if (this.fallbackCanvas.width !== width) this.fallbackCanvas.width = width;
    if (this.fallbackCanvas.height !== height) this.fallbackCanvas.height = height;

    const context = this.fallbackCanvas.getContext("2d");
    if (!context) return false;

    const videoAspect = video.videoWidth / video.videoHeight;
    const canvasAspect = width / height;
    let drawWidth = width;
    let drawHeight = height;
    let drawX = 0;
    let drawY = 0;

    if (videoAspect > canvasAspect) {
      drawHeight = width / videoAspect;
      drawY = (height - drawHeight) / 2;
    } else {
      drawWidth = height * videoAspect;
      drawX = (width - drawWidth) / 2;
    }

    try {
      context.clearRect(0, 0, width, height);
      context.drawImage(video, drawX, drawY, drawWidth, drawHeight);
      this.fallbackCanvas.style.opacity = "1";
      return true;
    } catch (_) {
      return false;
    }
  }

  hideFallbackCanvas(delay = 80) {
    if (!this.fallbackCanvas) return;
    setTimeout(() => {
      if (this.fallbackCanvas) {
        this.fallbackCanvas.style.opacity = "0";
      }
    }, delay);
  }

  startCanvasRender(video) {
    if (!this.fallbackCanvas || !this.canvasChromaKeyEnabled) return;
    this.stopCanvasRender();
    this.canvasRenderVideo = video;
    this.fallbackCanvas.style.opacity = "1";

    const render = () => {
      if (this.canvasRenderVideo !== video || video.paused || video.ended) {
        this.canvasRenderFrame = null;
        return;
      }
      this.renderVideoFrame(video);
      this.canvasRenderFrame = requestAnimationFrame(render);
    };
    render();
  }

  stopCanvasRender() {
    if (this.canvasRenderFrame !== null) {
      cancelAnimationFrame(this.canvasRenderFrame);
      this.canvasRenderFrame = null;
    }
    this.canvasRenderVideo = null;
  }

  renderVideoFrame(video) {
    const canvas = this.fallbackCanvas;
    if (!canvas || video.readyState < HTMLMediaElement.HAVE_CURRENT_DATA) return;

    const parent = canvas.parentElement;
    const rect = parent?.getBoundingClientRect();
    const pixelRatio = Math.min(window.devicePixelRatio || 1, 2);
    const width = Math.max(1, Math.round((rect?.width || video.clientWidth || video.videoWidth) * pixelRatio));
    const height = Math.max(1, Math.round((rect?.height || video.clientHeight || video.videoHeight) * pixelRatio));
    if (canvas.width !== width) canvas.width = width;
    if (canvas.height !== height) canvas.height = height;

    const context = canvas.getContext("2d", { willReadFrequently: true });
    if (!context || !video.videoWidth || !video.videoHeight) return;

    const videoAspect = video.videoWidth / video.videoHeight;
    const canvasAspect = width / height;
    let drawWidth = width;
    let drawHeight = height;
    let drawX = 0;
    let drawY = 0;
    if (videoAspect > canvasAspect) {
      drawHeight = width / videoAspect;
      drawY = (height - drawHeight) / 2;
    } else {
      drawWidth = height * videoAspect;
      drawX = (width - drawWidth) / 2;
    }

    context.clearRect(0, 0, width, height);
    context.drawImage(video, drawX, drawY, drawWidth, drawHeight);
    const image = context.getImageData(0, 0, width, height);
    const pixels = image.data;
    const threshold = this.canvasChromaKeyThreshold;
    const feather = this.canvasChromaKeyFeather;
    for (let index = 0; index < pixels.length; index += 4) {
      const brightness = Math.max(pixels[index], pixels[index + 1], pixels[index + 2]);
      if (brightness <= threshold) {
        pixels[index + 3] = 0;
      } else if (brightness < threshold + feather) {
        pixels[index + 3] = Math.round(((brightness - threshold) / feather) * 255);
      }
    }
    context.putImageData(image, 0, 0);
  }

  async prepareVideo(video, url, loop, token) {
    video.loop = Boolean(loop);

    if (video.src !== url) {
      video.src = url;
      video.load();
    }

    try {
      video.currentTime = 0;
    } catch (_) {
      // Some browsers disallow seeking until metadata is ready.
    }

    if (video.readyState >= HTMLMediaElement.HAVE_FUTURE_DATA) {
      await this.primeFirstFrame(video, token);
      return;
    }

    await this.waitForCanPlay(video, token);
    await this.primeFirstFrame(video, token);
  }

  async primeFirstFrame(video, token) {
    if (token !== this.playToken || this.firstFrameSeekSeconds <= 0) return;

    const targetTime = this.getFirstFrameTime(video);
    if (targetTime <= 0) return;
    if (Math.abs(video.currentTime - targetTime) < 0.015 && video.readyState >= HTMLMediaElement.HAVE_CURRENT_DATA) {
      return;
    }

    try {
      video.currentTime = targetTime;
    } catch (_) {
      return;
    }

    await this.waitForSeeked(video, token);
  }

  getFirstFrameTime(video) {
    const targetTime = this.firstFrameSeekSeconds;
    if (!Number.isFinite(video.duration)) return targetTime;
    if (video.duration <= targetTime + 0.02) return 0;
    return targetTime;
  }

  waitForCanPlay(video, token) {
    return new Promise((resolve, reject) => {
      const done = () => {
        cleanup();
        resolve();
      };
      const fail = () => {
        cleanup();
        reject(new Error(`Video failed to load: ${video.currentSrc || video.src}`));
      };
      const timeout = () => {
        cleanup();
        resolve();
      };
      const cleanup = () => {
        clearTimeout(timer);
        video.removeEventListener("canplay", done);
        video.removeEventListener("canplaythrough", done);
        video.removeEventListener("error", fail);
      };
      const timer = setTimeout(timeout, this.preloadTimeoutMs);

      if (token !== this.playToken) {
        cleanup();
        resolve();
        return;
      }

      video.addEventListener("canplay", done, { once: true });
      video.addEventListener("canplaythrough", done, { once: true });
      video.addEventListener("error", fail, { once: true });
    });
  }

  waitForSeeked(video, token) {
    return new Promise((resolve) => {
      const done = () => {
        cleanup();
        resolve();
      };
      const cleanup = () => {
        clearTimeout(timer);
        video.removeEventListener("seeked", done);
        video.removeEventListener("canplay", done);
        video.removeEventListener("timeupdate", done);
      };
      const timer = setTimeout(done, 220);

      if (token !== this.playToken) {
        cleanup();
        resolve();
        return;
      }

      video.addEventListener("seeked", done, { once: true });
      video.addEventListener("canplay", done, { once: true });
      video.addEventListener("timeupdate", done, { once: true });
    });
  }

  waitForPresentedFrame(video, token) {
    return new Promise((resolve) => {
      let callbackId = null;
      const done = () => {
        cleanup();
        resolve();
      };
      const cleanup = () => {
        clearTimeout(timer);
        video.removeEventListener("timeupdate", done);
        video.removeEventListener("playing", done);
        if (
          callbackId !== null &&
          typeof video.cancelVideoFrameCallback === "function"
        ) {
          video.cancelVideoFrameCallback(callbackId);
        }
      };
      const timer = setTimeout(done, this.framePresentTimeoutMs);

      if (token !== this.playToken) {
        cleanup();
        resolve();
        return;
      }

      if (typeof video.requestVideoFrameCallback === "function") {
        callbackId = video.requestVideoFrameCallback(done);
        return;
      }

      if (video.readyState >= HTMLMediaElement.HAVE_CURRENT_DATA) {
        requestAnimationFrame(() => requestAnimationFrame(done));
        return;
      }

      video.addEventListener("timeupdate", done, { once: true });
      video.addEventListener("playing", done, { once: true });
    });
  }

}

/* Play read-aloud narration and sign-language video together. */
(() => {
  if (window.__adtTtsSignSyncInstalled) return;
  window.__adtTtsSignSyncInstalled = true;

  const narrationAudio = (media) =>
    media instanceof HTMLAudioElement && /\/content\/i18n\/[^/]+\/audio\//.test(media.src);
  const signVideo = (media) =>
    media instanceof HTMLVideoElement && /\/content\/i18n\/[^/]+\/video\//.test(media.currentSrc || media.src);

  let signVideoDismissed = false;
  let activeAudio = null;
  let syncingFromAudio = false;
  let syncingFromVideo = false;
  let manualVideoControlUntil = 0;

  const currentVideo = () => [...document.querySelectorAll("video")].find(signVideo) ?? null;

  const positionVideo = (video) => {
    const panel = video.parentElement;
    const toolbar = document.querySelector(
      '[role="group"][aria-label="Vidhibiti vya kusoma kwa sauti"], [role="group"][aria-label="Read aloud controls"]',
    );
    if (!panel || !toolbar) return;
    const toolbarTop = toolbar.getBoundingClientRect().top;
    panel.style.setProperty("bottom", `${Math.max(16, window.innerHeight - toolbarTop + 14)}px`, "important");
    panel.style.setProperty("right", "1rem", "important");
  };

  const showSignLanguage = () => {
    if (signVideoDismissed) return;
    const toggle = [...document.querySelectorAll("button")].find((button) =>
      ["Lugha ya ishara", "Sign language"].includes(button.getAttribute("aria-label")),
    );
    if (toggle && toggle.getAttribute("aria-pressed") !== "true") toggle.click();
  };

  const startVideoWithAudio = (attempt = 0) => {
    if (!activeAudio || activeAudio.paused || signVideoDismissed) return;
    const video = currentVideo();
    if (!video) {
      showSignLanguage();
      if (attempt < 12) window.setTimeout(() => startVideoWithAudio(attempt + 1), 80);
      return;
    }
    positionVideo(video);
    syncingFromAudio = true;
    void video.play().catch(() => {}).finally(() => {
      window.setTimeout(() => { syncingFromAudio = false; }, 100);
    });
  };

  const pauseVideoWithAudio = () => {
    const video = currentVideo();
    if (!video || video.paused) return;
    syncingFromAudio = true;
    video.pause();
    window.setTimeout(() => { syncingFromAudio = false; }, 100);
  };

  // The reader runtime treats TTS and sign language as competing media. Keep
  // the video's native play event away from that handler so both can play.
  document.addEventListener("play", (event) => {
    if (!signVideo(event.target)) return;
    positionVideo(event.target);
    event.stopPropagation();
    if (activeAudio && activeAudio.paused && !syncingFromAudio) {
      syncingFromVideo = true;
      void activeAudio.play().catch(() => {}).finally(() => {
        window.setTimeout(() => { syncingFromVideo = false; }, 100);
      });
    }
  }, true);

  // A learner pause on either player pauses its companion. A pause requested
  // by this script is ignored by the reciprocal listener.
  document.addEventListener("pause", (event) => {
    const video = event.target;
    if (!signVideo(video) || video.ended || syncingFromAudio || !activeAudio || activeAudio.paused) return;
    if (performance.now() >= manualVideoControlUntil) {
      // The bundled reader paused the video after starting TTS. Restore it.
      window.setTimeout(startVideoWithAudio, 0);
      return;
    }
    syncingFromVideo = true;
    activeAudio.pause();
    window.setTimeout(() => { syncingFromVideo = false; }, 100);
  }, true);

  document.addEventListener("pointerdown", (event) => {
    if (event.target instanceof Element && event.target.closest("video")) {
      manualVideoControlUntil = performance.now() + 900;
    }
  }, true);

  document.addEventListener("click", (event) => {
    const button = event.target.closest?.("button");
    if (!button) return;
    const label = button.getAttribute("aria-label");
    if (["Lugha ya ishara", "Sign language"].includes(label)) {
      signVideoDismissed = button.getAttribute("aria-pressed") === "true";
    }
    if (["Funga", "Close"].includes(label) && currentVideo()?.parentElement?.contains(button)) {
      signVideoDismissed = true;
    }
  }, true);

  const nativePlay = HTMLMediaElement.prototype.play;
  HTMLMediaElement.prototype.play = function (...args) {
    if (narrationAudio(this)) {
      activeAudio = this;
      this.addEventListener("pause", () => {
        if (!this.ended && !syncingFromVideo) pauseVideoWithAudio();
      }, { once: true });
      // Start the signer with voice-over. Retry briefly because the reader
      // creates the floating video panel after its toggle has been clicked.
      window.setTimeout(startVideoWithAudio, 0);
      window.setTimeout(startVideoWithAudio, 120);
      window.setTimeout(startVideoWithAudio, 360);
    }
    return nativePlay.apply(this, args);
  };

  window.addEventListener("resize", () => {
    const video = currentVideo();
    if (video) positionVideo(video);
  });
})();

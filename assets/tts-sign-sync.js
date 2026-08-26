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
  let videoPausedByLearner = false;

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
    if (!activeAudio || activeAudio.paused || signVideoDismissed || videoPausedByLearner) return;
    const video = currentVideo();
    if (!video) {
      showSignLanguage();
      if (attempt < 12) window.setTimeout(() => startVideoWithAudio(attempt + 1), 80);
      return;
    }
    positionVideo(video);
    void video.play().catch(() => {});
  };

  // The reader runtime treats TTS and sign language as competing media. Keep
  // the video's native play event away from that handler so both can play.
  document.addEventListener("play", (event) => {
    if (!signVideo(event.target)) return;
    videoPausedByLearner = false;
    positionVideo(event.target);
    event.stopPropagation();
  }, true);

  // A narration page is made of several short MP3 files. Once the learner
  // pauses video, no later narration segment may restart it.
  document.addEventListener("pause", (event) => {
    if (!signVideo(event.target) || event.target.ended) return;
    videoPausedByLearner = true;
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

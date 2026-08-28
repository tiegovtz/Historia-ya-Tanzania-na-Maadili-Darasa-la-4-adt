/* Announce the end of the current page after read-aloud finishes. */
(() => {
  if (window.__adtPageEndAnnouncerInstalled) return;
  window.__adtPageEndAnnouncerInstalled = true;

  const narrationAudio = (media) =>
    media instanceof HTMLAudioElement && /\/content\/i18n\/[^/]+\/audio\//.test(media.src);

  let endTimer = null;
  const announce = () => {
    const liveRegion = document.getElementById("adt-page-end-announcement");
    if (liveRegion) liveRegion.textContent = "Mwisho wa ukurasa.";
    const audio = new Audio("./content/i18n/sw-TZ/audio/adt_mwisho_wa_ukurasa_rehema.mp3");
    audio.volume = 1;
    void audio.play().catch(() => {});
  };

  document.addEventListener("ended", (event) => {
    const audio = event.target;
    if (!narrationAudio(audio)) return;
    window.clearTimeout(endTimer);
    const finishedSrc = audio.currentSrc;
    endTimer = window.setTimeout(() => {
      if (audio.currentSrc === finishedSrc && audio.ended) announce();
    }, 60);
  }, true);

  document.addEventListener("play", (event) => {
    if (narrationAudio(event.target)) window.clearTimeout(endTimer);
  }, true);

  const installLiveRegion = () => {
    if (document.getElementById("adt-page-end-announcement")) return;
    const region = document.createElement("div");
    region.id = "adt-page-end-announcement";
    region.className = "sr-only";
    region.setAttribute("aria-live", "polite");
    region.setAttribute("aria-atomic", "true");
    document.body.append(region);
  };
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", installLiveRegion, { once: true });
  else installLiveRegion();
})();

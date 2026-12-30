(() => {
  "use strict";
  const player = document.querySelector("video");
  const track = player.querySelector("track");
  // Chrome denies a separate file:// WebVTT request even next to a local video.
  track.src = location.protocol === "file:"
    ? URL.createObjectURL(new Blob([JSON.parse(document.querySelector("#offline-captions").textContent)], {type:"text/vtt"}))
    : track.dataset.src;
  const cues = [...document.querySelectorAll(".cue")];
  const chapters = [...document.querySelectorAll("aside li a")];
  const list = document.querySelector("aside ol");
  let current;
  function sync() {
    const active = cues.findLast(cue => Number(cue.dataset.start) <= player.currentTime) || cues[0];
    if (active === current) return;
    current = active;
    const chapter = chapters[Number(active.dataset.slide)-1];
    document.querySelectorAll("[aria-current]").forEach(node => node.removeAttribute("aria-current"));
    active.setAttribute("aria-current","true");
    chapter.setAttribute("aria-current","true");
    document.querySelector("#resume").href = active.lastElementChild.href;
    const y = chapter.offsetTop;
    if (y < list.scrollTop || y+chapter.offsetHeight > list.scrollTop+list.clientHeight)
      list.scrollTop = y - list.clientHeight/3;
  }
  let localCopy;
  async function jump(play) {
    const params = new URLSearchParams(location.search);
    if (!params.has("t")) return;
    const time = Number(params.get("t"));
    if (!Number.isFinite(time) || time < 0) return;
    // Some local static servers return 200 for every range request. Only on
    // a failed seek, load one seekable copy for all subsequent chapter links.
    if (time > 0 && player.readyState && (!player.seekable.length ||
        player.seekable.end(0) < time) && /^https?:/.test(player.currentSrc)) {
      const request = location.search;
      localCopy ??= fetch(player.currentSrc, {cache:"no-store"}).then(response => {
        if (!response.ok) throw new Error("Video unavailable");
        return response.blob();
      }).then(blob => URL.createObjectURL(blob));
      try {
        const url = await localCopy;
        if (location.search !== request) return;
        player.src = url;
      } catch {
        localCopy = null;
      }
    }
    player.currentTime = time;
    if (play) player.play().catch(() => {});
    sync();
  }
  document.addEventListener("click", event => {
    const link = event.target.closest('a[href^="?t="]');
    if (!link || event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
    event.preventDefault();
    history.replaceState(null,"",link.search);
    jump(true);
    if (player.getBoundingClientRect().top < 0) player.scrollIntoView({block:"center"});
  });
  player.addEventListener("timeupdate", sync);
  player.addEventListener("seeked", sync);
  if (player.readyState) jump(false);
  else player.addEventListener("loadedmetadata", () => jump(false), {once:true});
  sync();
})();

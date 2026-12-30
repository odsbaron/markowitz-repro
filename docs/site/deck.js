(() => {
  "use strict";
  const $ = selector => document.querySelector(selector);
  const root = document.documentElement;
  const stage = $("#stage");
  const pages = [...stage.querySelectorAll(".slide")];
  const titles = pages.map(page => page.querySelector("h1,h2").textContent.trim());
  const {notes, months} = JSON.parse($("#deck-data").textContent);
  const list = $("#chooser");
  const speaker = $("#speaker");
  const zoom = $("#zoom");
  const count = $(".count");
  const full = $("#full");
  const number = n => String(n).padStart(2, "0");
  const plain = matchMedia("(prefers-reduced-motion: reduce)");
  let current = -1;

  const links = pages.map((page, i) => {
    const text = number(i+1) + "  " + titles[i];
    const track = document.createElement("a");
    track.href = "#" + page.id;
    track.title = text;
    track.setAttribute("aria-label", text);
    $(".segments").append(track);
    const row = track.cloneNode();
    const num = document.createElement("span");
    num.textContent = number(i+1);
    row.append(num, titles[i]);
    list.querySelector("nav").append(row);
    return [track, row];
  });

  function replay() {
    const page = pages[current];
    page.classList.remove("running");
    if (plain.matches) return;
    if (current === 11) clearCursor();
    // A synchronous layout boundary also restarts the SVG animations on replay.
    void page.offsetWidth;
    page.classList.add("running");
  }

  function show(index, push = false) {
    if (index < 0 || index >= pages.length) return;
    if (list.open) list.close();
    if (zoom.open) zoom.close();
    if (current === index) return;
    current = index;
    const page = pages[index];
    if (push) history.pushState(null, "", "#" + page.id);
    pages.forEach((slide, i) => {
      slide.hidden = i !== index;
      slide.classList.remove("running");
      links[i][0].classList.toggle("past", i < index);
      for (const a of links[i]) {
        if (i === index) a.setAttribute("aria-current", "page");
        else a.removeAttribute("aria-current");
      }
    });
    stage.scrollTop = 0;
    count.textContent = number(index+1) + " / " + pages.length;
    $("#prev").disabled = index === 0;
    const end = index === pages.length-1;
    $("#next").setAttribute("aria-label", end ? "Restart presentation" : "Next slide");
    $("#next").title = end ? "Back to the beginning" : "Next slide (→)";
    $("#next use").setAttribute("href", end ? "#i-replay" : "#i-right");
    document.title = titles[index] + " · Markowitz";
    if (speaker.open) renderNotes();
    replay();
  }

  function readHash() {
    const index = pages.findIndex(p => "#" + p.id === location.hash);
    if (index < 0 && location.hash && !/^#slide-/.test(location.hash)) {
      const legacy = JSON.parse($("#old-anchors").textContent);
      if (legacy.includes(location.hash.slice(1))) {
        location.replace("overview.html" + location.search + location.hash);
        return;
      }
    }
    show(Math.max(0, index));
  }
  addEventListener("hashchange", readHash);
  addEventListener("popstate", readHash);
  document.addEventListener("click", e => {
    const a = e.target.closest('a[href^="#slide-"]');
    if (!a || e.altKey || e.shiftKey || e.metaKey || e.ctrlKey) return;
    e.preventDefault();
    show(pages.findIndex(page => "#" + page.id === a.hash), true);
  });
  $("#prev").onclick = () => show(current-1, true);
  $("#next").onclick = () => show((current+1)%pages.length, true);
  stage.addEventListener("click", e => {
    if (e.target.closest("[data-replay]")) replay();
    if (e.target.closest("[data-zoom]")) enlarge();
  });

  function enlarge() {
    const svg = pages[current].querySelector(".visual > svg");
    if (!svg) return;
    // Display the current chart state without duplicating any document IDs.
    const image = document.createElement("img");
    const copy = svg.cloneNode(true);
    copy.setAttribute("xmlns", "http://www.w3.org/2000/svg");
    copy.setAttribute("font-family", "Helvetica Neue, Arial, sans-serif");
    image.alt = svg.getAttribute("aria-label");
    image.src = "data:image/svg+xml;charset=utf-8," + encodeURIComponent(copy.outerHTML);
    $("#zoom-title").textContent = titles[current];
    const panel = zoom.querySelector(".big-figure");
    panel.replaceChildren(image);
    zoom.showModal();
    panel.scrollLeft = 0;
    panel.focus();
  }

  function renderNotes() {
    const note = notes[current];
    $("#script-title").textContent = "Notes · " + number(current+1);
    $("#timing").textContent = note
      ? "Speaker " + note.speaker + " · " + note.seconds + " seconds"
      : "Discussion · " + titles[current];
    $("#script").textContent = note ? note.text : (current === 18
      ? "For a positive optimum the risk constraint binds. Appendix B gives the full KKT argument and the shadow price of the risk budget."
      : "The paper uses the January 5, 2024 manuscript for equation numbers. Appendix C lists the nine replication differences.");
    $("#original").href = "presentation/Portfolio_Risk.pdf#page=" + (current+1);
  }
  // Native dialogs provide focus trapping, Escape and restoration of focus.
  for (const d of [list, speaker, zoom]) {
    d.querySelector("[data-close]").onclick = () => d.close();
    d.addEventListener("click", e => {
      if (e.target !== d) return;
      const box = d.getBoundingClientRect();
      if (e.clientX < box.left || e.clientX > box.right ||
          e.clientY < box.top || e.clientY > box.bottom) d.close();
    });
  }
  $("#slides").onclick = () => {
    list.showModal();
    links[current][1].focus({preventScroll:true});
    links[current][1].scrollIntoView({block:"center"});
  };
  $("#notes").onclick = () => {
    renderNotes();
    speaker.showModal();
  };

  function fullState() {
    const active = !!document.fullscreenElement || root.classList.contains("focus-mode");
    full.setAttribute("aria-pressed", String(active));
    full.title = active ? "Exit full screen (F)" : "Full screen (F)";
    full.setAttribute("aria-label", full.title.slice(0,-4));
    full.querySelector("use").setAttribute("href", active ? "#i-exit" : "#i-full");
  }
  full.onclick = async () => {
    try {
      if (document.fullscreenElement) await document.exitFullscreen();
      else if (root.classList.contains("focus-mode")) root.classList.remove("focus-mode");
      else await root.requestFullscreen();
    } catch {
      // Mobile browsers may not expose the Fullscreen API.
      root.classList.toggle("focus-mode");
    }
    fullState();
  };
  document.addEventListener("fullscreenchange", fullState);

  document.addEventListener("keydown", e => {
    if (e.metaKey || e.altKey || e.ctrlKey) return;
    const key = e.key.toLowerCase();
    if (e.target.closest("input,select,textarea") && !["f","s","n","z","r"].includes(key)) return;
    if (zoom.open) {
      if (key === "z") zoom.close();
      return;
    }
    if (list.open) {
      if (key === "s") list.close();
      return;
    }
    if (speaker.open && key === "n") { speaker.close(); return; }
    if (key === "escape" && !speaker.open && root.classList.contains("focus-mode")) {
      root.classList.remove("focus-mode");
      fullState();
      return;
    }
    if (key === " " && e.target.closest("button,a") && e.target.matches(":focus-visible")) return;
    const action = {
      arrowright: () => show(current+1, true), arrowleft: () => show(current-1, true),
      pagedown: () => show(current+1, true), pageup: () => show(current-1, true),
      " ": () => show(current + (e.shiftKey ? -1 : 1), true),
      home: () => show(0,true), end: () => show(pages.length-1,true),
      f: () => full.click(), s: () => $("#slides").click(),
      n: () => $("#notes").click(), r: replay, z: enlarge
    }[key];
    if (typeof action !== "function" || (speaker.open && key.length === 1 && key !== " ")) return;
    e.preventDefault();
    if (!e.repeat || key.length > 1) action();
  });

  let start;
  stage.addEventListener("touchstart", e => {
    start = e.touches.length === 1 && !e.target.closest("input,select,button,a") ? e.touches[0] : null;
  }, {passive:true});
  stage.addEventListener("touchcancel", () => {start = null;});
  stage.addEventListener("touchend", e => {
    if (!start || e.touches.length) return;
    const dx = e.changedTouches[0].clientX - start.clientX;
    const dy = e.changedTouches[0].clientY - start.clientY;
    start = null;
    if (Math.abs(dx) > Math.max(46,innerWidth*.065) && Math.abs(dx) > 1.6*Math.abs(dy)) {
      show(current-Math.sign(dx),true);
    }
  },{passive:true});

  // Inspect the monthly paths in SVG coordinates, including any letterboxing.
  const plot = $("#slide-12 .visual");
  const chart = plot.querySelector("svg");
  const cursor = document.createElement("output");
  cursor.className = "cursor";
  function clearCursor(){cursor.hidden = true;}
  clearCursor();
  plot.append(cursor);
  chart.addEventListener("pointermove", inspect);
  chart.addEventListener("pointerdown", inspect);
  chart.addEventListener("pointerleave", e => {if (e.pointerType !== "touch") clearCursor();});
  function inspect(e) {
    const transform = chart.getScreenCTM();
    const point = new DOMPoint(e.clientX,e.clientY).matrixTransform(transform.inverse());
    const x = (point.x-65)/731;
    if (x < 0 || x > 1 || point.y < 0 || point.y > 316) return clearCursor();
    const index = Math.round(x*(months.length-1));
    const [date, scaled, cov] = months[index];
    const box = plot.getBoundingClientRect();
    const pixel = new DOMPoint(65+731*index/(months.length-1),15).matrixTransform(transform);
    cursor.style.left = (pixel.x-box.left)+"px";
    cursor.style.top = (pixel.y-box.top)+"px";
    cursor.classList.toggle("flip", x > .46);
    cursor.textContent = date+"\nCovariance only  "+cov.toFixed(2)+"%\nScaled basic  "+scaled.toFixed(2)+"%";
    cursor.hidden = false;
  }

  root.classList.add("ready");
  readHash();
})();

(() => {
  "use strict";

  const DEFAULTS = {
    enabled: true,
    animations: true,
    speed: 1.0,
    mode: "all",
    theme: "crimson",
    disabledHosts: []
  };

  const THEME_META = {
    crimson: { dir: "cursors", c1: "#ff003c", c2: "#00f0ff" },
    blue: { dir: "cursors_blue", c1: "#008cff", c2: "#58f8ff" },
    inferno: { dir: "cursors_inferno", c1: "#ff6a00", c2: "#ffd84d" },
    sky: { dir: "cursors_sky", c1: "#4b74e8", c2: "#ffc14d" }
  };

  const enabledToggle = document.getElementById("enabledToggle");
  const animToggle = document.getElementById("animToggle");
  const speedSlider = document.getElementById("speedSlider");
  const speedLabel = document.getElementById("speedLabel");
  const statusPill = document.getElementById("statusPill");
  const themeCrimson = document.getElementById("themeCrimson");
  const themeBlue = document.getElementById("themeBlue");
  const themeInferno = document.getElementById("themeInferno");
  const themeSky = document.getElementById("themeSky");
  const modeAll = document.getElementById("modeAll");
  const modeExtras = document.getElementById("modeExtras");
  const siteBtn = document.getElementById("siteBtn");
  const resetBtn = document.getElementById("resetBtn");

  const padArrow = document.getElementById("padArrow");
  const padLink = document.getElementById("padLink");
  const padWait = document.getElementById("padWait");
  const padGrab = document.getElementById("padGrab");
  const padZoom = document.getElementById("padZoom");
  const imgArrow = document.getElementById("imgArrow");
  const imgLink = document.getElementById("imgLink");
  const imgWait = document.getElementById("imgWait");
  const imgGrab = document.getElementById("imgGrab");
  const imgZoom = document.getElementById("imgZoom");

  const chips = Array.from(document.querySelectorAll(".chip"));

  const popScan = document.getElementById("popScan");
  let currentHost = null;
  let waitTimer = null;
  let waitIdx = 0;

  function triggerPopScan() {
    if (!popScan) return;
    popScan.classList.remove("active");
    void popScan.offsetWidth;
    popScan.classList.add("active");
  }

  function normalizeTheme(theme) {
    return THEME_META[theme] ? theme : "crimson";
  }

  function currentBodyTheme() {
    if (document.body.classList.contains("theme-blue")) return "blue";
    if (document.body.classList.contains("theme-inferno")) return "inferno";
    if (document.body.classList.contains("theme-sky")) return "sky";
    return "crimson";
  }

  function applyPopupCursors(theme, anims, speed) {
    const base = THEME_META[normalizeTheme(theme)].dir;
    document.body.style.cursor = `url("${base}/normal.cur"), default`;

    imgArrow.src = `${base}/normal.cur`;
    imgLink.src = `${base}/link.cur`;
    imgGrab.src = `${base}/grab.cur`;
    imgZoom.src = `${base}/zoom-in.cur`;

    padArrow.style.cursor = `url("${base}/normal.cur"), default`;
    padLink.style.cursor = `url("${base}/link.cur"), pointer`;
    padGrab.style.cursor = `url("${base}/grab.cur"), grab`;
    padZoom.style.cursor = `url("${base}/zoom-in.cur"), zoom-in`;

    if (waitTimer !== null) {
      clearInterval(waitTimer);
      waitTimer = null;
    }
    if (!anims) {
      padWait.style.cursor = `url("${base}/anim/busy_0.cur"), wait`;
      imgWait.src = `${base}/anim/busy_0.cur`;
      return;
    }
    const delay = Math.max(25, Math.round(65 / Math.max(0.25, speed || 1.0)));
    waitTimer = setInterval(() => {
      waitIdx = (waitIdx + 1) % 12;
      const src = `${base}/anim/busy_${waitIdx}.cur`;
      padWait.style.cursor = `url("${src}"), wait`;
      imgWait.src = src;
    }, delay);
  }

  function updateSliderVisual(val, theme) {
    const min = 0.5;
    const max = 2.0;
    const pct = ((val - min) / (max - min)) * 100;
    const { c1, c2 } = THEME_META[normalizeTheme(theme)];
    speedSlider.style.background = `linear-gradient(90deg, #e84246 0%, #5ef0f6 ${pct}%, #1c0c11 ${pct}%)`;
    chips.forEach((c) => {
      c.classList.toggle("active", Math.abs(Number(c.dataset.speed) - val) < 0.05);
    });
  }

  function renderPill(enabled, disabledHosts) {
    const pausedSite = currentHost && disabledHosts.includes(currentHost);
    if (!enabled || pausedSite) {
      statusPill.textContent = pausedSite && enabled ? "PAUSED" : "OFF";
      statusPill.classList.add("off");
    } else {
      statusPill.textContent = "ACTIVE";
      statusPill.classList.remove("off");
    }
  }

  function renderSiteButton(disabledHosts) {
    if (!currentHost) {
      siteBtn.disabled = true;
      siteBtn.textContent = "Protected browser page";
      siteBtn.classList.remove("paused");
      return;
    }
    siteBtn.disabled = false;
    const isPaused = disabledHosts.includes(currentHost);
    if (isPaused) {
      siteBtn.textContent = `Resume on ${currentHost}`;
      siteBtn.classList.add("paused");
    } else {
      siteBtn.textContent = `Pause on ${currentHost}`;
      siteBtn.classList.remove("paused");
    }
  }

  function applyUI(cfg) {
    const enabled = Boolean(cfg.enabled);
    const anims = Boolean(cfg.animations);
    const sp = Number(cfg.speed) || 1.0;
    const mode = cfg.mode === "extras" ? "extras" : "all";
    const theme = normalizeTheme(cfg.theme);
    const hosts = Array.isArray(cfg.disabledHosts) ? cfg.disabledHosts : [];

    document.body.classList.toggle("theme-blue", theme === "blue");
    document.body.classList.toggle("theme-inferno", theme === "inferno");
    document.body.classList.toggle("theme-sky", theme === "sky");
    themeCrimson.classList.toggle("active-crimson", theme === "crimson");
    themeBlue.classList.toggle("active-blue", theme === "blue");
    themeInferno.classList.toggle("active-inferno", theme === "inferno");
    themeSky.classList.toggle("active-sky", theme === "sky");

    enabledToggle.checked = enabled;
    animToggle.checked = anims;
    speedSlider.value = String(sp);
    speedLabel.textContent = `${sp.toFixed(1)}x`;
    updateSliderVisual(sp, theme);

    modeAll.classList.toggle("active", mode === "all");
    modeExtras.classList.toggle("active", mode === "extras");

    renderSiteButton(hosts);
    renderPill(enabled, hosts);
    applyPopupCursors(theme, anims, sp);
  }

  function loadState() {
    chrome.storage.local.get(DEFAULTS, applyUI);
  }

  chrome.tabs.query({ active: true, currentWindow: true }, (tabs) => {
    const url = tabs && tabs[0] && tabs[0].url ? tabs[0].url : "";
    try {
      const parsed = new URL(url);
      if (parsed.protocol === "http:" || parsed.protocol === "https:" || parsed.protocol === "file:") {
        currentHost = parsed.hostname || "local-file";
      }
    } catch (_) {
      currentHost = null;
    }
    loadState();
  });

  enabledToggle.addEventListener("change", () => {
    triggerPopScan();
    chrome.storage.local.set({ enabled: enabledToggle.checked }, loadState);
  });

  animToggle.addEventListener("change", () => {
    triggerPopScan();
    chrome.storage.local.set({ animations: animToggle.checked }, loadState);
  });

  [themeCrimson, themeBlue, themeInferno, themeSky].forEach((btn) => {
    btn.addEventListener("click", () => {
      triggerPopScan();
      chrome.storage.local.set({ theme: btn.dataset.theme }, loadState);
    });
  });

  [modeAll, modeExtras].forEach((btn) => {
    btn.addEventListener("click", () => {
      triggerPopScan();
      chrome.storage.local.set({ mode: btn.dataset.mode }, loadState);
    });
  });

  speedSlider.addEventListener("input", () => {
    const sp = Number(speedSlider.value) || 1.0;
    const theme = currentBodyTheme();
    speedLabel.textContent = `${sp.toFixed(1)}x`;
    updateSliderVisual(sp, theme);
    chrome.storage.local.set({ speed: sp }, () => applyPopupCursors(theme, animToggle.checked, sp));
  });

  chips.forEach((chip) => {
    chip.addEventListener("click", () => {
      const sp = Number(chip.dataset.speed);
      const theme = currentBodyTheme();
      speedSlider.value = String(sp);
      speedLabel.textContent = `${sp.toFixed(1)}x`;
      updateSliderVisual(sp, theme);
      chrome.storage.local.set({ speed: sp }, () => applyPopupCursors(theme, animToggle.checked, sp));
    });
  });

  siteBtn.addEventListener("click", () => {
    if (!currentHost) {
      return;
    }
    chrome.storage.local.get({ disabledHosts: [] }, (cfg) => {
      const list = Array.isArray(cfg.disabledHosts) ? [...cfg.disabledHosts] : [];
      const idx = list.indexOf(currentHost);
      if (idx >= 0) {
        list.splice(idx, 1);
      } else {
        list.push(currentHost);
      }
      chrome.storage.local.set({ disabledHosts: list }, loadState);
    });
  });

  resetBtn.addEventListener("click", () => {
    triggerPopScan();
    chrome.storage.local.set(DEFAULTS, loadState);
  });

  setTimeout(triggerPopScan, 70);
})();

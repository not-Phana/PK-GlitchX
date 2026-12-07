(() => {
  "use strict";

  const DEFAULTS = {
    enabled: true,
    animations: true,
    speed: 1.0,
    mode: "all",
    disabledHosts: []
  };

  const enabledToggle = document.getElementById("enabledToggle");
  const animToggle = document.getElementById("animToggle");
  const speedSlider = document.getElementById("speedSlider");
  const speedLabel = document.getElementById("speedLabel");
  const statusPill = document.getElementById("statusPill");
  const modeAll = document.getElementById("modeAll");
  const modeExtras = document.getElementById("modeExtras");
  const siteBtn = document.getElementById("siteBtn");
  const resetBtn = document.getElementById("resetBtn");
  const padWait = document.getElementById("padWait");
  const padWaitImg = document.getElementById("padWaitImg");
  const chips = Array.from(document.querySelectorAll(".chip"));

  let currentHost = null;
  let waitTimer = null;
  let waitIdx = 0;

  function startPadPreview(enabled, speed) {
    if (waitTimer !== null) {
      clearInterval(waitTimer);
      waitTimer = null;
    }
    if (!enabled) {
      padWait.style.cursor = 'url("cursors/anim/busy_0.cur"), wait';
      if (padWaitImg) {
        padWaitImg.src = "cursors/anim/busy_0.cur";
      }
      return;
    }
    const delay = Math.max(25, Math.round(65 / Math.max(0.25, speed || 1.0)));
    waitTimer = setInterval(() => {
      waitIdx = (waitIdx + 1) % 12;
      const src = `cursors/anim/busy_${waitIdx}.cur`;
      padWait.style.cursor = `url("${src}"), wait`;
      if (padWaitImg) {
        padWaitImg.src = src;
      }
    }, delay);
  }

  function updateSliderVisual(val) {
    const min = 0.5;
    const max = 2.0;
    const pct = ((val - min) / (max - min)) * 100;
    speedSlider.style.background = `linear-gradient(90deg, #ff003c 0%, #00f0ff ${pct}%, #1a1c2b ${pct}%)`;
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
    const hosts = Array.isArray(cfg.disabledHosts) ? cfg.disabledHosts : [];

    enabledToggle.checked = enabled;
    animToggle.checked = anims;
    speedSlider.value = String(sp);
    speedLabel.textContent = `${sp.toFixed(1)}x`;
    updateSliderVisual(sp);

    modeAll.classList.toggle("active", mode === "all");
    modeExtras.classList.toggle("active", mode === "extras");

    renderSiteButton(hosts);
    renderPill(enabled, hosts);
    startPadPreview(anims, sp);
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
    chrome.storage.local.set({ enabled: enabledToggle.checked }, loadState);
  });

  animToggle.addEventListener("change", () => {
    chrome.storage.local.set({ animations: animToggle.checked }, loadState);
  });

  [modeAll, modeExtras].forEach((btn) => {
    btn.addEventListener("click", () => {
      chrome.storage.local.set({ mode: btn.dataset.mode }, loadState);
    });
  });

  speedSlider.addEventListener("input", () => {
    const sp = Number(speedSlider.value) || 1.0;
    speedLabel.textContent = `${sp.toFixed(1)}x`;
    updateSliderVisual(sp);
    chrome.storage.local.set({ speed: sp }, () => startPadPreview(animToggle.checked, sp));
  });

  chips.forEach((chip) => {
    chip.addEventListener("click", () => {
      const sp = Number(chip.dataset.speed);
      speedSlider.value = String(sp);
      speedLabel.textContent = `${sp.toFixed(1)}x`;
      updateSliderVisual(sp);
      chrome.storage.local.set({ speed: sp }, () => startPadPreview(animToggle.checked, sp));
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
    chrome.storage.local.set(DEFAULTS, loadState);
  });
})();

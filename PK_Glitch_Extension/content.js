(() => {
  "use strict";

  const SYSTEM_MAP = {
    "default": "normal.cur",
    "auto": "normal.cur",
    "pointer": "link.cur",
    "text": "text.cur",
    "vertical-text": "text.cur",
    "wait": "anim/busy_0.cur",
    "progress": "anim/working_0.cur",
    "crosshair": "precision.cur",
    "not-allowed": "unavailable.cur",
    "help": "help.cur",
    "ns-resize": "resize_ns.cur",
    "n-resize": "resize_ns.cur",
    "s-resize": "resize_ns.cur",
    "ew-resize": "resize_ew.cur",
    "e-resize": "resize_ew.cur",
    "w-resize": "resize_ew.cur",
    "nwse-resize": "resize_nwse.cur",
    "nw-resize": "resize_nwse.cur",
    "se-resize": "resize_nwse.cur",
    "nesw-resize": "resize_nesw.cur",
    "ne-resize": "resize_nesw.cur",
    "sw-resize": "resize_nesw.cur",
    "move": "move.cur"
  };

  const EXTRAS_MAP = {
    "alias": "alias.cur",
    "copy": "copy.cur",
    "no-drop": "no-drop.cur",
    "cell": "cell.cur",
    "grab": "grab.cur",
    "-webkit-grab": "grab.cur",
    "grabbing": "grabbing.cur",
    "-webkit-grabbing": "grabbing.cur",
    "all-scroll": "all-scroll.cur",
    "col-resize": "col-resize.cur",
    "row-resize": "row-resize.cur",
    "zoom-in": "zoom-in.cur",
    "-webkit-zoom-in": "zoom-in.cur",
    "zoom-out": "zoom-out.cur",
    "-webkit-zoom-out": "zoom-out.cur"
  };

  const ALL_MAP = { ...SYSTEM_MAP, ...EXTRAS_MAP };

  const CANONICAL_CUR = {
    "-webkit-grab": "grab",
    "-webkit-grabbing": "grabbing",
    "-webkit-zoom-in": "zoom-in",
    "-webkit-zoom-out": "zoom-out"
  };

  const ANIM_SPECS = {
    "wait": { prefix: "busy", count: 12, intervalMs: 65 },
    "progress": { prefix: "working", count: 12, intervalMs: 65 },
    "crosshair": { prefix: "crosshair", count: 6, intervalMs: 85 },
    "zoom-in": { prefix: "zoom-in", count: 6, intervalMs: 85 },
    "zoom-out": { prefix: "zoom-out", count: 6, intervalMs: 85 },
    "cell": { prefix: "cell", count: 6, intervalMs: 90 },
    "grabbing": { prefix: "grabbing", count: 6, intervalMs: 75 },
    "alias": { prefix: "alias", count: 6, intervalMs: 85 }
  };

  const preloadedUrls = new Set();

  const PAGE_HOST = location.protocol === "file:" ? "local-file" : location.hostname;

  const state = {
    enabled: true,
    animations: true,
    speed: 1.0,
    mode: "all",
    theme: "crimson",
    disabledHosts: []
  };

  let lastEl = null;
  let animTimer = null;
  let animKey = null;
  let animFrame = 0;
  let isDragging = false;
  let dragKey = null;

  const THEME_DIRS = {
    crimson: "cursors",
    blue: "cursors_blue",
    inferno: "cursors_inferno",
    sky: "cursors_sky"
  };

  function activeMap() {
    return state.mode === "extras" ? EXTRAS_MAP : ALL_MAP;
  }

  function cursorDir() {
    return THEME_DIRS[state.theme] || "cursors";
  }

  function isActiveOnPage() {
    return state.enabled && !state.disabledHosts.includes(PAGE_HOST);
  }

  function injectStyles(forceRebuild = false) {
    if (!isActiveOnPage()) {
      return;
    }
    const existing = document.getElementById("pk-glitch-cursor-style");
    if (existing && !forceRebuild) {
      return;
    }
    if (existing) {
      existing.remove();
    }

    const base = cursorDir();
    const rules = [];
    if (state.mode === "all") {
      rules.push(`:where(html, body) { cursor: url("${chrome.runtime.getURL(`${base}/normal.cur`)}"), default; }`);
      rules.push(`:where(a, button, [role="button"], summary, select) { cursor: url("${chrome.runtime.getURL(`${base}/link.cur`)}"), pointer; }`);
      rules.push(`:where(input:not([type="checkbox"]):not([type="radio"]):not([type="range"]):not([type="button"]):not([type="submit"]):not([type="reset"]), textarea, [contenteditable="true"]) { cursor: url("${chrome.runtime.getURL(`${base}/text.cur`)}"), text; }`);
    }

    const map = activeMap();
    for (const [kw, file] of Object.entries(map)) {
      if (CANONICAL_CUR[kw]) continue;
      const url = chrome.runtime.getURL(`${base}/${file}`);
      rules.push(`html [data-pk-cur="${kw}"], [data-pk-cur="${kw}"] { cursor: url("${url}"), ${kw} !important; }`);
    }
    if (map["grabbing"]) {
      const grabUrl = chrome.runtime.getURL(`${base}/${map["grabbing"]}`);
      rules.push(`html[data-pk-drag="grabbing"], html[data-pk-drag="grabbing"] * { cursor: url("${grabUrl}"), grabbing !important; }`);
    }

    for (const [kw, spec] of Object.entries(ANIM_SPECS)) {
      if (!map[kw]) {
        continue;
      }
      for (let i = 0; i < spec.count; i++) {
        const url = chrome.runtime.getURL(`${base}/anim/${spec.prefix}_${i}.cur`);
        if (!preloadedUrls.has(url)) {
          preloadedUrls.add(url);
          const pre = new Image();
          pre.src = url;
        }
        rules.push(`html [data-pk-cur="${kw}"][data-pk-frame="${i}"], [data-pk-cur="${kw}"][data-pk-frame="${i}"] { cursor: url("${url}"), ${kw} !important; }`);
        if (kw === "grabbing") {
          rules.push(`html[data-pk-drag="grabbing"][data-pk-frame="${i}"], html[data-pk-drag="grabbing"][data-pk-frame="${i}"] * { cursor: url("${url}"), grabbing !important; }`);
        }
      }
    }

    const style = document.createElement("style");
    style.id = "pk-glitch-cursor-style";
    style.textContent = rules.join("\n");
    (document.documentElement || document.head).appendChild(style);
  }

  function ensureStyleOrder() {
    if (!isActiveOnPage()) {
      return;
    }
    const existing = document.getElementById("pk-glitch-cursor-style");
    const root = document.documentElement || document.head;
    if (!existing) {
      injectStyles();
    } else if (root && root.lastElementChild !== existing) {
      root.appendChild(existing);
    }
  }

  function removeStyles() {
    stopAnim();
    isDragging = false;
    dragKey = null;
    document.documentElement.removeAttribute("data-pk-drag");
    document.documentElement.removeAttribute("data-pk-cur");
    document.documentElement.removeAttribute("data-pk-frame");
    if (lastEl && lastEl.hasAttribute("data-pk-cur")) {
      lastEl.removeAttribute("data-pk-cur");
    }
    const existing = document.getElementById("pk-glitch-cursor-style");
    if (existing) {
      existing.remove();
    }
  }

  function stopAnim() {
    if (animTimer !== null) {
      clearInterval(animTimer);
      animTimer = null;
    }
    animKey = null;
    animFrame = 0;
    if (lastEl && lastEl.hasAttribute("data-pk-frame")) {
      lastEl.removeAttribute("data-pk-frame");
    }
  }

  function startAnim(el, kw, forceRestart = false) {
    const spec = ANIM_SPECS[kw];
    const map = activeMap();
    if (!spec || !map[kw] || !state.animations || !isActiveOnPage()) {
      stopAnim();
      return;
    }
    if (!forceRestart && animTimer !== null && animKey === kw && lastEl === el) {
      return;
    }
    stopAnim();
    animKey = kw;
    animFrame = 0;
    el.setAttribute("data-pk-frame", "0");
    const delay = Math.max(25, Math.round(spec.intervalMs / Math.max(0.25, state.speed)));
    animTimer = setInterval(() => {
      if (!state.animations || !isActiveOnPage() || !el.isConnected || el.getAttribute("data-pk-cur") !== kw) {
        stopAnim();
        return;
      }
      animFrame = (animFrame + 1) % spec.count;
      el.setAttribute("data-pk-frame", String(animFrame));
    }, delay);
  }

  function resolveKeyword(rawCursor) {
    if (!rawCursor) {
      return null;
    }
    const lower = rawCursor.trim().toLowerCase();
    if (lower === "none") {
      return null;
    }
    const parts = lower.split(",");
    const lastToken = parts[parts.length - 1].trim().split(/\s+/)[0];
    const canonical = CANONICAL_CUR[lastToken] || lastToken;
    return activeMap()[canonical] ? canonical : null;
  }

  function applyCursorForTarget(target) {
    if (!isActiveOnPage()) {
      removeStyles();
      return;
    }
    if (isDragging && dragKey) {
      return;
    }
    if (!(target instanceof Element)) {
      return;
    }
    if (!document.getElementById("pk-glitch-cursor-style")) {
      injectStyles();
    }

    if (lastEl && lastEl !== target) {
      stopAnim();
      if (lastEl.hasAttribute("data-pk-cur")) {
        lastEl.removeAttribute("data-pk-cur");
      }
    }

    if (target.hasAttribute("data-pk-cur")) {
      target.removeAttribute("data-pk-cur");
    }
    if (target.hasAttribute("data-pk-frame")) {
      target.removeAttribute("data-pk-frame");
    }

    const computed = getComputedStyle(target).cursor;
    if (computed && computed.includes("url(") && !computed.includes("chrome-extension://")) {
      stopAnim();
      lastEl = target;
      return;
    }

    const kw = resolveKeyword(computed);
    lastEl = target;
    if (kw) {
      target.setAttribute("data-pk-cur", kw);
      if (state.animations && ANIM_SPECS[kw]) {
        startAnim(target, kw);
      } else {
        stopAnim();
      }
    } else {
      stopAnim();
    }
  }

  function syncSettings(nextCfg) {
    const modeChanged = "mode" in nextCfg && nextCfg.mode !== state.mode;
    const themeChanged = "theme" in nextCfg && nextCfg.theme !== state.theme;
    if ("enabled" in nextCfg) {
      state.enabled = Boolean(nextCfg.enabled);
    }
    if ("animations" in nextCfg) {
      state.animations = Boolean(nextCfg.animations);
    }
    if ("speed" in nextCfg) {
      state.speed = Number(nextCfg.speed) || 1.0;
    }
    if ("mode" in nextCfg) {
      state.mode = nextCfg.mode === "extras" ? "extras" : "all";
    }
    if ("theme" in nextCfg) {
      state.theme = THEME_DIRS[nextCfg.theme] ? nextCfg.theme : "crimson";
    }
    if ("disabledHosts" in nextCfg) {
      state.disabledHosts = Array.isArray(nextCfg.disabledHosts) ? nextCfg.disabledHosts : [];
    }

    if (!isActiveOnPage()) {
      removeStyles();
      return;
    }
    injectStyles(modeChanged || themeChanged);
    if (lastEl && lastEl.isConnected) {
      const kw = lastEl.getAttribute("data-pk-cur");
      if (kw && !activeMap()[kw]) {
        lastEl.removeAttribute("data-pk-cur");
        stopAnim();
      } else if (kw && state.animations && ANIM_SPECS[kw]) {
        startAnim(lastEl, kw, true);
      } else {
        stopAnim();
      }
    }
  }

  chrome.storage.local.get(
    { enabled: true, animations: true, speed: 1.0, mode: "all", theme: "crimson", disabledHosts: [] },
    (cfg) => syncSettings(cfg)
  );

  chrome.storage.onChanged.addListener((changes, area) => {
    if (area !== "local") {
      return;
    }
    const patch = {};
    for (const key of Object.keys(changes)) {
      patch[key] = changes[key].newValue;
    }
    syncSettings(patch);
  });

  document.addEventListener("DOMContentLoaded", ensureStyleOrder, { passive: true });
  document.addEventListener("fullscreenchange", ensureStyleOrder, { passive: true });
  document.addEventListener("mouseover", (e) => applyCursorForTarget(e.target), { passive: true, capture: true });
  document.addEventListener("mousemove", (e) => {
    if (e.target !== lastEl) {
      applyCursorForTarget(e.target);
    }
  }, { passive: true, capture: true });
  document.addEventListener("mousedown", (e) => {
    applyCursorForTarget(e.target);
    const kw = lastEl && lastEl.getAttribute("data-pk-cur");
    if (kw === "grab" || kw === "grabbing" || kw === "move" || kw === "col-resize" || kw === "row-resize" || kw === "ns-resize" || kw === "ew-resize" || kw === "nwse-resize" || kw === "nesw-resize") {
      isDragging = true;
      dragKey = kw === "grab" ? "grabbing" : kw;
      if (activeMap()[dragKey]) {
        document.documentElement.setAttribute("data-pk-drag", dragKey);
        document.documentElement.setAttribute("data-pk-cur", dragKey);
        if (state.animations && ANIM_SPECS[dragKey]) {
          startAnim(document.documentElement, dragKey, true);
        }
      }
    }
  }, { passive: true, capture: true });
  document.addEventListener("mouseup", (e) => {
    if (isDragging) {
      isDragging = false;
      dragKey = null;
      document.documentElement.removeAttribute("data-pk-drag");
      document.documentElement.removeAttribute("data-pk-cur");
      document.documentElement.removeAttribute("data-pk-frame");
    }
    applyCursorForTarget(e.target);
  }, { passive: true, capture: true });
  document.addEventListener("mouseleave", () => stopAnim(), { passive: true });
})();

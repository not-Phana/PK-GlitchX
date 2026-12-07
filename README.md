# PK GlitchX

Open-source cyber-crimson glitch custom cursor pack for **Windows 11** and **Chromium browsers** (Brave, Chrome, Edge).

## Features
- **28 Custom Cursors** (`32x32` `.cur` & 12-frame RIFF/ACON `.ani` loops):
  - **17 Windows System Cursors**: `normal.cur`, `link.cur`, `text.cur`, `busy.ani`, `working.ani`, `precision.cur`, `unavailable.cur`, `help.cur`, `handwriting.cur`, `alternate.cur`, `location.cur`, `person.cur`, `resize_ns.cur`, `resize_ew.cur`, `resize_nwse.cur`, `resize_nesw.cur`, `move.cur`
  - **11 Web & App Cursors**: `alias.cur`, `copy.cur`, `no-drop.cur`, `cell.cur`, `grab.cur`, `grabbing.cur`, `all-scroll.cur`, `col-resize.cur`, `row-resize.cur`, `zoom-in.cur`, `zoom-out.cur`
- **Browser Extension (`PK_Glitch_Extension/`)**:
  - Live animated frame loops in Chromium (`wait`, `progress`, `crosshair`, `zoom-in`, `zoom-out`, `cell`, `grabbing`, `alias`)
  - Cyberpunk HUD popup with Master Override, Animations toggle, Override Scope (`All Cursors` / `Web Extras Only`), Speed slider (`0.5x`–`2.0x`), Hover Preview Pad, and per-site Pause/Resume.
- **Zero-Dependency Builder**: `build_full_cyber_cursors.py` uses only Python `Pillow` and `struct`.

## Quick Install

### Windows 11
1. Open `PK_Glitch_Cursors/` in File Explorer.
2. Right-click `Install.inf` -> **Show more options** -> **Install**.
3. Open **Mouse Properties** (`Win + R` -> `main.cpl`) -> **Pointers** tab -> select **PK Glitch Crimson** -> **Apply**.

### Brave / Chrome / Edge
1. Open `brave://extensions` (or `chrome://extensions`).
2. Enable **Developer mode** (top-right).
3. Click **Load unpacked** and select `PK_Glitch_Extension/`.

## License
MIT

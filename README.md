# PK GlitchX

![PK GlitchX Cursor Pack Preview](./preview.png)
![PK GlitchX Cyber Blue Preview](./preview_blue.png)
![PK GlitchX Solar Inferno Preview](./preview_inferno.png)

**PK GlitchX** is an open-source, cyber-glitch custom cursor pack (**28 cursors** across **Crimson**, **Cyber Blue**, and **Solar Inferno** themes) for **Windows 11** and **Chromium browsers** (Brave, Chrome, Edge), complete with a native desktop HUD controller and live browser extension.

---

## What's Inside

- **3 Color Themes**:
  - **Crimson** (`PK_Glitch_Cursors/`): Cyber Crimson `#FF003C` + Magenta `#EE12E0` + Cyan `#00F0FF`
  - **Cyber Blue** (`PK_Glitch_Cursors_Blue/`): Electric Blue `#008CFF` + Violet `#6E1AFF` + Ice Cyan `#58F8FF`
  - **Solar Inferno** (`PK_Glitch_Cursors_Inferno/`): Flame Orange `#FF6A00` + Ember Red `#FF2200` + Solar Gold `#FFD84D`
- **17 Windows 11 System Cursors** (`32x32` `.cur` + 12-frame RIFF/ACON `.ani` loops)
- **11 Web & App State Cursors** (`alias`, `copy`, `no-drop`, `cell`, `grab`, `grabbing`, `all-scroll`, `col-resize`, `row-resize`, `zoom-in`, `zoom-out`)
- **Windows Desktop Cursor Engine (`Launch_PK_GlitchX.bat` / `pk_glitchx_app.py`)**:
  - Instant live Windows cursor theme switching, `.ani` speed control, and one-click Windows Default restore
- **PK GlitchX Browser Extension (`PK_Glitch_Extension/`)**:
  - Forces all 26 web `.cur` states across websites (including `grab`, `grabbing`, `zoom-in`, `zoom-out`, `col-resize`, `row-resize`, `cell`, `alias`, `copy`)
  - Live frame-cycling animations in Brave/Chrome/Edge (`wait`, `progress`, `crosshair`, `zoom-in`, `zoom-out`, `cell`, `grabbing`, `alias`)
  - Cyberpunk HUD popup with **Master Override**, **Live Animations**, **Color Theme** (`Crimson` / `Blue` / `Inferno`), **Override Scope** (`All Cursors` vs `Web Extras Only`), **Animation Speed** (`0.5x`–`2.0x`), **Hover Preview Pad**, and per-site **Pause / Resume**
- **Python Builders**: `build_full_cyber_cursors.py` (Crimson base) and `build_inferno_cursors.py` (Solar Inferno theme, zero external dependencies)

---

## Complete 28-Cursor Reference

### Core 17 Windows System Cursors
| # | File | State | Hotspot | Format |
|---|---|---|---|---|
| 1 | `normal.cur` | Normal Select | `0, 0` | Static `.cur` |
| 2 | `link.cur` | Link Select | `10, 0` | Static `.cur` |
| 3 | `text.cur` | Text Select | `15, 15` | Static `.cur` |
| 4 | `busy.ani` | Busy | `16, 16` | Animated `.ani` (12 frames) |
| 5 | `working.ani` | Working in Background | `0, 0` | Animated `.ani` (12 frames) |
| 6 | `precision.cur` | Precision Select | `16, 16` | Static `.cur` |
| 7 | `unavailable.cur` | Unavailable | `16, 16` | Static `.cur` |
| 8 | `help.cur` | Help Select | `0, 0` | Static `.cur` |
| 9 | `handwriting.cur` | Handwriting | `0, 31` | Static `.cur` |
| 10 | `alternate.cur` | Alternate Select | `16, 0` | Static `.cur` |
| 11 | `location.cur` | Location Select | `16, 31` | Static `.cur` |
| 12 | `person.cur` | Person Select | `16, 16` | Static `.cur` |
| 13 | `resize_ns.cur` | Vertical Resize | `16, 16` | Static `.cur` |
| 14 | `resize_ew.cur` | Horizontal Resize | `16, 16` | Static `.cur` |
| 15 | `resize_nwse.cur` | Diagonal Resize 1 (`\`) | `16, 16` | Static `.cur` |
| 16 | `resize_nesw.cur` | Diagonal Resize 2 (`/`) | `16, 16` | Static `.cur` |
| 17 | `move.cur` | Move | `16, 16` | Static `.cur` |

### Extra 11 Web & App Cursors
| # | File | CSS `cursor` | Hotspot | Format |
|---|---|---|---|---|
| 18 | `alias.cur` | `alias` | `0, 0` | `.cur` (+ animated in extension) |
| 19 | `copy.cur` | `copy` | `0, 0` | `.cur` |
| 20 | `no-drop.cur` | `no-drop` | `0, 0` | `.cur` |
| 21 | `cell.cur` | `cell` | `16, 16` | `.cur` (+ animated in extension) |
| 22 | `grab.cur` | `grab` | `16, 16` | `.cur` |
| 23 | `grabbing.cur` | `grabbing` | `16, 16` | `.cur` (+ animated in extension) |
| 24 | `all-scroll.cur` | `all-scroll` | `16, 16` | `.cur` |
| 25 | `col-resize.cur` | `col-resize` | `16, 16` | `.cur` |
| 26 | `row-resize.cur` | `row-resize` | `16, 16` | `.cur` |
| 27 | `zoom-in.cur` | `zoom-in` | `13, 13` | `.cur` (+ animated in extension) |
| 28 | `zoom-out.cur` | `zoom-out` | `13, 13` | `.cur` (+ animated in extension) |

---

## Installation

### 1. Windows 11 (System-Wide)
- **Quick App (Recommended):** Run `Launch_PK_GlitchX.bat` (or `python pk_glitchx_app.py`), pick **Crimson**, **Blue**, or **Inferno**, adjust animation speed, and click **APPLY TO WINDOWS**.
- **Manual `.inf` Install:**
  1. Open `PK_Glitch_Cursors/`, `PK_Glitch_Cursors_Blue/`, or `PK_Glitch_Cursors_Inferno/` in File Explorer.
  2. Right-click `Install.inf` -> **Show more options** -> **Install**.
  3. Press `Win + R`, run `main.cpl`, open the **Pointers** tab, select the installed scheme, and click **Apply**.

> **Note:** Make sure **Settings -> Accessibility -> Mouse pointer and touch** is set to the default **White** style so Windows doesn't override custom `.cur`/`.ani` packs.

### 2. Brave / Chrome / Edge (Web + Extra 11 Cursors)
1. Open `brave://extensions` (or `chrome://extensions` / `edge://extensions`).
2. Turn **Developer mode** ON (top-right).
3. Click **Load unpacked** and select the `PK_Glitch_Extension/` folder.
4. Pin **PK GlitchX** to your toolbar to control animations, speed, override scope, or pause per site.

### 3. Web / CSS Drop-In
Include `PK_Glitch_Cursors/pk-glitch-cursors.css` in any web project or open `test_cursors.html` locally to hover-test all 28 cursors.

---

## Building from Source
Base Crimson pack requires Python 3 and `Pillow`:
```bash
pip install pillow
python build_full_cyber_cursors.py
```
Existing `.cur`/`.ani` files in `PK_Glitch_Cursors/` are preserved by default; pass `--force` to regenerate all files (never modifies `pointer.png`).

Regenerate the **Solar Inferno** pack (zero external dependencies):
```bash
python build_inferno_cursors.py
```

---

## License
[MIT](./LICENSE)

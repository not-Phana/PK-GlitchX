# PK GlitchX

![PK GlitchX Cursor Pack Preview](./preview.png)
![PK GlitchX Cyber Blue Preview](./preview_blue.png)
![PK GlitchX Solar Inferno Preview](./preview_inferno.png)
![PK GlitchX Skyfall Preview](./preview_sky.png)

**PK GlitchX** is an open-source, cyber-glitch custom cursor suite (**28 cursors** across **Crimson**, **Cyber Blue**, **Solar Inferno**, and **Skyfall** themes) for **Windows 11** and **Chromium browsers** (Brave, Chrome, Edge), complete with a native WPF Mainframe HUD app, a live browser extension (`v1.6.0`), and an interactive HTML cursor playground.

---

## What's Inside

- **4 Color Themes (`28` cursors each)**:
  - **Crimson** (`PK_Glitch_Cursors/`): Cyber Crimson `#FF003C` + Magenta `#EE12E0` + Cyan `#00F0FF`
  - **Cyber Blue** (`PK_Glitch_Cursors_Blue/`): Electric Blue `#008CFF` + Violet `#6E1AFF` + Ice Cyan `#58F8FF`
  - **Solar Inferno** (`PK_Glitch_Cursors_Inferno/`): Flame Orange `#FF6A00` + Ember Red `#FF2200` + Solar Gold `#FFD84D`
  - **Skyfall** (`PK_Glitch_Cursors_Sky/`): Twilight Indigo `#4B74E8` + Soft Gold `#FFE17D` + Magenta Edge
- **17 Windows 11 System Cursors** (`32x32` `.cur` + 12-frame RIFF/ACON `.ani` loops)
- **11 Web & App State Cursors** (`alias`, `copy`, `no-drop`, `cell`, `grab`, `grabbing`, `all-scroll`, `col-resize`, `row-resize`, `zoom-in`, `zoom-out`)
- **Native Windows Desktop Mainframe (`Launch_PK_GlitchX.bat` / `PKGlitchX.exe` / `pk_glitchx_ui.cs`)**:
  - Chamfered CAPRI-style WPF Mainframe HUD with startup unfold, cyan scanline sweep, perimeter rim trace, and live HUD color morphing per theme
  - 4 tabs (`HOME`, `CURSORS` live hover preview, `MOTION`, `SYSTEM`), keyboard shortcuts (`Q`/`E` tabs, `F` apply, `Esc` minimize), `.ani` speed retiming (`0.5x`-`2.0x`), and one-click Windows Default restore (`pk_glitchx_app.py` also included)
- **PK GlitchX Browser Extension (`PK_Glitch_Extension/`, `v1.6.0`)**:
  - Forces web `.cur` states across websites, including `-webkit-grab`, `-webkit-grabbing`, `-webkit-zoom-in`, `-webkit-zoom-out`, and full-surface drag-lock switching (`grab` -> `grabbing`)
  - Live frame-cycling animations in Brave/Chrome/Edge (`wait`, `progress`, `crosshair`, `zoom-in`, `zoom-out`, `cell`, `grabbing`, `alias`)
  - Theme-morphing Mainframe HUD popup (`popup.html` / `popup.js`) with **Master Override**, **Live Animations**, **4 Themes**, **Override Scope** (`All Cursors` vs `Web Extras Only`), **Animation Speed** (`0.5x`-`2.0x`), **Live Preview**, and per-site **Pause / Resume**
- **Interactive Browser Playground (`test_cursors.html`)**:
  - Mainframe HUD web playground featuring all 4 themes with live palette morphing, boot scanlines, filter tabs (`ALL [28]`, `WINDOWS [17]`, `WEB CSS [11]`, `ANIMATED [2]`), 12-frame `.ani` previews, click-to-copy CSS rules, and interactive `LINK`, `IBEAM`, `GRAB`/`GRABBING`, and `ZOOM-IN`/`ZOOM-OUT` test pads
- **Python Builders**: `build_full_cyber_cursors.py` (Crimson base), `build_inferno_cursors.py` (Solar Inferno, zero external dependencies), and `build_sky_cursors.py` (Skyfall, zero external dependencies)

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
> Windows 11 Registry only exposes the 17 slots above at the OS level. These 11 cursors apply inside Chromium browsers via `PK_Glitch_Extension/` or CSS (`pk-glitch-cursors.css`).

| # | File | CSS `cursor` | Hotspot | Format |
|---|---|---|---|---|
| 18 | `alias.cur` | `alias` | `0, 0` | `.cur` (+ animated in extension) |
| 19 | `copy.cur` | `copy` | `0, 0` | `.cur` |
| 20 | `no-drop.cur` | `no-drop` | `0, 0` | `.cur` |
| 21 | `cell.cur` | `cell` | `16, 16` | `.cur` (+ animated in extension) |
| 22 | `grab.cur` | `grab` / `-webkit-grab` | `16, 16` | `.cur` |
| 23 | `grabbing.cur` | `grabbing` / `-webkit-grabbing` | `16, 16` | `.cur` (+ animated in extension) |
| 24 | `all-scroll.cur` | `all-scroll` | `16, 16` | `.cur` |
| 25 | `col-resize.cur` | `col-resize` | `16, 16` | `.cur` |
| 26 | `row-resize.cur` | `row-resize` | `16, 16` | `.cur` |
| 27 | `zoom-in.cur` | `zoom-in` / `-webkit-zoom-in` | `13, 13` | `.cur` (+ animated in extension) |
| 28 | `zoom-out.cur` | `zoom-out` / `-webkit-zoom-out` | `13, 13` | `.cur` (+ animated in extension) |

---

## Installation

### 1. Windows 11 (System-Wide)
- **Quick App (Recommended):** Double-click `Launch_PK_GlitchX.bat` (runs `PKGlitchX.exe`, or compiles `pk_glitchx_ui.cs` automatically if missing), pick **Crimson**, **Blue**, **Inferno**, or **Skyfall**, set animation speed, and press **APPLY [F]**.
- **Manual `.inf` Install:**
  1. Open `PK_Glitch_Cursors/`, `PK_Glitch_Cursors_Blue/`, `PK_Glitch_Cursors_Inferno/`, or `PK_Glitch_Cursors_Sky/` in File Explorer.
  2. Right-click `Install.inf` -> **Show more options** -> **Install**.
  3. Press `Win + R`, run `main.cpl`, open the **Pointers** tab, select the installed scheme, and click **Apply**.

> **Note:** Keep **Settings -> Accessibility -> Mouse pointer and touch** set to the default **White** style so Windows does not override custom `.cur`/`.ani` packs.

### 2. Brave / Chrome / Edge (Web + Extra 11 Cursors)
1. Open `brave://extensions` (or `chrome://extensions` / `edge://extensions`).
2. Turn **Developer mode** ON (top-right).
3. Click **Load unpacked** and select the `PK_Glitch_Extension/` folder.
4. *(Optional)* Enable **Allow access to file URLs** on the extension card if you want extension overrides on local `file://` pages.
5. Pin **PK GlitchX** to your toolbar to switch themes, animation speed, override scope, or pause per site.

### 3. Web / CSS Drop-In & Playground
Include `PK_Glitch_Cursors/pk-glitch-cursors.css` (or the Blue/Inferno/Sky equivalent) in any web project, or open `test_cursors.html` directly in your browser to test all 28 cursors across all 4 themes.

---

## Building from Source

Base Crimson pack requires Python 3 and `Pillow`:
```bash
pip install pillow
python build_full_cyber_cursors.py
```
Existing `.cur`/`.ani` files in `PK_Glitch_Cursors/` are preserved by default; pass `--force` to regenerate all files.

Regenerate **Solar Inferno** or **Skyfall** packs (zero external dependencies):
```bash
python build_inferno_cursors.py
python build_sky_cursors.py
```

Compile the native Windows 11 WPF controller (`PKGlitchX.exe`) using the .NET Framework C# compiler:
```bat
Launch_PK_GlitchX.bat
```

---

## License
[MIT](./LICENSE)

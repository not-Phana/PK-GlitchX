"""
PK GlitchX - Windows 11 Desktop Cursor Controller

Serves the frameless Cyberpunk HTML5 HUD over localhost and launches an
isolated borderless Chromium --app window (Brave / Edge / Chrome) with Win32
native drag, minimize, close, and Windows cursor registry control.
"""

import ctypes
from ctypes import wintypes
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import mimetypes
import os
import shutil
import struct
import subprocess
import threading
import time
import webbrowser
import winreg

APP_DIR = os.path.dirname(os.path.abspath(__file__))
PACK_CRIMSON = os.path.join(APP_DIR, "PK_Glitch_Cursors")
PACK_BLUE = os.path.join(APP_DIR, "PK_Glitch_Cursors_Blue")
PACK_INFERNO = os.path.join(APP_DIR, "PK_Glitch_Cursors_Inferno")
PACK_SKY = os.path.join(APP_DIR, "PK_Glitch_Cursors_Sky")
PACK_DIRS = {
    "crimson": PACK_CRIMSON,
    "blue": PACK_BLUE,
    "inferno": PACK_INFERNO,
    "sky": PACK_SKY,
}
EXT_DIR = os.path.join(APP_DIR, "PK_Glitch_Extension")
UI_HTML = os.path.join(APP_DIR, "desktop_ui.html")
ACTIVE_DIR = os.path.join(os.environ.get("LOCALAPPDATA", APP_DIR), "PK_Glitch_Cursors_Active")
SETTINGS_PATH = os.path.join(ACTIVE_DIR, "settings.json")
APP_PROFILE_DIR = os.path.join(ACTIVE_DIR, "app_profile")

SPI_SETCURSORS = 0x0057
SPIF_SENDCHANGE = 0x0002

GWL_STYLE = -16
WS_CAPTION = 0x00C00000
WS_THICKFRAME = 0x00040000
SWP_NOZORDER = 0x0004
SWP_FRAMECHANGED = 0x0020
WM_NCLBUTTONDOWN = 0x00A1
HTCAPTION = 2
WM_CLOSE = 0x0010
SW_MINIMIZE = 6

APP_HWND = None
SERVER_REF = None
INITIAL_FIT_DONE = False

WINDOWS_SLOTS = [
    ("Arrow", "normal.cur"),
    ("Help", "help.cur"),
    ("AppStarting", "working.ani"),
    ("Wait", "busy.ani"),
    ("Crosshair", "precision.cur"),
    ("IBeam", "text.cur"),
    ("NWPen", "handwriting.cur"),
    ("No", "unavailable.cur"),
    ("SizeNS", "resize_ns.cur"),
    ("SizeWE", "resize_ew.cur"),
    ("SizeNWSE", "resize_nwse.cur"),
    ("SizeNESW", "resize_nesw.cur"),
    ("SizeAll", "move.cur"),
    ("UpArrow", "alternate.cur"),
    ("Hand", "link.cur"),
    ("Pin", "location.cur"),
    ("Person", "person.cur"),
]

WINDOWS_DEFAULTS = {
    "Arrow": r"%SystemRoot%\cursors\aero_arrow.cur",
    "Help": r"%SystemRoot%\cursors\aero_helpsel.cur",
    "AppStarting": r"%SystemRoot%\cursors\aero_working.ani",
    "Wait": r"%SystemRoot%\cursors\aero_busy.ani",
    "Crosshair": "",
    "IBeam": "",
    "NWPen": r"%SystemRoot%\cursors\aero_pen.cur",
    "No": r"%SystemRoot%\cursors\aero_unavail.cur",
    "SizeNS": r"%SystemRoot%\cursors\aero_ns.cur",
    "SizeWE": r"%SystemRoot%\cursors\aero_ew.cur",
    "SizeNWSE": r"%SystemRoot%\cursors\aero_nwse.cur",
    "SizeNESW": r"%SystemRoot%\cursors\aero_nesw.cur",
    "SizeAll": r"%SystemRoot%\cursors\aero_move.cur",
    "UpArrow": r"%SystemRoot%\cursors\aero_up.cur",
    "Hand": r"%SystemRoot%\cursors\aero_link.cur",
    "Pin": r"%SystemRoot%\cursors\aero_pin.cur",
    "Person": r"%SystemRoot%\cursors\aero_person.cur",
}


def _decode_ani_blobs_and_rates(path):
    with open(path, "rb") as fh:
        data = fh.read()
    pos = 12
    cur_blobs = []
    rates = []
    while pos < len(data):
        cid, csz = struct.unpack_from("<4sI", data, pos)
        payload = data[pos + 8: pos + 8 + csz]
        if cid == b"rate":
            count = len(payload) // 4
            rates = list(struct.unpack(f"<{count}I", payload))
        elif cid == b"LIST" and payload[:4] == b"fram":
            fp = 4
            while fp < len(payload):
                icid, isz = struct.unpack_from("<4sI", payload, fp)
                if icid == b"icon":
                    cur_blobs.append(payload[fp + 8: fp + 8 + isz])
                fp += 8 + isz + (isz % 2)
        pos += 8 + csz + (csz % 2)
    return cur_blobs, (rates or [4] * len(cur_blobs))


def _riff_chunk(cid, payload):
    pad = b"\x00" if (len(payload) % 2 == 1) else b""
    return struct.pack("<4sI", cid, len(payload)) + payload + pad


def write_retimed_ani(src_ani, dst_ani, animations=True, speed=1.0):
    cur_blobs, rates = _decode_ani_blobs_and_rates(src_ani)
    if not animations:
        cur_blobs = [cur_blobs[0]]
        new_rates = [60]
    else:
        new_rates = [max(1, int(round(r / max(0.25, speed)))) for r in rates]

    n = len(cur_blobs)
    icon_chunks = b"".join(_riff_chunk(b"icon", cb) for cb in cur_blobs)
    fram_list = _riff_chunk(b"LIST", b"fram" + icon_chunks)
    anih = _riff_chunk(b"anih", struct.pack("<9I", 36, n, n, 0, 0, 0, 0, new_rates[0], 0x0003))
    rate = _riff_chunk(b"rate", struct.pack(f"<{n}I", *new_rates))
    seq = _riff_chunk(b"seq ", struct.pack(f"<{n}I", *range(n)))
    body = b"ACON" + anih + rate + seq + fram_list
    with open(dst_ani, "wb") as fh:
        fh.write(struct.pack("<4sI", b"RIFF", len(body)) + body)


def load_settings():
    defaults = {"theme": "crimson", "animations": True, "speed": 1.0, "active": True}
    try:
        with open(SETTINGS_PATH, "r", encoding="utf-8") as fh:
            defaults.update(json.load(fh))
    except Exception:
        pass
    return defaults


def save_settings(cfg):
    os.makedirs(ACTIVE_DIR, exist_ok=True)
    with open(SETTINGS_PATH, "w", encoding="utf-8") as fh:
        json.dump(cfg, fh, indent=2)


def apply_windows_cursors(theme_key="crimson", animations=True, speed=1.0):
    theme_key = theme_key if theme_key in PACK_DIRS else "crimson"
    src_dir = PACK_DIRS[theme_key]
    if not os.path.isdir(src_dir):
        raise FileNotFoundError(f"Pack folder missing: {src_dir}")

    os.makedirs(ACTIVE_DIR, exist_ok=True)
    for _, fname in WINDOWS_SLOTS:
        src = os.path.join(src_dir, fname)
        dst = os.path.join(ACTIVE_DIR, fname)
        if fname.endswith(".ani"):
            write_retimed_ani(src, dst, animations=animations, speed=speed)
        else:
            shutil.copy2(src, dst)

    scheme_name = "PK GlitchX"
    scheme_paths = []
    with winreg.CreateKey(winreg.HKEY_CURRENT_USER, r"Control Panel\Cursors") as key:
        winreg.SetValueEx(key, "", 0, winreg.REG_SZ, scheme_name)
        winreg.SetValueEx(key, "Scheme Source", 0, winreg.REG_DWORD, 1)
        for slot_name, fname in WINDOWS_SLOTS:
            full_path = os.path.join(ACTIVE_DIR, fname)
            reg_type = winreg.REG_EXPAND_SZ if slot_name in ("Pin", "Person") else winreg.REG_SZ
            winreg.SetValueEx(key, slot_name, 0, reg_type, full_path)
            scheme_paths.append(full_path)

    with winreg.CreateKey(winreg.HKEY_CURRENT_USER, r"Control Panel\Cursors\Schemes") as skey:
        winreg.SetValueEx(skey, scheme_name, 0, winreg.REG_SZ, ",".join(scheme_paths))

    save_settings({"theme": theme_key, "animations": animations, "speed": speed, "active": True})
    return bool(ctypes.windll.user32.SystemParametersInfoW(SPI_SETCURSORS, 0, None, SPIF_SENDCHANGE))


def restore_windows_defaults():
    with winreg.CreateKey(winreg.HKEY_CURRENT_USER, r"Control Panel\Cursors") as key:
        winreg.SetValueEx(key, "", 0, winreg.REG_SZ, "Windows Default")
        winreg.SetValueEx(key, "Scheme Source", 0, winreg.REG_DWORD, 2)
        for slot_name, val in WINDOWS_DEFAULTS.items():
            if val:
                reg_type = winreg.REG_EXPAND_SZ if "%SystemRoot%" in val else winreg.REG_SZ
                winreg.SetValueEx(key, slot_name, 0, reg_type, val)
            else:
                try:
                    winreg.DeleteValue(key, slot_name)
                except FileNotFoundError:
                    pass

    cfg = load_settings()
    cfg["active"] = False
    save_settings(cfg)
    return bool(ctypes.windll.user32.SystemParametersInfoW(SPI_SETCURSORS, 0, None, SPIF_SENDCHANGE))


class GlitchXHandler(BaseHTTPRequestHandler):
    """Local HTTP handler serving the frameless HUD and Windows cursor API."""

    def log_message(self, fmt, *args):
        return

    def _send_json(self, obj, code=200):
        body = json.dumps(obj).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _send_file(self, path):
        if not os.path.isfile(path):
            self.send_error(404)
            return
        ctype, _ = mimetypes.guess_type(path)
        if path.endswith(".cur"):
            ctype = "image/x-icon"
        data = open(path, "rb").read()
        self.send_response(200)
        self.send_header("Content-Type", ctype or "application/octet-stream")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        if self.path == "/" or self.path == "/index.html":
            self._send_file(UI_HTML)
        elif self.path == "/api/state":
            self._send_json(load_settings())
        elif self.path == "/api/winpos":
            u32 = ctypes.windll.user32
            if not APP_HWND:
                _find_app_hwnd()
            wr = wintypes.RECT()
            if APP_HWND:
                u32.GetWindowRect(APP_HWND, ctypes.byref(wr))
            self._send_json({"x": wr.left, "y": wr.top})
        elif self.path.startswith("/icons/"):
            rel = os.path.normpath(self.path[len("/icons/"):]).lstrip("\\/")
            if ".." in rel:
                self.send_error(403)
                return
            self._send_file(os.path.join(EXT_DIR, "icons", rel))
        elif self.path.startswith("/assets/"):
            rel = os.path.normpath(self.path[len("/assets/"):]).lstrip("\\/")
            if ".." in rel:
                self.send_error(403)
                return
            self._send_file(os.path.join(EXT_DIR, rel))
        else:
            self.send_error(404)

    def do_POST(self):
        length = int(self.headers.get("Content-Length", 0))
        raw = self.rfile.read(length) if length > 0 else b"{}"
        try:
            body = json.loads(raw.decode("utf-8") or "{}")
        except Exception:
            body = {}

        if self.path == "/api/apply":
            try:
                ok = apply_windows_cursors(
                    theme_key=body.get("theme", "crimson"),
                    animations=bool(body.get("animations", True)),
                    speed=float(body.get("speed", 1.0)),
                )
                self._send_json({"ok": ok})
            except Exception as exc:
                self._send_json({"ok": False, "error": str(exc)}, code=500)
        elif self.path == "/api/restore":
            try:
                ok = restore_windows_defaults()
                self._send_json({"ok": ok})
            except Exception as exc:
                self._send_json({"ok": False, "error": str(exc)}, code=500)
        elif self.path == "/api/fit":
            _apply_chamfer_region(
                inner_w=int(body.get("innerW", 0)),
                inner_h=int(body.get("innerH", 0)),
                dpr=float(body.get("dpr", 1.0)),
            )
            self._send_json({"ok": True})
        elif self.path == "/api/move":
            if not APP_HWND:
                _find_app_hwnd()
            if APP_HWND:
                x = int(body.get("x", 0))
                y = int(body.get("y", 0))
                ctypes.windll.user32.SetWindowPos(APP_HWND, 0, x, y, 0, 0, 0x0001 | SWP_NOZORDER)
            self._send_json({"ok": True})
        elif self.path == "/api/drag":
            if APP_HWND:
                u32 = ctypes.windll.user32
                u32.ReleaseCapture()
                u32.PostMessageW(APP_HWND, WM_NCLBUTTONDOWN, HTCAPTION, 0)
            self._send_json({"ok": True})
        elif self.path == "/api/minimize":
            if APP_HWND:
                ctypes.windll.user32.ShowWindow(APP_HWND, SW_MINIMIZE)
            self._send_json({"ok": True})
        elif self.path == "/api/quit":
            self._send_json({"ok": True})
            if APP_HWND:
                ctypes.windll.user32.PostMessageW(APP_HWND, WM_CLOSE, 0, 0)
            if SERVER_REF:
                threading.Thread(target=SERVER_REF.shutdown, daemon=True).start()
        else:
            self.send_error(404)


def _apply_chamfer_region(inner_w=0, inner_h=0, dpr=1.0):
    """Clip Chromium's internal titlebar and apply CAPRI-style chamfered window corners."""
    global APP_HWND
    u32 = ctypes.windll.user32
    gdi32 = ctypes.windll.gdi32

    if not APP_HWND:
        _find_app_hwnd()
    hwnd = APP_HWND
    if not hwnd:
        return

    wr = wintypes.RECT()
    cr = wintypes.RECT()
    u32.GetWindowRect(hwnd, ctypes.byref(wr))
    u32.GetClientRect(hwnd, ctypes.byref(cr))
    win_w = wr.right - wr.left
    win_h = wr.bottom - wr.top
    cli_w = cr.right - cr.left
    cli_h = cr.bottom - cr.top

    # Window border offset between WindowRect and ClientRect
    side_pad = max(0, (win_w - cli_w) // 2)
    bot_pad = max(0, win_h - cli_h)

    iw = int(round(inner_w * dpr)) if inner_w > 0 else cli_w
    ih = int(round(inner_h * dpr)) if inner_h > 0 else cli_h
    top_chrome = max(0, cli_h - ih)

    x0 = side_pad
    y0 = top_chrome
    x1 = x0 + cli_w
    y1 = y0 + ih
    chamfer = int(round(14 * dpr))

    pts = (wintypes.POINT * 6)(
        wintypes.POINT(x0, y0),
        wintypes.POINT(x1 - chamfer, y0),
        wintypes.POINT(x1, y0 + chamfer),
        wintypes.POINT(x1, y1 - chamfer),
        wintypes.POINT(x1 - chamfer, y1),
        wintypes.POINT(x0, y1),
    )
    hrgn = gdi32.CreatePolygonRgn(pts, 6, 1)
    u32.SetWindowRgn(hwnd, hrgn, True)


def _find_app_hwnd():
    """Locate our spawned Chromium --app window handle."""
    global APP_HWND
    u32 = ctypes.windll.user32
    wnd_proc = ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)
    buf = ctypes.create_unicode_buffer(256)
    found = []

    def cb(hwnd, _lp):
        if u32.IsWindowVisible(hwnd):
            u32.GetWindowTextW(hwnd, buf, 256)
            if "PK GlitchX // HUD" in buf.value:
                found.append(hwnd)
                return False
        return True

    u32.EnumWindows(wnd_proc(cb), 0)
    if found:
        APP_HWND = found[0]
    return APP_HWND


def _strip_titlebar_when_ready():
    """Find our spawned Chromium --app window, center it, and hide OS chrome."""
    u32 = ctypes.windll.user32
    for _ in range(45):
        hwnd = _find_app_hwnd()
        if hwnd:
            style = u32.GetWindowLongW(hwnd, GWL_STYLE)
            u32.SetWindowLongW(hwnd, GWL_STYLE, style & ~(WS_CAPTION | WS_THICKFRAME))
            sw = u32.GetSystemMetrics(0)
            sh = u32.GetSystemMetrics(1)
            w, h = 424, 575
            x = max(0, (sw - w) // 2)
            y = max(0, (sh - h) // 2)
            u32.SetWindowPos(hwnd, 0, x, y, w, h, SWP_FRAMECHANGED | SWP_NOZORDER)
            return
        time.sleep(0.12)


def _find_chromium_app_browser():
    candidates = [
        os.path.join(os.environ.get("ProgramFiles", r"C:\Program Files"), "BraveSoftware", "Brave-Browser", "Application", "brave.exe"),
        os.path.join(os.environ.get("LOCALAPPDATA", ""), "BraveSoftware", "Brave-Browser", "Application", "brave.exe"),
        os.path.join(os.environ.get("ProgramFiles(x86)", r"C:\Program Files (x86)"), "Microsoft", "Edge", "Application", "msedge.exe"),
        os.path.join(os.environ.get("ProgramFiles", r"C:\Program Files"), "Microsoft", "Edge", "Application", "msedge.exe"),
        os.path.join(os.environ.get("ProgramFiles", r"C:\Program Files"), "Google", "Chrome", "Application", "chrome.exe"),
    ]
    for path in candidates:
        if path and os.path.isfile(path):
            return path
    return None


def _ensure_native_exe():
    """Compile pk_glitchx_ui.cs into PKGlitchX.exe if missing or outdated."""
    cs_path = os.path.join(APP_DIR, "pk_glitchx_ui.cs")
    exe_path = os.path.join(APP_DIR, "PKGlitchX.exe")
    if os.path.isfile(exe_path) and os.path.isfile(cs_path):
        if os.path.getmtime(exe_path) >= os.path.getmtime(cs_path):
            return exe_path
    fx = r"C:\Windows\Microsoft.NET\Framework64\v4.0.30319"
    csc = os.path.join(fx, "csc.exe")
    if os.path.isfile(csc) and os.path.isfile(cs_path):
        refs = [
            f"/r:{os.path.join(fx, 'WPF', 'PresentationFramework.dll')}",
            f"/r:{os.path.join(fx, 'WPF', 'PresentationCore.dll')}",
            f"/r:{os.path.join(fx, 'WPF', 'WindowsBase.dll')}",
            f"/r:{os.path.join(fx, 'System.Xaml.dll')}",
            f"/r:{os.path.join(fx, 'System.Web.Extensions.dll')}",
            f"/r:{os.path.join(fx, 'System.Drawing.dll')}",
            f"/r:{os.path.join(fx, 'System.Windows.Forms.dll')}",
        ]
        subprocess.check_call([csc, "/nologo", "/target:winexe", "/optimize+", f"/out:{exe_path}", *refs, cs_path], cwd=APP_DIR)
        return exe_path
    return None


def main():
    import sys
    if "--legacy-http" not in sys.argv:
        exe_path = _ensure_native_exe()
        if exe_path and os.path.isfile(exe_path):
            subprocess.Popen([exe_path], cwd=APP_DIR)
            return

    global SERVER_REF
    server = ThreadingHTTPServer(("127.0.0.1", 0), GlitchXHandler)
    SERVER_REF = server
    port = server.server_address[1]
    url = f"http://127.0.0.1:{port}/"

    t = threading.Thread(target=server.serve_forever, daemon=True)
    t.start()

    browser = _find_chromium_app_browser()
    if browser:
        os.makedirs(APP_PROFILE_DIR, exist_ok=True)
        proc = subprocess.Popen([
            browser,
            f"--app={url}",
            f"--user-data-dir={APP_PROFILE_DIR}",
            "--window-size=424,575",
            "--disable-extensions",
            "--no-first-run",
        ])
        threading.Thread(target=_strip_titlebar_when_ready, daemon=True).start()
        proc.wait()
        server.shutdown()
    else:
        webbrowser.open(url)
        t.join()


if __name__ == "__main__":
    main()

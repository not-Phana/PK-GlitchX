"""
PK GlitchX - Windows 11 Desktop Cursor Controller

Serves the Cyberpunk HTML5 HUD over localhost and launches an isolated
frameless Chromium app window (Brave / Edge / Chrome --app) backed by winreg
and SystemParametersInfoW(SPI_SETCURSORS).
"""

import ctypes
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import mimetypes
import os
import shutil
import struct
import subprocess
import threading
import webbrowser
import winreg

APP_DIR = os.path.dirname(os.path.abspath(__file__))
PACK_CRIMSON = os.path.join(APP_DIR, "PK_Glitch_Cursors")
PACK_BLUE = os.path.join(APP_DIR, "PK_Glitch_Cursors_Blue")
PACK_INFERNO = os.path.join(APP_DIR, "PK_Glitch_Cursors_Inferno")
PACK_DIRS = {
    "crimson": PACK_CRIMSON,
    "blue": PACK_BLUE,
    "inferno": PACK_INFERNO,
}
EXT_DIR = os.path.join(APP_DIR, "PK_Glitch_Extension")
UI_HTML = os.path.join(APP_DIR, "desktop_ui.html")
ACTIVE_DIR = os.path.join(os.environ.get("LOCALAPPDATA", APP_DIR), "PK_Glitch_Cursors_Active")
SETTINGS_PATH = os.path.join(ACTIVE_DIR, "settings.json")
APP_PROFILE_DIR = os.path.join(ACTIVE_DIR, "app_profile")

SPI_SETCURSORS = 0x0057
SPIF_SENDCHANGE = 0x0002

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
    """Local HTTP handler serving the HTML5 HUD and Windows cursor API."""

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
        else:
            self.send_error(404)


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


def main():
    server = ThreadingHTTPServer(("127.0.0.1", 0), GlitchXHandler)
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
            "--window-size=380,585",
            "--disable-extensions",
            "--no-first-run",
        ])
        proc.wait()
        server.shutdown()
    else:
        webbrowser.open(url)
        t.join()


if __name__ == "__main__":
    main()

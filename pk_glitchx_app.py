"""
PK GlitchX - Windows 11 Desktop Cursor Controller

Cyberpunk HUD desktop application matching the PK GlitchX browser extension.
Allows switching between Crimson and Cyber Blue themes, toggling Windows .ani
animations, adjusting animation speed (0.5x - 2.0x), and restoring defaults.
"""

import ctypes
import json
import os
import shutil
import struct
import tkinter as tk
from tkinter import messagebox
import winreg
from PIL import Image, ImageTk

APP_DIR = os.path.dirname(os.path.abspath(__file__))
PACK_CRIMSON = os.path.join(APP_DIR, "PK_Glitch_Cursors")
PACK_BLUE = os.path.join(APP_DIR, "PK_Glitch_Cursors_Blue")
ICON_PATH = os.path.join(APP_DIR, "PK_Glitch_Extension", "icons", "icon48.png")
ACTIVE_DIR = os.path.join(os.environ.get("LOCALAPPDATA", APP_DIR), "PK_Glitch_Cursors_Active")
SETTINGS_PATH = os.path.join(ACTIVE_DIR, "settings.json")

SPI_SETCURSORS = 0x0057
SPIF_SENDCHANGE = 0x0002

# 17 official Windows cursor registry mappings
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

THEMES = {
    "crimson": {
        "name": "Crimson",
        "pack_dir": PACK_CRIMSON,
        "primary": "#ff003c",
        "secondary": "#00f0ff",
        "card_bg": "#10111a",
        "bg": "#07080d",
    },
    "blue": {
        "name": "Cyber Blue",
        "pack_dir": PACK_BLUE,
        "primary": "#008cff",
        "secondary": "#58f8ff",
        "card_bg": "#0e121e",
        "bg": "#06080f",
    },
}


def decode_cur_rgba(blob):
    """Decode a 32bpp .cur byte buffer into a Pillow RGBA Image."""
    w = blob[6] or 256
    h = blob[7] or 256
    off = struct.unpack_from("<I", blob, 18)[0] + 40
    im = Image.new("RGBA", (w, h))
    px = im.load()
    for yr in range(h):
        y = h - 1 - yr
        for x in range(w):
            i = off + (yr * w + x) * 4
            b, g, r, a = blob[i: i + 4]
            px[x, y] = (r, g, b, a)
    return im


def decode_ani_frames_and_rates(path):
    """Extract frame RGBA images, raw CUR blobs, and jiffy rates from an .ani file."""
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
    frames = [decode_cur_rgba(blob) for blob in cur_blobs]
    if not rates:
        rates = [4] * len(cur_blobs)
    return frames, cur_blobs, rates


def _riff_chunk(cid, payload):
    pad = b"\x00" if (len(payload) % 2 == 1) else b""
    return struct.pack("<4sI", cid, len(payload)) + payload + pad


def write_retimed_ani(src_ani, dst_ani, animations=True, speed=1.0):
    """Write a modified .ani file scaled to speed (or single static frame if animations=False)."""
    _, cur_blobs, rates = decode_ani_frames_and_rates(src_ani)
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


def apply_windows_cursors(theme_key="crimson", animations=True, speed=1.0):
    """Deploy selected theme to LOCALAPPDATA, update HKCU registry, and refresh live."""
    theme = THEMES.get(theme_key, THEMES["crimson"])
    src_dir = theme["pack_dir"]
    if not os.path.isdir(src_dir):
        raise FileNotFoundError(f"Cursor pack folder missing: {src_dir}")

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
    ok = ctypes.windll.user32.SystemParametersInfoW(SPI_SETCURSORS, 0, None, SPIF_SENDCHANGE)
    return bool(ok)


def restore_windows_defaults():
    """Restore standard Windows 11 Aero cursors and refresh live."""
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
    ok = ctypes.windll.user32.SystemParametersInfoW(SPI_SETCURSORS, 0, None, SPIF_SENDCHANGE)
    return bool(ok)


def load_settings():
    defaults = {"theme": "crimson", "animations": True, "speed": 1.0, "active": True}
    try:
        with open(SETTINGS_PATH, "r", encoding="utf-8") as fh:
            data = json.load(fh)
            defaults.update(data)
    except Exception:
        pass
    return defaults


def save_settings(cfg):
    os.makedirs(ACTIVE_DIR, exist_ok=True)
    with open(SETTINGS_PATH, "w", encoding="utf-8") as fh:
        json.dump(cfg, fh, indent=2)


class PKGlitchXApp:
    """Cyberpunk HUD desktop application for PK GlitchX Windows cursors."""

    def __init__(self, root):
        self.root = root
        self.root.title("PK GlitchX")
        self.root.geometry("380x555")
        self.root.resizable(False, False)

        cfg = load_settings()
        self.theme_var = tk.StringVar(value=cfg.get("theme", "crimson"))
        self.anim_var = tk.BooleanVar(value=bool(cfg.get("animations", True)))
        self.speed_var = tk.DoubleVar(value=float(cfg.get("speed", 1.0)))
        self.is_active = bool(cfg.get("active", True))

        self._photo_refs = []
        self._busy_photos = []
        self._busy_idx = 0
        self._anim_job = None

        if os.path.exists(ICON_PATH):
            try:
                ico = ImageTk.PhotoImage(Image.open(ICON_PATH))
                self.root.iconphoto(True, ico)
                self._icon_ref = ico
            except Exception:
                pass

        self._build_ui()
        self._refresh_theme()

    def _build_ui(self):
        self.shell = tk.Frame(self.root, bd=1, relief="solid")
        self.shell.pack(fill="both", expand=True, padx=10, pady=10)

        # Header
        self.hdr = tk.Frame(self.shell)
        self.hdr.pack(fill="x", padx=12, pady=(10, 8))

        if os.path.exists(ICON_PATH):
            logo_img = ImageTk.PhotoImage(Image.open(ICON_PATH).resize((38, 38), Image.Resampling.LANCZOS))
            self._logo_ref = logo_img
            self.logo_lbl = tk.Label(self.hdr, image=logo_img, bd=0)
            self.logo_lbl.pack(side="left", padx=(0, 10))

        title_col = tk.Frame(self.hdr)
        title_col.pack(side="left", fill="x", expand=True)
        self.title_lbl = tk.Label(title_col, text="PK GLITCHX", font=("Segoe UI", 13, "bold"), anchor="w")
        self.title_lbl.pack(fill="x")
        self.sub_lbl = tk.Label(title_col, text="WINDOWS CURSOR ENGINE", font=("Consolas", 8), anchor="w")
        self.sub_lbl.pack(fill="x")

        self.pill_lbl = tk.Label(self.hdr, text="ACTIVE", font=("Consolas", 9, "bold"), padx=10, pady=3, bd=1, relief="solid")
        self.pill_lbl.pack(side="right")

        # Card 1: Color Theme
        self.card_theme = self._make_card("Color Theme")
        theme_row = tk.Frame(self.card_theme)
        theme_row.pack(fill="x", pady=(6, 0))
        self.btn_crimson = tk.Button(
            theme_row, text="Crimson", font=("Segoe UI", 10, "bold"), bd=1, relief="solid",
            cursor="hand2", command=lambda: self._select_theme("crimson")
        )
        self.btn_crimson.pack(side="left", fill="x", expand=True, padx=(0, 4), ipady=4)

        self.btn_blue = tk.Button(
            theme_row, text="Cyber Blue", font=("Segoe UI", 10, "bold"), bd=1, relief="solid",
            cursor="hand2", command=lambda: self._select_theme("blue")
        )
        self.btn_blue.pack(side="left", fill="x", expand=True, padx=(4, 0), ipady=4)

        # Card 2: Animations & Speed
        self.card_anim = self._make_card("Animations & Speed")
        anim_row = tk.Frame(self.card_anim)
        anim_row.pack(fill="x", pady=(4, 6))
        self.anim_sub = tk.Label(anim_row, text="Animate busy & working .ani loops", font=("Segoe UI", 9))
        self.anim_sub.pack(side="left")
        self.anim_chk = tk.Checkbutton(
            anim_row, text="ON", variable=self.anim_var, font=("Consolas", 9, "bold"),
            indicatoron=False, width=6, bd=1, relief="solid", cursor="hand2",
            command=self._on_anim_toggle
        )
        self.anim_chk.pack(side="right")

        sp_hdr = tk.Frame(self.card_anim)
        sp_hdr.pack(fill="x")
        self.sp_title = tk.Label(sp_hdr, text="Speed", font=("Segoe UI", 9, "bold"))
        self.sp_title.pack(side="left")
        self.sp_val_lbl = tk.Label(sp_hdr, text="1.0x", font=("Consolas", 10, "bold"))
        self.sp_val_lbl.pack(side="right")

        self.slider = tk.Scale(
            self.card_anim, from_=0.5, to=2.0, resolution=0.1, orient="horizontal",
            variable=self.speed_var, showvalue=False, highlightthickness=0, bd=0,
            command=self._on_speed_change
        )
        self.slider.pack(fill="x", pady=(4, 6))

        chip_row = tk.Frame(self.card_anim)
        chip_row.pack(fill="x")
        self.speed_chips = {}
        for val in (0.5, 1.0, 1.5, 2.0):
            b = tk.Button(
                chip_row, text=f"{val:.1f}x", font=("Consolas", 9, "bold"), bd=1, relief="solid",
                cursor="hand2", command=lambda v=val: self._set_speed(v)
            )
            b.pack(side="left", fill="x", expand=True, padx=2, ipady=2)
            self.speed_chips[val] = b

        # Card 3: Live Preview Strip
        self.card_prev = self._make_card("Live Preview")
        prev_row = tk.Frame(self.card_prev)
        prev_row.pack(fill="x", pady=(6, 0))
        self.preview_tiles = []
        for lbl_txt in ("ARROW", "LINK", "WAIT", "GRAB", "ZOOM"):
            box = tk.Frame(prev_row, bd=1, relief="solid")
            box.pack(side="left", fill="x", expand=True, padx=2, ipady=4)
            img_lbl = tk.Label(box, bd=0)
            img_lbl.pack(pady=(2, 2))
            txt_lbl = tk.Label(box, text=lbl_txt, font=("Consolas", 8, "bold"))
            txt_lbl.pack()
            self.preview_tiles.append((box, img_lbl, txt_lbl))

        # Action Buttons
        btn_row = tk.Frame(self.shell)
        btn_row.pack(fill="x", padx=12, pady=(8, 4))
        self.apply_btn = tk.Button(
            btn_row, text="APPLY TO WINDOWS", font=("Segoe UI", 10, "bold"),
            bd=1, relief="solid", cursor="hand2", command=self._apply_now
        )
        self.apply_btn.pack(side="left", fill="x", expand=True, padx=(0, 5), ipady=6)

        self.restore_btn = tk.Button(
            btn_row, text="RESTORE DEFAULT", font=("Segoe UI", 9, "bold"),
            bd=1, relief="solid", cursor="hand2", command=self._restore_now
        )
        self.restore_btn.pack(side="right", ipady=6, ipadx=8)

        self.status_lbl = tk.Label(self.shell, text="Ready", font=("Consolas", 8))
        self.status_lbl.pack(pady=(2, 8))

    def _make_card(self, title_text):
        card = tk.Frame(self.shell, bd=1, relief="solid", padx=10, pady=8)
        card.pack(fill="x", padx=12, pady=4)
        lbl = tk.Label(card, text=title_text, font=("Segoe UI", 10, "bold"), anchor="w")
        lbl.pack(fill="x")
        card._title_lbl = lbl
        return card

    def _select_theme(self, key):
        self.theme_var.set(key)
        self._refresh_theme()

    def _on_anim_toggle(self):
        self.anim_chk.config(text="ON" if self.anim_var.get() else "OFF")
        self._start_preview_loop()

    def _on_speed_change(self, _=None):
        val = round(self.speed_var.get(), 1)
        self.sp_val_lbl.config(text=f"{val:.1f}x")
        self._highlight_chips(val)
        self._start_preview_loop()

    def _set_speed(self, val):
        self.speed_var.set(val)
        self._on_speed_change()

    def _highlight_chips(self, cur):
        th = THEMES[self.theme_var.get()]
        for val, btn in self.speed_chips.items():
            active = abs(val - cur) < 0.05
            btn.config(
                bg="#181a28" if active else "#0b0c13",
                fg=th["primary"] if active else "#94a3b8",
                highlightbackground=th["primary"],
            )

    def _refresh_theme(self):
        key = self.theme_var.get()
        th = THEMES[key]
        bg = th["bg"]
        card_bg = th["card_bg"]
        pri = th["primary"]
        sec = th["secondary"]

        self.root.config(bg=bg)
        self.shell.config(bg=bg, highlightbackground=pri)
        self.hdr.config(bg=bg)
        if hasattr(self, "logo_lbl"):
            self.logo_lbl.config(bg=bg)
        self.title_lbl.master.config(bg=bg)
        self.title_lbl.config(bg=bg, fg="#ffffff")
        self.sub_lbl.config(bg=bg, fg="#94a3b8")

        pill_fg = sec if self.is_active else "#ff003c"
        self.pill_lbl.config(bg="#0d1320", fg=pill_fg, text="ACTIVE" if self.is_active else "DEFAULT")

        for card in (self.card_theme, self.card_anim, self.card_prev):
            card.config(bg=card_bg)
            card._title_lbl.config(bg=card_bg, fg="#f8fafc")
            for child in card.winfo_children():
                if isinstance(child, tk.Frame):
                    child.config(bg=card_bg)

        self.btn_crimson.config(
            bg="#260712" if key == "crimson" else "#0d0e16",
            fg="#ff003c" if key == "crimson" else "#94a3b8",
        )
        self.btn_blue.config(
            bg="#081a30" if key == "blue" else "#0d0e16",
            fg="#58f8ff" if key == "blue" else "#94a3b8",
        )

        self.anim_sub.config(bg=card_bg, fg="#7c8ba1")
        self.anim_chk.config(
            text="ON" if self.anim_var.get() else "OFF",
            bg=pri if self.anim_var.get() else "#171926",
            selectcolor=pri,
            fg="#ffffff" if self.anim_var.get() else "#94a3b8",
        )
        self.sp_title.config(bg=card_bg, fg="#cbd5e1")
        self.sp_val_lbl.config(bg=card_bg, fg=sec, text=f"{self.speed_var.get():.1f}x")
        self.slider.config(bg=card_bg, troughcolor="#1a1c2b", activebackground=pri)
        self._highlight_chips(self.speed_var.get())

        self.apply_btn.master.config(bg=bg)
        self.apply_btn.config(bg=pri, fg="#ffffff")
        self.restore_btn.config(bg="#131420", fg="#cbd5e1")
        self.status_lbl.config(bg=bg, fg=sec)

        self._load_preview_images(th["pack_dir"])
        self._start_preview_loop()

    def _load_preview_images(self, pack_dir):
        if self._anim_job is not None:
            self.root.after_cancel(self._anim_job)
            self._anim_job = None

        new_refs = []
        new_busy = []
        files = ["normal.cur", "link.cur", "busy.ani", "grab.cur", "zoom-in.cur"]
        for (box, img_lbl, txt_lbl), fn in zip(self.preview_tiles, files):
            p = os.path.join(pack_dir, fn)
            if os.path.exists(p):
                if fn.endswith(".ani"):
                    frames, _, _ = decode_ani_frames_and_rates(p)
                    for fr in frames:
                        new_busy.append(ImageTk.PhotoImage(fr.resize((32, 32), Image.Resampling.NEAREST)))
                    if new_busy:
                        img_lbl.config(image=new_busy[0])
                else:
                    im = decode_cur_rgba(open(p, "rb").read()).resize((32, 32), Image.Resampling.NEAREST)
                    ph = ImageTk.PhotoImage(im)
                    new_refs.append(ph)
                    img_lbl.config(image=ph)
            box.config(bg="#090a10")
            img_lbl.config(bg="#090a10")
            txt_lbl.config(bg="#090a10", fg="#cbd5e1")

        # Keep old references alive until after all labels switch to new PhotoImages
        self._photo_refs = new_refs
        self._busy_photos = new_busy
        self._busy_idx = 0

    def _start_preview_loop(self):
        if self._anim_job is not None:
            self.root.after_cancel(self._anim_job)
            self._anim_job = None
        if not self._busy_photos:
            return
        if not self.anim_var.get():
            self.preview_tiles[2][1].config(image=self._busy_photos[0])
            return
        delay = max(25, int(round(65 / max(0.25, self.speed_var.get()))))
        self._busy_idx = (self._busy_idx + 1) % len(self._busy_photos)
        self.preview_tiles[2][1].config(image=self._busy_photos[self._busy_idx])
        self._anim_job = self.root.after(delay, self._start_preview_loop)

    def _apply_now(self):
        try:
            ok = apply_windows_cursors(
                theme_key=self.theme_var.get(),
                animations=self.anim_var.get(),
                speed=round(self.speed_var.get(), 1),
            )
            self.is_active = True
            self._refresh_theme()
            name = THEMES[self.theme_var.get()]["name"]
            self.status_lbl.config(text=f"Applied {name} live (SPI={ok})")
        except Exception as exc:
            messagebox.showerror("PK GlitchX", str(exc))

    def _restore_now(self):
        try:
            ok = restore_windows_defaults()
            self.is_active = False
            self._refresh_theme()
            self.status_lbl.config(text=f"Restored Windows Default (SPI={ok})")
        except Exception as exc:
            messagebox.showerror("PK GlitchX", str(exc))


def main():
    root = tk.Tk()
    PKGlitchXApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()

"""
PK GlitchX Skyfall - Wallpaper-Matched Pastel Sky & Cobalt Denim Cursor Pack Generator

Generates the "PK GlitchX Skyfall" (Denim Indigo / Sakura Lilac / Sunlit Gold
on Ink Navy) cursor theme matching the anime skyfall wallpaper across:
  1. ./PK_Glitch_Cursors_Sky/           (28 Windows 11 .cur/.ani + Install.inf + CSS)
  2. ./PK_Glitch_Extension/cursors_sky/ (86 web + animated .cur frames)
  3. ./preview_sky.png                  (28-cursor visual preview sheet)

Zero external dependencies: uses only Python standard library.
"""

import colorsys
import os
import struct
import zlib

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
SRC_WIN_DIR = os.path.join(SCRIPT_DIR, "PK_Glitch_Cursors")
DST_WIN_DIR = os.path.join(SCRIPT_DIR, "PK_Glitch_Cursors_Sky")
SRC_EXT_DIR = os.path.join(SCRIPT_DIR, "PK_Glitch_Extension", "cursors")
DST_EXT_DIR = os.path.join(SCRIPT_DIR, "PK_Glitch_Extension", "cursors_sky")
PREVIEW_PATH = os.path.join(SCRIPT_DIR, "preview_sky.png")

CURSOR_SIZE = 32

FONT_5X7 = {
    " ": [0, 0, 0, 0, 0, 0, 0],
    ".": [0, 0, 0, 0, 0, 0, 4],
    ",": [0, 0, 0, 0, 0, 4, 8],
    ":": [0, 0, 4, 0, 0, 4, 0],
    "+": [0, 4, 4, 31, 4, 4, 0],
    "-": [0, 0, 0, 14, 0, 0, 0],
    "_": [0, 0, 0, 0, 0, 0, 31],
    "/": [1, 2, 2, 4, 8, 8, 16],
    "(": [2, 4, 8, 8, 8, 4, 2],
    ")": [8, 4, 2, 2, 2, 4, 8],
    "0": [14, 17, 19, 21, 25, 17, 14],
    "1": [4, 12, 4, 4, 4, 4, 14],
    "2": [14, 17, 1, 2, 4, 8, 31],
    "3": [30, 1, 1, 14, 1, 1, 30],
    "4": [2, 6, 10, 18, 31, 2, 2],
    "5": [31, 16, 30, 1, 1, 17, 14],
    "6": [6, 8, 16, 30, 17, 17, 14],
    "7": [31, 1, 2, 4, 8, 8, 8],
    "8": [14, 17, 17, 14, 17, 17, 14],
    "9": [14, 17, 17, 15, 1, 2, 12],
    "A": [14, 17, 17, 31, 17, 17, 17],
    "B": [30, 17, 17, 30, 17, 17, 30],
    "C": [14, 17, 16, 16, 16, 17, 14],
    "D": [30, 17, 17, 17, 17, 17, 30],
    "E": [31, 16, 16, 30, 16, 16, 31],
    "F": [31, 16, 16, 30, 16, 16, 16],
    "G": [14, 17, 16, 23, 17, 17, 15],
    "H": [17, 17, 17, 31, 17, 17, 17],
    "I": [14, 4, 4, 4, 4, 4, 14],
    "K": [17, 18, 20, 24, 20, 18, 17],
    "L": [16, 16, 16, 16, 16, 16, 31],
    "M": [17, 27, 21, 21, 17, 17, 17],
    "N": [17, 25, 21, 19, 17, 17, 17],
    "O": [14, 17, 17, 17, 17, 17, 14],
    "P": [30, 17, 17, 30, 16, 16, 16],
    "R": [30, 17, 17, 30, 20, 18, 17],
    "S": [15, 16, 16, 14, 1, 1, 30],
    "T": [31, 4, 4, 4, 4, 4, 4],
    "U": [17, 17, 17, 17, 17, 17, 14],
    "W": [17, 17, 17, 21, 21, 27, 17],
    "X": [17, 17, 10, 4, 10, 17, 17],
    "Y": [17, 17, 10, 4, 4, 4, 4],
    "Z": [31, 1, 2, 4, 8, 16, 31],
    "a": [0, 0, 14, 1, 15, 17, 15],
    "b": [16, 16, 30, 17, 17, 17, 30],
    "c": [0, 0, 14, 17, 16, 17, 14],
    "d": [1, 1, 15, 17, 17, 17, 15],
    "e": [0, 0, 14, 17, 31, 16, 14],
    "g": [0, 0, 15, 17, 15, 1, 14],
    "h": [16, 16, 30, 17, 17, 17, 17],
    "i": [4, 0, 12, 4, 4, 4, 14],
    "k": [16, 16, 18, 20, 24, 20, 18],
    "l": [12, 4, 4, 4, 4, 4, 14],
    "m": [0, 0, 26, 21, 21, 17, 17],
    "n": [0, 0, 30, 17, 17, 17, 17],
    "o": [0, 0, 14, 17, 17, 17, 14],
    "p": [0, 0, 30, 17, 30, 16, 16],
    "r": [0, 0, 22, 25, 16, 16, 16],
    "s": [0, 0, 15, 16, 14, 1, 30],
    "t": [8, 8, 28, 8, 8, 9, 6],
    "u": [0, 0, 17, 17, 17, 19, 13],
    "v": [0, 0, 17, 17, 17, 10, 4],
    "w": [0, 0, 17, 17, 21, 21, 10],
    "x": [0, 0, 17, 10, 4, 10, 17],
    "y": [0, 0, 17, 17, 15, 1, 14],
    "z": [0, 0, 31, 2, 4, 8, 31],
}


def _lerp(a, b, t):
    return a + (b - a) * t


def _sky_rgb(r, g, b, a):
    """Map cyber-glitch pixel to Skyfall (Denim Cobalt / Sakura Lilac / Sun Gold) palette."""
    if a == 0:
        return 0, 0, 0, 0

    h, s, v = colorsys.rgb_to_hsv(r / 255.0, g / 255.0, b / 255.0)
    deg = h * 360.0

    # Deep anime-ink indigo outline & core shading for crisp contrast against light sky wallpapers
    if s <= 0.18 or v <= 0.14:
        return (
            min(255, int(round(r * 0.70)) + 16),
            min(255, int(round(g * 0.75)) + 22),
            min(255, int(round(b * 1.05)) + 48),
            a,
        )

    # Channel mapping:
    #   Crimson body (325..360, 0..35) -> Vibrant Cobalt Denim (#4672F0)
    #   Magenta edge (255..325)        -> Pastel Sakura Hoodie (#F496F2)
    #   Cyan edge    (130..255)        -> Sunlit Golden Peach (#FFC14D)
    if deg >= 325.0 or deg < 35.0:
        if 325.0 <= deg < 336.0:
            t = (deg - 325.0) / 11.0
            th = _lerp(302.0, 224.0, t)
        else:
            th = 224.0
        ts = min(0.84, max(0.66, s * 0.84))
        tv = min(1.0, 0.20 + v * 0.85)
    elif 255.0 <= deg < 325.0:
        th = 304.0
        ts = max(0.46, min(0.60, s * 0.60))
        tv = min(1.0, 0.36 + v * 0.70)
    else:
        th = 38.0
        ts = max(0.68, min(0.80, s * 0.80))
        tv = min(1.0, 0.34 + v * 0.76)

    nr, ng, nb = colorsys.hsv_to_rgb(th / 360.0, ts, tv)
    return (
        max(0, min(255, int(round(nr * 255)))),
        max(0, min(255, int(round(ng * 255)))),
        max(0, min(255, int(round(nb * 255)))),
        a,
    )


def recolor_cur_blob(data):
    """Recolor a 32x32 uncompressed 32-bit BGRA .cur binary blob."""
    if len(data) != 4286:
        raise ValueError(f"Unexpected .cur blob size: {len(data)}")
    out = bytearray(data)
    xor_off = 62
    for i in range(CURSOR_SIZE * CURSOR_SIZE):
        off = xor_off + i * 4
        b, g, r, a = out[off], out[off + 1], out[off + 2], out[off + 3]
        nr, ng, nb, na = _sky_rgb(r, g, b, a)
        out[off] = nb
        out[off + 1] = ng
        out[off + 2] = nr
        out[off + 3] = na
    return bytes(out)


def recolor_ani_file(src_path, dst_path):
    """Recolor every icon frame inside a RIFF/ACON .ani file preserving rates & seq."""
    with open(src_path, "rb") as fh:
        data = bytearray(fh.read())

    pos = 12
    while pos < len(data):
        cid, csz = struct.unpack_from("<4sI", data, pos)
        if cid == b"LIST" and data[pos + 8: pos + 12] == b"fram":
            fp = pos + 12
            list_end = pos + 8 + csz
            while fp < list_end:
                icid, isz = struct.unpack_from("<4sI", data, fp)
                if icid == b"icon":
                    recolored = recolor_cur_blob(bytes(data[fp + 8: fp + 8 + isz]))
                    data[fp + 8: fp + 8 + isz] = recolored
                fp += 8 + isz + (isz % 2)
        pos += 8 + csz + (csz % 2)

    with open(dst_path, "wb") as fh:
        fh.write(data)


def write_install_inf(dst_dir):
    content = """[Version]
signature="$CHICAGO$"

[DefaultInstall]
CopyFiles = Scheme.Cur
AddReg    = Scheme.Reg

[DestinationDirs]
Scheme.Cur = 10,"%CUR_DIR%"

[Scheme.Reg]
HKCU,"Control Panel\\Cursors\\Schemes","%SCHEME_NAME%",,"%10%\\%CUR_DIR%\\%pointer%,%10%\\%CUR_DIR%\\%help%,%10%\\%CUR_DIR%\\%work%,%10%\\%CUR_DIR%\\%busy%,%10%\\%CUR_DIR%\\%cross%,%10%\\%CUR_DIR%\\%text%,%10%\\%CUR_DIR%\\%handwriting%,%10%\\%CUR_DIR%\\%unavailiable%,%10%\\%CUR_DIR%\\%vert%,%10%\\%CUR_DIR%\\%horz%,%10%\\%CUR_DIR%\\%dgn1%,%10%\\%CUR_DIR%\\%dgn2%,%10%\\%CUR_DIR%\\%move%,%10%\\%CUR_DIR%\\%alternate%,%10%\\%CUR_DIR%\\%link%,%10%\\%CUR_DIR%\\%location%,%10%\\%CUR_DIR%\\%person%"

[Scheme.Cur]
"normal.cur"
"help.cur"
"working.ani"
"busy.ani"
"precision.cur"
"text.cur"
"handwriting.cur"
"unavailable.cur"
"resize_ns.cur"
"resize_ew.cur"
"resize_nwse.cur"
"resize_nesw.cur"
"move.cur"
"alternate.cur"
"link.cur"
"location.cur"
"person.cur"

[Strings]
CUR_DIR       = "Cursors\\PK_Glitch_Cursors_Sky"
SCHEME_NAME   = "PK GlitchX Skyfall"
pointer       = "normal.cur"
help          = "help.cur"
work          = "working.ani"
busy          = "busy.ani"
cross         = "precision.cur"
text          = "text.cur"
handwriting   = "handwriting.cur"
unavailiable  = "unavailable.cur"
vert          = "resize_ns.cur"
horz          = "resize_ew.cur"
dgn1          = "resize_nwse.cur"
dgn2          = "resize_nesw.cur"
move          = "move.cur"
alternate     = "alternate.cur"
link          = "link.cur"
location      = "location.cur"
person        = "person.cur"
"""
    with open(os.path.join(dst_dir, "Install.inf"), "w", encoding="utf-8") as fh:
        fh.write(content)


def write_css(dst_dir):
    src_css = os.path.join(SRC_WIN_DIR, "pk-glitch-cursors.css")
    with open(src_css, "r", encoding="utf-8") as fh:
        css = fh.read()
    css = css.replace("PK Glitch Crimson", "PK GlitchX Skyfall")
    with open(os.path.join(dst_dir, "pk-glitch-cursors.css"), "w", encoding="utf-8") as fh:
        fh.write(css)


def _extract_first_frame_rgba(path):
    """Return top-down 32x32 RGBA pixel list from .cur or first frame of .ani."""
    with open(path, "rb") as fh:
        data = fh.read()
    if path.endswith(".ani"):
        pos = 12
        blob = None
        while pos < len(data):
            cid, csz = struct.unpack_from("<4sI", data, pos)
            if cid == b"LIST" and data[pos + 8: pos + 12] == b"fram":
                icid, isz = struct.unpack_from("<4sI", data, pos + 12)
                if icid == b"icon":
                    blob = data[pos + 20: pos + 20 + isz]
                    break
            pos += 8 + csz + (csz % 2)
        if blob is None:
            raise ValueError(f"No icon frame found in {path}")
    else:
        blob = data

    rows = []
    for y in range(CURSOR_SIZE):
        src_y = CURSOR_SIZE - 1 - y
        row = []
        for x in range(CURSOR_SIZE):
            off = 62 + (src_y * CURSOR_SIZE + x) * 4
            b, g, r, a = blob[off], blob[off + 1], blob[off + 2], blob[off + 3]
            row.append((r, g, b, a))
        rows.append(row)
    return rows


def _encode_png(width, height, rgba_buf):
    """Encode an RGBA buffer (width * height * 4 bytes) to PNG bytes."""
    raw = bytearray()
    stride = width * 4
    for y in range(height):
        raw.append(0)
        raw.extend(rgba_buf[y * stride:(y + 1) * stride])

    def chunk(tag, payload):
        crc = zlib.crc32(tag + payload) & 0xFFFFFFFF
        return struct.pack(">I", len(payload)) + tag + payload + struct.pack(">I", crc)

    ihdr = struct.pack(">IIBBBBB", width, height, 8, 6, 0, 0, 0)
    idat = zlib.compress(bytes(raw), level=6)
    return b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) + chunk(b"IDAT", idat) + chunk(b"IEND", b"")


def render_preview_png():
    """Render a 28-cursor grid sheet into preview_sky.png over sky-sunset backdrop."""
    items = [
        ("normal.cur", "hs:(0,0)"),
        ("link.cur", "hs:(10,0)"),
        ("text.cur", "hs:(15,15)"),
        ("busy.ani", "hs:(16,16)"),
        ("working.ani", "hs:(0,0)"),
        ("precision.cur", "hs:(16,16)"),
        ("unavailable.cur", "hs:(16,16)"),
        ("help.cur", "hs:(0,0)"),
        ("handwriting.cur", "hs:(0,31)"),
        ("alternate.cur", "hs:(16,0)"),
        ("location.cur", "hs:(16,31)"),
        ("person.cur", "hs:(16,16)"),
        ("resize_ns.cur", "hs:(16,16)"),
        ("resize_ew.cur", "hs:(16,16)"),
        ("resize_nwse.cur", "hs:(16,16)"),
        ("resize_nesw.cur", "hs:(16,16)"),
        ("move.cur", "hs:(16,16)"),
        ("alias.cur", "hs:(0,0)"),
        ("copy.cur", "hs:(0,0)"),
        ("no-drop.cur", "hs:(0,0)"),
        ("cell.cur", "hs:(16,16)"),
        ("grab.cur", "hs:(16,16)"),
        ("grabbing.cur", "hs:(16,16)"),
        ("all-scroll.cur", "hs:(16,16)"),
        ("col-resize.cur", "hs:(16,16)"),
        ("row-resize.cur", "hs:(16,16)"),
        ("zoom-in.cur", "hs:(13,13)"),
        ("zoom-out.cur", "hs:(13,13)"),
    ]

    cols, rows = 7, 4
    pad = 16
    hdr_h = 46
    cw, ch = 128, 126
    gap = 10
    w = pad * 2 + cols * cw + (cols - 1) * gap
    h = pad * 2 + hdr_h + rows * ch + (rows - 1) * gap

    buf = bytearray(w * h * 4)
    # Soft sky-indigo gradient background (#151A30 -> #23284A)
    for y in range(h):
        t = y / max(1, h - 1)
        br = int(round(_lerp(21, 35, t)))
        bg = int(round(_lerp(26, 38, t)))
        bb = int(round(_lerp(48, 72, t)))
        row_off = y * w * 4
        for x in range(w):
            i = row_off + x * 4
            buf[i] = br
            buf[i + 1] = bg
            buf[i + 2] = bb
            buf[i + 3] = 255

    def blend_px(x, y, r, g, b, a):
        if not (0 <= x < w and 0 <= y < h) or a == 0:
            return
        idx = (y * w + x) * 4
        if a == 255:
            buf[idx] = r
            buf[idx + 1] = g
            buf[idx + 2] = b
            buf[idx + 3] = 255
        else:
            inv = 255 - a
            buf[idx] = (r * a + buf[idx] * inv) // 255
            buf[idx + 1] = (g * a + buf[idx + 1] * inv) // 255
            buf[idx + 2] = (b * a + buf[idx + 2] * inv) // 255
            buf[idx + 3] = 255

    def fill_rect(x0, y0, rw, rh, col):
        r, g, b, a = col
        for yy in range(max(0, y0), min(h, y0 + rh)):
            for xx in range(max(0, x0), min(w, x0 + rw)):
                blend_px(xx, yy, r, g, b, a)

    def draw_card(x0, y0, rw, rh):
        fill_rect(x0, y0, rw, rh, (24, 30, 56, 255))
        border = (96, 114, 184, 255)
        for xx in range(x0, x0 + rw):
            blend_px(xx, y0, *border)
            blend_px(xx, y0 + rh - 1, *border)
        for yy in range(y0, y0 + rh):
            blend_px(x0, yy, *border)
            blend_px(x0 + rw - 1, yy, *border)

    def draw_text(x0, y0, text, col, scale=1):
        cx = x0
        for ch_sym in text:
            glyph = FONT_5X7.get(ch_sym, FONT_5X7[" "])
            for gy, bits in enumerate(glyph):
                for gx in range(5):
                    if bits & (1 << (4 - gx)):
                        fill_rect(cx + gx * scale, y0 + gy * scale, scale, scale, col)
            cx += 6 * scale

    draw_text(pad, pad, "PK GLITCHX // SKYFALL THEME", (244, 168, 242, 255), scale=2)
    draw_text(pad, pad + 20, "WINDOWS 11 (.CUR/.ANI) + CHROMIUM EXTENSION", (255, 195, 77, 255), scale=1)

    scale = 2
    for idx, (fname, hs) in enumerate(items):
        r_idx = idx // cols
        c_idx = idx % cols
        x0 = pad + c_idx * (cw + gap)
        y0 = pad + hdr_h + r_idx * (ch + gap)
        draw_card(x0, y0, cw, ch)

        sprite = _extract_first_frame_rgba(os.path.join(DST_WIN_DIR, fname))
        sx0 = x0 + (cw - CURSOR_SIZE * scale) // 2
        sy0 = y0 + 12
        for sy in range(CURSOR_SIZE):
            for sx in range(CURSOR_SIZE):
                pr, pg, pb, pa = sprite[sy][sx]
                if pa > 0:
                    fill_rect(sx0 + sx * scale, sy0 + sy * scale, scale, scale, (pr, pg, pb, pa))

        draw_text(x0 + 8, y0 + ch - 28, fname, (238, 242, 255, 255), scale=1)
        draw_text(x0 + 8, y0 + ch - 16, hs, (255, 195, 77, 255), scale=1)

    png_bytes = _encode_png(w, h, buf)
    with open(PREVIEW_PATH, "wb") as fh:
        fh.write(png_bytes)


def main():
    os.makedirs(DST_WIN_DIR, exist_ok=True)
    os.makedirs(os.path.join(DST_EXT_DIR, "anim"), exist_ok=True)

    win_count = 0
    for fname in sorted(os.listdir(SRC_WIN_DIR)):
        src = os.path.join(SRC_WIN_DIR, fname)
        dst = os.path.join(DST_WIN_DIR, fname)
        if fname.endswith(".cur"):
            with open(src, "rb") as fh:
                blob = fh.read()
            with open(dst, "wb") as fh:
                fh.write(recolor_cur_blob(blob))
            win_count += 1
        elif fname.endswith(".ani"):
            recolor_ani_file(src, dst)
            win_count += 1

    write_install_inf(DST_WIN_DIR)
    write_css(DST_WIN_DIR)

    ext_count = 0
    for root, _, files in os.walk(SRC_EXT_DIR):
        rel = os.path.relpath(root, SRC_EXT_DIR)
        target_dir = DST_EXT_DIR if rel == "." else os.path.join(DST_EXT_DIR, rel)
        os.makedirs(target_dir, exist_ok=True)
        for fname in sorted(files):
            if fname.endswith(".cur"):
                with open(os.path.join(root, fname), "rb") as fh:
                    blob = fh.read()
                with open(os.path.join(target_dir, fname), "wb") as fh:
                    fh.write(recolor_cur_blob(blob))
                ext_count += 1

    render_preview_png()
    print(f"Generated {win_count} Windows cursors in {DST_WIN_DIR}")
    print(f"Generated {ext_count} Extension cursors in {DST_EXT_DIR}")
    print(f"Rendered preview sheet: {PREVIEW_PATH}")


if __name__ == "__main__":
    main()

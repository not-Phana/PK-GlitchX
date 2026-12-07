"""
PK Glitch Crimson (Animated) - Windows 11 Custom Cursor Pack Generator

Extracts the exact cyber-glitch cursor designs from reference grid image_1.png
with barrier-sealed background matte extraction (preserving solid #0A0A0C dark
cores), scales them to balanced Windows 11 proportions on 32x32 canvases with
exact hotspots, generates 12-frame rotating/glitching RIFF/ACON .ani loops,
and creates ./PK_Glitch_Cursors/Install.inf using only Pillow and struct.
"""

from collections import deque
import math
import os
import random
import struct
from PIL import Image, ImageDraw, ImageFilter

CURSOR_SIZE = 32
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
REFERENCE_IMAGE = os.path.join(SCRIPT_DIR, "image_1.png")
OUTPUT_DIR = os.path.join(".", "PK_Glitch_Cursors")
SCHEME_NAME = "PK Glitch Crimson (Animated)"

# Crop specs in 1024x1024 image_1.png: (box, extra_hole_seeds, barrier_val, barrier_sat, seal_k)
CROP_SPECS = {
    "normal": ((45, 30, 330, 305), None, 44, 16, 5),
    "link": ((685, 35, 950, 305), None, 54, 22, 3),
    "text": ((100, 375, 255, 625), None, 38, 14, 5),
    "busy": ((365, 375, 640, 620), [(0.50, 0.50)], 52, 20, 3),
    "work_ring": ((868, 375, 985, 492), [(0.50, 0.50)], 52, 20, 3),
    "precision": ((35, 682, 330, 945), None, 58, 22, 3),
    "unavailable": ((365, 678, 645, 926), [(0.38, 0.38), (0.62, 0.62)], 42, 16, 5),
    "resize_ns": ((662, 686, 774, 932), None, 44, 16, 5),
    "resize_ew": ((785, 690, 985, 770), None, 48, 18, 3),
    "move": ((856, 792, 985, 932), None, 46, 18, 5),
}


def _extract_from_reference(ref_img, name, box, extra_seeds=None, barrier_val=46, barrier_sat=18, seal_k=3):
    """
    Flood-fill dark exterior background using a dilated color-barrier mask so
    thin outlines seal cleanly and #0A0A0C dark interiors stay 100% opaque.
    """
    crop = ref_img.crop(box).convert("RGBA")
    w, h = crop.size
    px = crop.load()

    barrier = Image.new("L", (w, h), 0)
    bpx = barrier.load()
    for y in range(h):
        for x in range(w):
            r, g, b, _ = px[x, y]
            if max(r, g, b) >= barrier_val or (max(r, g, b) - min(r, g, b)) >= barrier_sat:
                bpx[x, y] = 255

    # Close known bottom/edge outline openings on text & unavailable so dark fills stay solid
    bd = ImageDraw.Draw(barrier)
    if name == "text":
        # Seal bottom serif baseline between left magenta and right cyan corners
        bd.line([(20, h - 14), (w - 20, h - 14)], fill=255, width=4)
    elif name == "unavailable":
        # Seal faint outer ring bottom-left arc gap
        bd.arc([10, 8, w - 10, h - 8], start=100, end=200, fill=255, width=4)
    elif name == "resize_ns":
        # Seal top/bottom arrowhead tips if any 1px gap exists
        bd.line([(16, h - 12), (w - 16, h - 12)], fill=255, width=4)

    sealed = barrier.filter(ImageFilter.MaxFilter(seal_k)) if seal_k >= 3 else barrier
    spx = sealed.load()

    visited = bytearray(w * h)
    q = deque()
    for x in range(w):
        for y in (0, h - 1):
            if spx[x, y] == 0:
                visited[y * w + x] = 1
                q.append((x, y))
    for y in range(h):
        for x in (0, w - 1):
            if not visited[y * w + x] and spx[x, y] == 0:
                visited[y * w + x] = 1
                q.append((x, y))

    for sx, sy in (extra_seeds or ()):
        ix, iy = int(sx * w), int(sy * h)
        if 0 <= ix < w and 0 <= iy < h and not visited[iy * w + ix] and spx[ix, iy] == 0:
            visited[iy * w + ix] = 1
            q.append((ix, iy))

    while q:
        cx, cy = q.popleft()
        for nx, ny in ((cx - 1, cy), (cx + 1, cy), (cx, cy - 1), (cx, cy + 1)):
            if 0 <= nx < w and 0 <= ny < h and not visited[ny * w + nx]:
                if spx[nx, ny] == 0:
                    visited[ny * w + nx] = 1
                    q.append((nx, ny))

    # Peel back dark background fringe right outside the color barrier
    ext = Image.new("L", (w, h), 0)
    epx = ext.load()
    for y in range(h):
        for x in range(w):
            if visited[y * w + x]:
                epx[x, y] = 255
    ext_dilated = ext.filter(ImageFilter.MaxFilter(seal_k)) if seal_k >= 3 else ext
    edpx = ext_dilated.load()

    for y in range(h):
        for x in range(w):
            if visited[y * w + x]:
                px[x, y] = (0, 0, 0, 0)
            elif edpx[x, y] > 0 and bpx[x, y] == 0:
                px[x, y] = (0, 0, 0, 0)

    bbox = crop.getbbox()
    return crop.crop(bbox) if bbox else crop


def _sharpen_sprite_alpha(img, low_cut=26, high_solid=165):
    """Sharpen cursor alpha edges so shapes stay crisp on both light and dark UIs."""
    px = img.load()
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a <= low_cut:
                px[x, y] = (0, 0, 0, 0)
            elif a >= high_solid:
                px[x, y] = (r, g, b, 255)
            else:
                na = int((a - low_cut) * 255 / (high_solid - low_cut))
                px[x, y] = (r, g, b, na)
    return img


def _place_on_canvas(sprite, target_w, target_h, anchor="center", offset=(0, 0)):
    """Resize sprite cleanly with LANCZOS and place onto a 32x32 RGBA canvas."""
    sw, sh = sprite.size
    scale = min(target_w / sw, target_h / sh)
    nw = max(1, int(round(sw * scale)))
    nh = max(1, int(round(sh * scale)))
    resized = sprite.resize((nw, nh), Image.Resampling.LANCZOS)

    canvas = Image.new("RGBA", (CURSOR_SIZE, CURSOR_SIZE), (0, 0, 0, 0))
    if anchor == "topleft":
        ox, oy = offset
    else:
        ox = int(round(offset[0] - nw / 2.0))
        oy = int(round(offset[1] - nh / 2.0))

    canvas.alpha_composite(resized, (ox, oy))
    return _sharpen_sprite_alpha(canvas)


def _apply_row_glitch(img, seed, bands=2, min_shift=1, max_shift=2, protected_rows=None):
    """Apply subtle horizontal scanline row jitter on a 32x32 frame."""
    rng = random.Random(seed)
    protected = set(protected_rows or ())
    px = img.load()
    active = [
        y for y in range(CURSOR_SIZE)
        if y not in protected and any(px[x, y][3] > 60 for x in range(CURSOR_SIZE))
    ]
    row_shifts = [0] * CURSOR_SIZE
    chosen = set()
    attempts = 0
    while len(chosen) < min(bands, len(active)) and attempts < 30:
        attempts += 1
        ry = rng.choice(active)
        if any(abs(ry - c) <= 2 for c in chosen):
            continue
        chosen.add(ry)
        row_shifts[ry] = rng.choice([-1, 1]) * rng.randint(min_shift, max_shift)

    out = Image.new("RGBA", (CURSOR_SIZE, CURSOR_SIZE), (0, 0, 0, 0))
    opx = out.load()
    for y in range(CURSOR_SIZE):
        dx = row_shifts[y]
        for x in range(CURSOR_SIZE):
            sx = x - dx
            if 0 <= sx < CURSOR_SIZE:
                opx[x, y] = px[sx, y]
    return out


def _anchor_tip_topleft(img):
    """Find top-left-most opaque pixel of arrow sprite and shift it to (0, 0)."""
    px = img.load()
    w, h = img.size
    for y in range(h):
        for x in range(w):
            if px[x, y][3] > 160:
                return x, y
    return 0, 0


def _load_sprites():
    """Load and extract all base sprites from image_1.png."""
    if not os.path.exists(REFERENCE_IMAGE):
        raise FileNotFoundError(f"Reference grid not found: {REFERENCE_IMAGE}")
    ref = Image.open(REFERENCE_IMAGE).convert("RGBA")
    sprites = {}
    for name, (box, seeds, bv, bs, sk) in CROP_SPECS.items():
        sprites[name] = _extract_from_reference(
            ref, name, box, extra_seeds=seeds, barrier_val=bv, barrier_sat=bs, seal_k=sk
        )
    return sprites


def build_all_cursors(sprites):
    """Build all 10 static .cur images and 2 12-frame .ani sequences."""
    results = {}

    # 1. normal.cur - Solid slightly larger pointer (~27x27 inside 32x32), hotspot (0, 0)
    norm_hi = sprites["normal"]
    norm_32 = _place_on_canvas(norm_hi, 27, 27, anchor="topleft", offset=(0, 0))
    tx, ty = _anchor_tip_topleft(norm_32)
    if tx != 0 or ty != 0:
        shifted = Image.new("RGBA", (CURSOR_SIZE, CURSOR_SIZE), (0, 0, 0, 0))
        shifted.alpha_composite(norm_32.crop((tx, ty, CURSOR_SIZE, CURSOR_SIZE)), (0, 0))
        norm_32 = shifted
    npx = norm_32.load()
    npx[0, 0] = (255, 0, 60, 255)
    results["normal.cur"] = (norm_32, (0, 0))

    # 2. link.cur - Pointing hand (~23x28 inside 32x32), fingertip centered at hotspot (10, 0)
    link_hi = sprites["link"]
    link_32 = _place_on_canvas(link_hi, 23, 28, anchor="topleft", offset=(3, 0))
    lpx = link_32.load()
    top_xs = [x for x in range(CURSOR_SIZE) if lpx[x, 0][3] > 100 or lpx[x, 1][3] > 100]
    if top_xs:
        cur_tip_x = sum(top_xs) / len(top_xs)
        dx = int(round(10.0 - cur_tip_x))
        aligned = Image.new("RGBA", (CURSOR_SIZE, CURSOR_SIZE), (0, 0, 0, 0))
        aligned.alpha_composite(link_32, (dx, 0))
        link_32 = aligned
    results["link.cur"] = (link_32, (10, 0))

    # 3. text.cur - Flared I-beam (~16x27), hotspot (15, 15)
    text_32 = _place_on_canvas(sprites["text"], 16, 27, anchor="center", offset=(15.5, 15.5))
    results["text.cur"] = (text_32, (15, 15))

    # 4. busy.ani - 12-frame rotating & glitching octagonal ring (~27x27), hotspot (16, 16)
    busy_hi = sprites["busy"]
    pad = max(busy_hi.size) + 20
    busy_sq = Image.new("RGBA", (pad, pad), (0, 0, 0, 0))
    busy_sq.alpha_composite(busy_hi, ((pad - busy_hi.width) // 2, (pad - busy_hi.height) // 2))
    busy_frames = []
    for i in range(12):
        rot = busy_sq.rotate(-i * 30.0, resample=Image.Resampling.BICUBIC)
        bb = rot.getbbox()
        if bb:
            rot = rot.crop(bb)
        pulse = math.sin(math.radians(i * 60.0)) * 1.0
        sz = int(round(27 + pulse))
        fr = _place_on_canvas(rot, sz, sz, anchor="center", offset=(16.0, 16.0))
        fr = _apply_row_glitch(fr, seed=400 + i * 29, bands=2, min_shift=1, max_shift=2)
        busy_frames.append(fr)
    results["busy.ani"] = (busy_frames, (16, 16))

    # 5. working.ani - Static solid pointer (~21x21) at (0, 0) + 12-frame spinning ring (~14x14)
    work_ptr = _place_on_canvas(norm_hi, 21, 21, anchor="topleft", offset=(0, 0))
    wtx, wty = _anchor_tip_topleft(work_ptr)
    if wtx != 0 or wty != 0:
        wshifted = Image.new("RGBA", (CURSOR_SIZE, CURSOR_SIZE), (0, 0, 0, 0))
        wshifted.alpha_composite(work_ptr.crop((wtx, wty, CURSOR_SIZE, CURSOR_SIZE)), (0, 0))
        work_ptr = wshifted
    wpx = work_ptr.load()
    wpx[0, 0] = (255, 0, 60, 255)

    wring_hi = sprites["work_ring"]
    wpad = max(wring_hi.size) + 16
    wring_sq = Image.new("RGBA", (wpad, wpad), (0, 0, 0, 0))
    wring_sq.alpha_composite(wring_hi, ((wpad - wring_hi.width) // 2, (wpad - wring_hi.height) // 2))

    work_frames = []
    for i in range(12):
        rot = wring_sq.rotate(-i * 30.0, resample=Image.Resampling.BICUBIC)
        bb = rot.getbbox()
        if bb:
            rot = rot.crop(bb)
        pulse = math.sin(math.radians(i * 60.0)) * 0.8
        sz = int(round(14 + pulse))
        ring_fr = _place_on_canvas(rot, sz, sz, anchor="center", offset=(23.5, 7.5))
        ring_fr = _apply_row_glitch(
            ring_fr, seed=500 + i * 31, bands=1, min_shift=1, max_shift=2, protected_rows={0, 1}
        )
        combined = Image.alpha_composite(ring_fr, work_ptr)
        work_frames.append(combined)
    results["working.ani"] = (work_frames, (0, 0))

    # 6. precision.cur - Jagged crosshair (~28x28), hotspot (16, 16)
    prec_32 = _place_on_canvas(sprites["precision"], 28, 28, anchor="center", offset=(16.0, 16.0))
    results["precision.cur"] = (prec_32, (16, 16))

    # 7. unavailable.cur - Slashed circle (~26x26), hotspot (16, 16)
    unavail_32 = _place_on_canvas(sprites["unavailable"], 26, 26, anchor="center", offset=(16.0, 16.0))
    results["unavailable.cur"] = (unavail_32, (16, 16))

    # 8. Resize / Move cursors (~26-28px), hotspot (16, 16)
    ns_hi = sprites["resize_ns"]
    ew_hi = sprites["resize_ew"]
    move_hi = sprites["move"]

    results["resize_ns.cur"] = (_place_on_canvas(ns_hi, 16, 28, anchor="center", offset=(16.0, 16.0)), (16, 16))
    results["resize_ew.cur"] = (_place_on_canvas(ew_hi, 28, 16, anchor="center", offset=(16.0, 16.0)), (16, 16))

    rpad = max(ns_hi.size) + 40
    ns_sq = Image.new("RGBA", (rpad, rpad), (0, 0, 0, 0))
    ns_sq.alpha_composite(ns_hi, ((rpad - ns_hi.width) // 2, (rpad - ns_hi.height) // 2))

    nwse_rot = ns_sq.rotate(45.0, resample=Image.Resampling.BICUBIC)
    nwse_rot = nwse_rot.crop(nwse_rot.getbbox())
    nwse_32 = _place_on_canvas(nwse_rot, 26, 26, anchor="center", offset=(16.0, 16.0))
    nwse_32 = _apply_row_glitch(nwse_32, seed=803, bands=2, min_shift=1, max_shift=2)
    results["resize_nwse.cur"] = (nwse_32, (16, 16))

    nesw_rot = ns_sq.rotate(-45.0, resample=Image.Resampling.BICUBIC)
    nesw_rot = nesw_rot.crop(nesw_rot.getbbox())
    nesw_32 = _place_on_canvas(nesw_rot, 26, 26, anchor="center", offset=(16.0, 16.0))
    nesw_32 = _apply_row_glitch(nesw_32, seed=804, bands=2, min_shift=1, max_shift=2)
    results["resize_nesw.cur"] = (nesw_32, (16, 16))

    results["move.cur"] = (_place_on_canvas(move_hi, 28, 28, anchor="center", offset=(16.0, 16.0)), (16, 16))

    return results


def pack_cur_bytes(img, hotspot):
    """
    Serialize a 32x32 RGBA Pillow Image and (hx, hy) hotspot into a valid
    Windows .CUR binary using 32bpp BGRA DIB + 1bpp AND mask.
    """
    w, h = img.size
    if w != CURSOR_SIZE or h != CURSOR_SIZE:
        raise ValueError(f"Expected 32x32 frame, got {w}x{h}")

    hx, hy = hotspot
    rgba = img.convert("RGBA")
    px = rgba.load()

    xor_rows = bytearray()
    and_rows = bytearray()
    for y in range(h - 1, -1, -1):
        and_bits = 0
        for x in range(w):
            r, g, b, a = px[x, y]
            if a == 0:
                xor_rows.extend((0, 0, 0, 0))
                and_bits |= 1 << (31 - x)
            else:
                xor_rows.extend((b, g, r, a))
        and_rows.extend(struct.pack(">I", and_bits))

    dib_header = struct.pack(
        "<IiiHHIIiiII",
        40,
        w,
        h * 2,
        1,
        32,
        0,
        len(xor_rows),
        0,
        0,
        0,
        0,
    )

    image_data = dib_header + bytes(xor_rows) + bytes(and_rows)
    icondir = struct.pack("<HHH", 0, 2, 1)
    entry = struct.pack(
        "<BBBBHHII",
        w if w < 256 else 0,
        h if h < 256 else 0,
        0,
        0,
        hx,
        hy,
        len(image_data),
        6 + 16,
    )
    return icondir + entry + image_data


def _riff_chunk(chunk_id, payload):
    """Pack a RIFF chunk with even-byte padding."""
    pad = b"\x00" if (len(payload) % 2 == 1) else b""
    return struct.pack("<4sI", chunk_id, len(payload)) + payload + pad


def pack_ani_bytes(frames, hotspot, jif_rates=None):
    """
    Serialize 12 32x32 RGBA frames into a standard RIFF/ACON .ANI binary
    containing 'anih', 'rate', 'seq ', and LIST 'fram' -> 'icon' chunks.
    """
    num_frames = len(frames)
    if jif_rates is None:
        jif_rates = [4] * num_frames

    icon_chunks = bytearray()
    for frame in frames:
        cur_blob = pack_cur_bytes(frame, hotspot)
        icon_chunks.extend(_riff_chunk(b"icon", cur_blob))

    fram_list_chunk = _riff_chunk(b"LIST", b"fram" + bytes(icon_chunks))

    anih_payload = struct.pack(
        "<9I",
        36,
        num_frames,
        num_frames,
        0,
        0,
        0,
        0,
        jif_rates[0],
        0x0003,
    )
    anih_chunk = _riff_chunk(b"anih", anih_payload)
    rate_chunk = _riff_chunk(b"rate", struct.pack(f"<{num_frames}I", *jif_rates))
    seq_chunk = _riff_chunk(b"seq ", struct.pack(f"<{num_frames}I", *range(num_frames)))

    acon_body = b"ACON" + anih_chunk + rate_chunk + seq_chunk + fram_list_chunk
    return struct.pack("<4sI", b"RIFF", len(acon_body)) + acon_body


def write_install_inf(output_dir):
    """Generate Windows 11 Install.inf registering the cursor scheme."""
    inf_content = f"""[Version]
signature="$CHICAGO$"

[DefaultInstall]
CopyFiles = Scheme.Cur
AddReg    = Scheme.Reg

[DestinationDirs]
Scheme.Cur = 10,"%CUR_DIR%"

[Scheme.Reg]
HKCU,"Control Panel\\Cursors\\Schemes","%SCHEME_NAME%",,"%10%\\%CUR_DIR%\\%pointer%,%10%\\%CUR_DIR%\\%help%,%10%\\%CUR_DIR%\\%work%,%10%\\%CUR_DIR%\\%busy%,%10%\\%CUR_DIR%\\%cross%,%10%\\%CUR_DIR%\\%text%,%10%\\%CUR_DIR%\\%hand%,%10%\\%CUR_DIR%\\%unavailiable%,%10%\\%CUR_DIR%\\%vert%,%10%\\%CUR_DIR%\\%horz%,%10%\\%CUR_DIR%\\%dgn1%,%10%\\%CUR_DIR%\\%dgn2%,%10%\\%CUR_DIR%\\%move%,%10%\\%CUR_DIR%\\%alternate%,%10%\\%CUR_DIR%\\%link%"

[Scheme.Cur]
"normal.cur"
"link.cur"
"text.cur"
"busy.ani"
"working.ani"
"precision.cur"
"unavailable.cur"
"resize_ns.cur"
"resize_ew.cur"
"resize_nwse.cur"
"resize_nesw.cur"
"move.cur"

[Strings]
CUR_DIR       = "Cursors\\PK_Glitch_Cursors"
SCHEME_NAME   = "{SCHEME_NAME}"
pointer       = "normal.cur"
help          = "normal.cur"
work          = "working.ani"
busy          = "busy.ani"
cross         = "precision.cur"
text          = "text.cur"
hand          = "normal.cur"
unavailiable  = "unavailable.cur"
vert          = "resize_ns.cur"
horz          = "resize_ew.cur"
dgn1          = "resize_nwse.cur"
dgn2          = "resize_nesw.cur"
move          = "move.cur"
alternate     = "normal.cur"
link          = "link.cur"
"""
    inf_path = os.path.join(output_dir, "Install.inf")
    with open(inf_path, "w", encoding="utf-8", newline="\r\n") as fh:
        fh.write(inf_content)
    return inf_path


def validate_cur_file(path, expected_hotspot):
    """Validate .CUR header, hotspot, and DIB signature."""
    with open(path, "rb") as fh:
        data = fh.read()
    if len(data) < 22 + 40:
        raise ValueError(f"{path}: file too small ({len(data)} bytes)")
    reserved, img_type, count = struct.unpack_from("<HHH", data, 0)
    if reserved != 0 or img_type != 2 or count != 1:
        raise ValueError(f"{path}: invalid ICONDIR header {(reserved, img_type, count)}")
    w, h, _, _, hx, hy, res_bytes, offset = struct.unpack_from("<BBBBHHII", data, 6)
    if (w, h) != (32, 32) or (hx, hy) != expected_hotspot:
        raise ValueError(f"{path}: unexpected dimensions {(w, h)} or hotspot {(hx, hy)}")
    if offset + res_bytes != len(data):
        raise ValueError(f"{path}: resource size mismatch")
    bi_size, bi_w, bi_h, bi_planes, bi_bpp = struct.unpack_from("<IiiHH", data, offset)
    if bi_size != 40 or bi_w != 32 or bi_h != 64 or bi_planes != 1 or bi_bpp != 32:
        raise ValueError(f"{path}: invalid BITMAPINFOHEADER")
    return len(data)


def validate_ani_file(path, expected_frames, expected_hotspot):
    """Validate RIFF/ACON container, anih, rate, seq, and embedded icon frames."""
    with open(path, "rb") as fh:
        data = fh.read()
    riff_id, riff_size, form_type = struct.unpack_from("<4sI4s", data, 0)
    if riff_id != b"RIFF" or form_type != b"ACON":
        raise ValueError(f"{path}: invalid RIFF/ACON signature")
    if riff_size + 8 != len(data):
        raise ValueError(f"{path}: RIFF size mismatch ({riff_size + 8} vs {len(data)})")

    pos = 12
    found_chunks = set()
    frame_count = 0
    while pos < len(data):
        cid, csize = struct.unpack_from("<4sI", data, pos)
        payload = data[pos + 8: pos + 8 + csize]
        found_chunks.add(cid)

        if cid == b"anih":
            cb, cf, cs, _, _, _, _, jif, fl = struct.unpack_from("<9I", payload, 0)
            if cb != 36 or cf != expected_frames or cs != expected_frames or (fl & 1) == 0:
                raise ValueError(f"{path}: invalid anih payload")
        elif cid == b"rate":
            if len(payload) != expected_frames * 4:
                raise ValueError(f"{path}: invalid rate chunk size")
        elif cid == b"seq ":
            if len(payload) != expected_frames * 4:
                raise ValueError(f"{path}: invalid seq chunk size")
        elif cid == b"LIST" and payload[:4] == b"fram":
            fpos = 4
            while fpos < len(payload):
                icid, isize = struct.unpack_from("<4sI", payload, fpos)
                if icid != b"icon":
                    raise ValueError(f"{path}: unexpected subchunk {icid}")
                ip = payload[fpos + 8: fpos + 8 + isize]
                _, itype, _ = struct.unpack_from("<HHH", ip, 0)
                _, _, _, _, hx, hy, _, _ = struct.unpack_from("<BBBBHHII", ip, 6)
                if itype != 2 or (hx, hy) != expected_hotspot:
                    raise ValueError(f"{path}: frame {frame_count} invalid CUR/hotspot")
                frame_count += 1
                fpos += 8 + isize + (isize % 2)

        pos += 8 + csize + (csize % 2)

    required = {b"anih", b"rate", b"seq ", b"LIST"}
    if not required.issubset(found_chunks) or frame_count != expected_frames:
        raise ValueError(f"{path}: missing chunks or wrong frame count ({frame_count})")
    return len(data)


def main():
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    sprites = _load_sprites()
    built = build_all_cursors(sprites)

    validated = []
    for filename in (
        "normal.cur",
        "link.cur",
        "text.cur",
        "precision.cur",
        "unavailable.cur",
        "resize_ns.cur",
        "resize_ew.cur",
        "resize_nwse.cur",
        "resize_nesw.cur",
        "move.cur",
    ):
        img, hotspot = built[filename]
        out_path = os.path.join(OUTPUT_DIR, filename)
        with open(out_path, "wb") as fh:
            fh.write(pack_cur_bytes(img, hotspot))
        size = validate_cur_file(out_path, hotspot)
        validated.append((filename, size, f"CUR hotspot={hotspot}"))

    rates_map = {
        "busy.ani": [4, 3, 5, 4, 3, 5, 4, 3, 5, 3, 4, 4],
        "working.ani": [4, 4, 3, 5, 3, 4, 4, 3, 5, 4, 3, 4],
    }
    for filename in ("busy.ani", "working.ani"):
        frames, hotspot = built[filename]
        out_path = os.path.join(OUTPUT_DIR, filename)
        with open(out_path, "wb") as fh:
            fh.write(pack_ani_bytes(frames, hotspot, jif_rates=rates_map[filename]))
        size = validate_ani_file(out_path, len(frames), hotspot)
        validated.append((filename, size, f"ACON/ANI 12 frames hotspot={hotspot}"))

    inf_path = write_install_inf(OUTPUT_DIR)

    print(f"Built and validated {len(validated)} cursor assets in {os.path.abspath(OUTPUT_DIR)}:")
    for name, size, desc in validated:
        print(f"  [OK] {name:<16} {size:>6} bytes  ({desc})")
    print(f"  [OK] Install.inf      -> {os.path.abspath(inf_path)}")
    print("\nInstallation Instructions (Windows 11):")
    print("  1. Open ./PK_Glitch_Cursors/ in File Explorer.")
    print("  2. Right-click 'Install.inf' -> Click 'Show more options' -> 'Install'.")
    print("  3. Open Settings > Bluetooth & devices > Mouse > Additional mouse settings.")
    print(f"  4. Under the 'Pointers' tab, select '{SCHEME_NAME}' and click Apply.")


if __name__ == "__main__":
    main()

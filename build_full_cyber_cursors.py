"""
PK Glitch Crimson - Full 28-Cursor Windows 11 + Web Pack Builder

Generates all 17 official Windows system cursors + 11 extra Web/CSS cursors
into ./PK_Glitch_Cursors/ using Pillow and struct, plus Install.inf registering
"PK Glitch Crimson" across all 17 Windows cursor slots.

Strict protection: never overwrites or deletes pointer.png or any existing
.cur/.ani files in ./PK_Glitch_Cursors/ unless --force is explicitly passed.
"""

import argparse
from collections import deque
import math
import os
import random
import struct
from PIL import Image, ImageDraw, ImageFilter

CURSOR_SIZE = 32
SS_SCALE = 4
SS_SIZE = CURSOR_SIZE * SS_SCALE

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
OUTPUT_DIR = os.path.join(".", "PK_Glitch_Cursors")
SCHEME_NAME = "PK Glitch Crimson"

REF_IMG1 = os.path.join(SCRIPT_DIR, "image_1.png")
REF_IMG3 = os.path.join(SCRIPT_DIR, "image_3.png")
REF_IMG4 = os.path.join(SCRIPT_DIR, "image_4.png")

COLOR_CRIMSON = (255, 0, 60)
COLOR_CORE = (10, 10, 14)
COLOR_MAGENTA = (238, 18, 224)
COLOR_CYAN = (0, 240, 255)

# Reference grid crop specs: (box, extra_hole_seeds, barrier_val, barrier_sat, seal_k)
CROP_SPECS_1 = {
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

CROP_SPECS_4 = {
    "alias_badge": ((112, 138, 184, 196), [(0.50, 0.50)], 44, 16, 5),
    "copy_badge": ((518, 138, 588, 196), None, 44, 16, 5),
    "cell": ((222, 62, 392, 198), None, 48, 18, 5),
    "grab": ((52, 256, 178, 372), None, 58, 22, 3),
    "grabbing": ((276, 252, 402, 364), None, 58, 22, 3),
    "col_resize": ((34, 434, 196, 550), None, 54, 20, 3),
    "row_resize": ((232, 430, 392, 550), None, 54, 20, 3),
    "zoom_in": ((644, 432, 786, 552), [(0.32, 0.34), (0.52, 0.34), (0.32, 0.52), (0.52, 0.52)], 54, 20, 3),
    "zoom_out": ((240, 604, 384, 714), [(0.42, 0.32), (0.42, 0.52)], 54, 20, 3),
}


def _extract_from_ref(ref_img, name, box, extra_seeds=None, barrier_val=46, barrier_sat=18, seal_k=3):
    """Extract a solid foreground sprite from dark reference background."""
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

    bd = ImageDraw.Draw(barrier)
    if name == "text":
        bd.line([(20, h - 14), (w - 20, h - 14)], fill=255, width=4)
    elif name == "unavailable":
        bd.arc([10, 8, w - 10, h - 8], start=100, end=200, fill=255, width=4)
    elif name == "resize_ns":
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

    ext = Image.new("L", (w, h), 0)
    epx = ext.load()
    for y in range(h):
        for x in range(w):
            if visited[y * w + x]:
                epx[x, y] = 255
    edpx = (ext.filter(ImageFilter.MaxFilter(seal_k)) if seal_k >= 3 else ext).load()

    for y in range(h):
        for x in range(w):
            if visited[y * w + x] or (edpx[x, y] > 0 and bpx[x, y] == 0):
                px[x, y] = (0, 0, 0, 0)

    # Patch out tiny reference target crosshair dots printed in image_4.png
    _patch_target_dot(crop, name)

    bb = crop.getbbox()
    return crop.crop(bb) if bb else crop


def _patch_target_dot(img, name):
    """Remove the small reference hotspot crosshair dot printed in image_4.png."""
    w, h = img.size
    d = ImageDraw.Draw(img)
    if name == "cell":
        cx, cy = w // 2, h // 2 + 2
        d.ellipse([cx - 11, cy - 11, cx + 11, cy + 11], fill=(10, 10, 14, 255))
    elif name == "grab":
        cx, cy = int(w * 0.50), int(h * 0.62)
        d.ellipse([cx - 10, cy - 10, cx + 10, cy + 10], fill=(242, 16, 62, 255))
    elif name == "grabbing":
        cx, cy = int(w * 0.53), int(h * 0.56)
        d.ellipse([cx - 10, cy - 10, cx + 10, cy + 10], fill=(224, 14, 58, 255))
    elif name == "col_resize":
        cx, cy = int(w * 0.50), int(h * 0.55)
        d.rectangle([cx - 5, cy - 10, cx + 5, cy + 10], fill=(10, 10, 14, 255))
    elif name == "row_resize":
        cx, cy = int(w * 0.50), int(h * 0.51)
        d.rectangle([cx - 10, cy - 4, cx + 10, cy + 4], fill=(10, 10, 14, 255))
    elif name == "zoom_in":
        cx, cy = int(w * 0.43), int(h * 0.41)
        d.ellipse([cx - 8, cy - 8, cx + 8, cy + 8], fill=(10, 10, 14, 255))


def _sharpen_alpha(img, low_cut=26, high_solid=165):
    """Sharpen alpha edges so cursors stay crisp on both light and dark UIs."""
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
    return _sharpen_alpha(canvas)


def _anchor_tip_topleft(img):
    """Return top-left-most solid pixel coordinate."""
    px = img.load()
    w, h = img.size
    for y in range(h):
        for x in range(w):
            if px[x, y][3] > 160:
                return x, y
    return 0, 0


def _apply_row_glitch(img, seed, bands=2, min_shift=1, max_shift=2, protected_rows=None):
    """Apply subtle horizontal scanline jitter on a 32x32 frame."""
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


# --- Procedural Cyber Glitch Renderers for Shapes Not in Image Grids ---

def _ss_canvas():
    return Image.new("L", (SS_SIZE, SS_SIZE), 0)


def _downsample_mask(mask_img, low=60, high=165):
    small = mask_img.resize((CURSOR_SIZE, CURSOR_SIZE), Image.Resampling.LANCZOS)
    px = small.load()
    out = Image.new("L", (CURSOR_SIZE, CURSOR_SIZE), 0)
    opx = out.load()
    for y in range(CURSOR_SIZE):
        for x in range(CURSOR_SIZE):
            val = px[x, y]
            if val >= high:
                opx[x, y] = 255
            elif val > low:
                opx[x, y] = int((val - low) * 255 / (high - low))
    return out


def _shift_mask(mask_img, dx, dy=0):
    out = Image.new("L", (CURSOR_SIZE, CURSOR_SIZE), 0)
    src, dst = mask_img.load(), out.load()
    for y in range(CURSOR_SIZE):
        sy = y - dy
        if 0 <= sy < CURSOR_SIZE:
            for x in range(CURSOR_SIZE):
                sx = x - dx
                if 0 <= sx < CURSOR_SIZE:
                    dst[x, y] = src[sx, sy]
    return out


def _lerp_color(c1, c2, t):
    t = max(0.0, min(1.0, t))
    return (
        int(c1[0] + (c2[0] - c1[0]) * t),
        int(c1[1] + (c2[1] - c1[1]) * t),
        int(c1[2] + (c2[2] - c1[2]) * t),
    )


def _apply_procedural_glitch(shape_mask, color_fn, seed, tear_rows=None, protected_rows=None):
    rng = random.Random(seed)
    left_1 = _shift_mask(shape_mask, -1, 0)
    right_1 = _shift_mask(shape_mask, 1, 0)
    s_px, l_px, r_px = shape_mask.load(), left_1.load(), right_1.load()

    base = Image.new("RGBA", (CURSOR_SIZE, CURSOR_SIZE), (0, 0, 0, 0))
    b_px = base.load()
    for y in range(CURSOR_SIZE):
        for x in range(CURSOR_SIZE):
            sa = s_px[x, y]
            if sa > 110:
                r, g, b = color_fn(x, y, rng)
                b_px[x, y] = (r, g, b, sa)
            elif l_px[x, y] > 60:
                b_px[x, y] = (COLOR_MAGENTA[0], COLOR_MAGENTA[1], COLOR_MAGENTA[2], l_px[x, y])
            elif r_px[x, y] > 60:
                b_px[x, y] = (COLOR_CYAN[0], COLOR_CYAN[1], COLOR_CYAN[2], r_px[x, y])

    if not tear_rows:
        return base

    out = Image.new("RGBA", (CURSOR_SIZE, CURSOR_SIZE), (0, 0, 0, 0))
    opx = out.load()
    protected = set(protected_rows or ())
    for y in range(CURSOR_SIZE):
        dx = 0 if y in protected else tear_rows.get(y, 0)
        for x in range(CURSOR_SIZE):
            sx = x - dx
            if 0 <= sx < CURSOR_SIZE:
                opx[x, y] = b_px[sx, y]
    return out


def _get_pointer_sprite(sprites):
    """Load pointer.png if present (without modifying it), else normal from image_1.png."""
    for candidate in (
        os.path.join(SCRIPT_DIR, "pointer.png"),
        os.path.join(OUTPUT_DIR, "pointer.png"),
    ):
        if os.path.exists(candidate):
            img = Image.open(candidate).convert("RGBA")
            bb = img.getbbox()
            return img.crop(bb) if bb else img
    return sprites["normal"]


def _make_pointer_base(ptr_sprite, size):
    """Scale pointer sprite cleanly and pin its top-left tip at (0, 0)."""
    img = _place_on_canvas(ptr_sprite, size, size, anchor="topleft", offset=(0, 0))
    tx, ty = _anchor_tip_topleft(img)
    if tx != 0 or ty != 0:
        shifted = Image.new("RGBA", (CURSOR_SIZE, CURSOR_SIZE), (0, 0, 0, 0))
        shifted.alpha_composite(img.crop((tx, ty, CURSOR_SIZE, CURSOR_SIZE)), (0, 0))
        img = shifted
    px = img.load()
    px[0, 0] = (255, 0, 60, 255)
    return img


def _make_help_cur(ptr_sprite):
    """8. help.cur - Mini pointer + cyber '?' badge, hotspot (0, 0)."""
    ptr = _make_pointer_base(ptr_sprite, 21)

    shape = _ss_canvas()
    d = ImageDraw.Draw(shape)
    # '?' badge around (23, 22)
    d.arc([18 * SS_SCALE, 14 * SS_SCALE, 28 * SS_SCALE, 23 * SS_SCALE], start=185, end=40, fill=255, width=3 * SS_SCALE)
    d.line([(26 * SS_SCALE, 19 * SS_SCALE), (23 * SS_SCALE, 23 * SS_SCALE), (23 * SS_SCALE, 25 * SS_SCALE)], fill=255, width=3 * SS_SCALE)
    d.ellipse([21.5 * SS_SCALE, 27 * SS_SCALE, 24.5 * SS_SCALE, 30 * SS_SCALE], fill=255)

    mask = _downsample_mask(shape)

    def color_fn(x, y, rng):
        return _lerp_color(COLOR_CRIMSON, COLOR_CORE, max(0.0, (y - 16) / 15.0))

    badge = _apply_procedural_glitch(mask, color_fn, seed=808, tear_rows={20: 1, 24: -1}, protected_rows={0, 1})
    return Image.alpha_composite(badge, ptr), (0, 0)


def _make_handwriting_cur():
    """9. handwriting.cur - Angled stylus pen nib, tip at bottom-left (0, 31)."""
    shape = _ss_canvas()
    core = _ss_canvas()
    ds, dc = ImageDraw.Draw(shape), ImageDraw.Draw(core)

    def pt(x, y):
        return (x * SS_SCALE, y * SS_SCALE)

    # Diagonal pen pointing to (0.5, 31.2)
    ds.polygon(
        [
            pt(0.4, 31.4),
            pt(3.0, 24.0),
            pt(22.5, 4.5),
            pt(27.5, 9.5),
            pt(8.0, 29.0),
        ],
        fill=255,
    )
    # Pen collar notch + nib split
    dc.polygon([pt(4.5, 25.0), pt(17.5, 12.0), pt(20.0, 14.5), pt(7.0, 27.5)], fill=255)

    s_mask = _downsample_mask(shape)
    c_mask = _downsample_mask(core)
    c_px = c_mask.load()

    def color_fn(x, y, rng):
        if c_px[x, y] > 120:
            return COLOR_CORE
        t = y / 31.0
        return _lerp_color(COLOR_CRIMSON, (200, 0, 50), t * 0.5)

    img = _apply_procedural_glitch(s_mask, color_fn, seed=909, tear_rows={12: -2, 20: 2}, protected_rows={30, 31})
    px = img.load()
    px[0, 31] = (255, 0, 60, 255)
    return img, (0, 31)


def _make_alternate_cur():
    """10. alternate.cur - Straight upward arrow, top tip at (16, 0)."""
    shape = _ss_canvas()
    ds = ImageDraw.Draw(shape)

    def pt(x, y):
        return (x * SS_SCALE, y * SS_SCALE)

    ds.polygon(
        [
            pt(16.0, 0.3),
            pt(24.5, 11.0),
            pt(19.0, 11.0),
            pt(19.0, 27.5),
            pt(13.0, 27.5),
            pt(13.0, 11.0),
            pt(7.5, 11.0),
        ],
        fill=255,
    )
    s_mask = _downsample_mask(shape)

    def color_fn(x, y, rng):
        return _lerp_color(COLOR_CRIMSON, COLOR_CORE, max(0.0, (y - 6.0) / 18.0))

    img = _apply_procedural_glitch(s_mask, color_fn, seed=1010, tear_rows={13: -2, 20: 2}, protected_rows={0, 1})
    px = img.load()
    px[16, 0] = (255, 0, 60, 255)
    return img, (16, 0)


def _make_location_cur():
    """11. location.cur - Cyber map pin, bottom tip at (16, 31)."""
    shape = _ss_canvas()
    ds = ImageDraw.Draw(shape)

    cx, cy = 16.0 * SS_SCALE, 11.0 * SS_SCALE
    r = 8.2 * SS_SCALE
    ds.ellipse([cx - r, cy - r, cx + r, cy + r], fill=255)
    ds.polygon([(cx - r * 0.92, cy + 2.5 * SS_SCALE), (cx + r * 0.92, cy + 2.5 * SS_SCALE), (cx, 31.4 * SS_SCALE)], fill=255)
    hr = 3.2 * SS_SCALE
    ds.ellipse([cx - hr, cy - hr, cx + hr, cy + hr], fill=0)

    s_mask = _downsample_mask(shape)

    def color_fn(x, y, rng):
        return _lerp_color(COLOR_CRIMSON, COLOR_CORE, max(0.0, (y - 8.0) / 20.0))

    img = _apply_procedural_glitch(s_mask, color_fn, seed=1111, tear_rows={12: -2, 22: 2}, protected_rows={30, 31})
    px = img.load()
    px[16, 31] = (255, 0, 60, 255)
    return img, (16, 31)


def _make_person_cur():
    """12. person.cur - User silhouette centered at (16, 16)."""
    shape = _ss_canvas()
    ds = ImageDraw.Draw(shape)

    cx = 16.0 * SS_SCALE
    # Head
    ds.ellipse([cx - 4.8 * SS_SCALE, 5.0 * SS_SCALE, cx + 4.8 * SS_SCALE, 14.6 * SS_SCALE], fill=255)
    # Shoulders / torso
    ds.pieslice([cx - 10.0 * SS_SCALE, 16.0 * SS_SCALE, cx + 10.0 * SS_SCALE, 37.0 * SS_SCALE], start=180, end=360, fill=255)
    # Trim bottom cleanly at y=27
    ds.rectangle([0, int(27.0 * SS_SCALE), SS_SIZE, SS_SIZE], fill=0)

    s_mask = _downsample_mask(shape)

    def color_fn(x, y, rng):
        return _lerp_color(COLOR_CRIMSON, COLOR_CORE, max(0.0, (y - 8.0) / 18.0))

    img = _apply_procedural_glitch(s_mask, color_fn, seed=1212, tear_rows={11: 2, 20: -2})
    return img, (16, 16)


def _make_unavailable_badge(size=32, hs=(16, 16), ring_out=11.8, ring_in=8.2, slash_w=2.8, glitch=True):
    """Build a crisp 8x-supersampled slashed-circle cursor or badge."""
    scale = 8
    hi = size * scale
    cx, cy = (size / 2.0) * scale, (size / 2.0) * scale

    ring_m = Image.new("L", (hi, hi), 0)
    dr = ImageDraw.Draw(ring_m)
    ro, ri = ring_out * scale, ring_in * scale
    dr.ellipse([cx - ro, cy - ro, cx + ro, cy + ro], fill=255)
    dr.ellipse([cx - ri, cy - ri, cx + ri, cy + ri], fill=0)
    d_off = (ring_out - 1.4) * 0.707 * scale
    dr.line([(cx - d_off, cy + d_off), (cx + d_off, cy - d_off)], fill=255, width=int(slash_w * scale))

    rgba = Image.new("RGBA", (hi, hi), (0, 0, 0, 0))
    ca_off = max(4, int(round(1.25 * (size / 32.0) * scale)))

    def layer_from_mask(mask, col_or_fn, dx=0):
        lay = Image.new("RGBA", (hi, hi), (0, 0, 0, 0))
        if callable(col_or_fn):
            grad = Image.new("RGBA", (hi, hi), (0, 0, 0, 0))
            gpx = grad.load()
            for y in range(hi):
                col = col_or_fn(y)
                for x in range(hi):
                    gpx[x, y] = col + (255,)
            grad.putalpha(mask)
            lay.alpha_composite(grad, (dx, 0))
        else:
            fill = Image.new("RGBA", (hi, hi), col_or_fn + (255,))
            fill.putalpha(mask)
            lay.alpha_composite(fill, (dx, 0))
        return lay

    def grad_fn(y):
        t = (y - (size * 0.25) * scale) / ((size * 0.45) * scale)
        return _lerp_color(COLOR_CRIMSON, COLOR_CORE, t)

    rgba = Image.alpha_composite(rgba, layer_from_mask(ring_m, COLOR_MAGENTA, dx=-ca_off))
    rgba = Image.alpha_composite(rgba, layer_from_mask(ring_m, COLOR_CYAN, dx=ca_off))
    rgba = Image.alpha_composite(rgba, layer_from_mask(ring_m, grad_fn))

    small = rgba.resize((size, size), Image.Resampling.LANCZOS)
    small = _sharpen_alpha(small, low_cut=18, high_solid=195)
    if glitch and size == CURSOR_SIZE:
        small = _apply_row_glitch(small, seed=707, bands=2, min_shift=1, max_shift=2, protected_rows={16})
    return small, hs


def _make_no_drop_cur(ptr_sprite):
    """20. no-drop.cur - Pointer with crisp slashed-circle badge, hotspot (0, 0)."""
    ptr = _make_pointer_base(ptr_sprite, 21)
    badge, _ = _make_unavailable_badge(size=14, hs=(7, 7), ring_out=5.4, ring_in=3.3, slash_w=1.5, glitch=False)
    canvas = Image.new("RGBA", (CURSOR_SIZE, CURSOR_SIZE), (0, 0, 0, 0))
    canvas.alpha_composite(badge, (17, 17))
    canvas.alpha_composite(ptr, (0, 0))
    return canvas, (0, 0)


def _make_row_resize_cur():
    """26. row-resize.cur - Crisp horizontal split bar + up/down arrows matching image_4.png."""
    scale = 8
    hi = CURSOR_SIZE * scale
    cx, cy = 16.0 * scale, 16.0 * scale

    def pt(x, y):
        return (cx + x * scale, cy + y * scale)

    crim_m = Image.new("L", (hi, hi), 0)
    dark_m = Image.new("L", (hi, hi), 0)
    dc, dd = ImageDraw.Draw(crim_m), ImageDraw.Draw(dark_m)

    # Top horizontal bar (crimson) & top arrow
    dc.rectangle([pt(-11.5, -2.8), pt(11.5, -0.7)], fill=255)
    dc.polygon([pt(0, -12.8), pt(5.0, -7.2), pt(1.8, -7.2), pt(1.8, -2.5), pt(-1.8, -2.5), pt(-1.8, -7.2), pt(-5.0, -7.2)], fill=255)

    # Bottom horizontal bar (dark #0A0A0E) & bottom arrow
    dd.rectangle([pt(-11.5, 0.7), pt(11.5, 2.8)], fill=255)
    dd.polygon([pt(0, 12.8), pt(5.0, 7.2), pt(1.8, 7.2), pt(1.8, 2.5), pt(-1.8, 2.5), pt(-1.8, 7.2), pt(-5.0, 7.2)], fill=255)

    both_m = Image.new("L", (hi, hi), 0)
    both_m.paste(255, mask=crim_m)
    both_m.paste(255, mask=dark_m)

    rgba = Image.new("RGBA", (hi, hi), (0, 0, 0, 0))
    ca_off = int(1.3 * scale)

    def solid_layer(mask, col, dx=0):
        lay = Image.new("RGBA", (hi, hi), (0, 0, 0, 0))
        fill = Image.new("RGBA", (hi, hi), col + (255,))
        fill.putalpha(mask)
        lay.alpha_composite(fill, (dx, 0))
        return lay

    rgba = Image.alpha_composite(rgba, solid_layer(both_m, COLOR_MAGENTA, dx=-ca_off))
    rgba = Image.alpha_composite(rgba, solid_layer(both_m, COLOR_CYAN, dx=ca_off))
    rgba = Image.alpha_composite(rgba, solid_layer(crim_m, COLOR_CRIMSON))
    rgba = Image.alpha_composite(rgba, solid_layer(dark_m, COLOR_CORE))

    small = rgba.resize((CURSOR_SIZE, CURSOR_SIZE), Image.Resampling.LANCZOS)
    return _sharpen_alpha(small, low_cut=18, high_solid=195), (16, 16)


def _make_cell_cur():
    """21. cell.cur - Crisp symmetrical thick '+' crosshair matching CELL SELECT in image_4.png."""
    scale = 8
    hi = CURSOR_SIZE * scale
    cx, cy = 16.0 * scale, 16.0 * scale

    arm, thick = 12.2 * scale, 3.0 * scale
    cross_m = Image.new("L", (hi, hi), 0)
    d = ImageDraw.Draw(cross_m)
    d.rectangle([cx - arm, cy - thick, cx + arm, cy + thick], fill=255)
    d.rectangle([cx - thick, cy - arm, cx + thick, cy + arm], fill=255)

    rgba = Image.new("RGBA", (hi, hi), (0, 0, 0, 0))
    ca_off = int(1.35 * scale)

    def layer_from_mask(mask, col_or_fn, dx=0):
        lay = Image.new("RGBA", (hi, hi), (0, 0, 0, 0))
        if callable(col_or_fn):
            grad = Image.new("RGBA", (hi, hi), (0, 0, 0, 0))
            gpx = grad.load()
            for y in range(hi):
                col = col_or_fn(y)
                for x in range(hi):
                    gpx[x, y] = col + (255,)
            grad.putalpha(mask)
            lay.alpha_composite(grad, (dx, 0))
        else:
            fill = Image.new("RGBA", (hi, hi), col_or_fn + (255,))
            fill.putalpha(mask)
            lay.alpha_composite(fill, (dx, 0))
        return lay

    def cell_grad(y):
        # Bright crimson top cap fading smoothly into deep #0A0A0E core
        t = (y - 5.0 * scale) / (10.0 * scale)
        return _lerp_color(COLOR_CRIMSON, COLOR_CORE, t)

    rgba = Image.alpha_composite(rgba, layer_from_mask(cross_m, COLOR_MAGENTA, dx=-ca_off))
    rgba = Image.alpha_composite(rgba, layer_from_mask(cross_m, COLOR_CYAN, dx=ca_off))
    rgba = Image.alpha_composite(rgba, layer_from_mask(cross_m, cell_grad))

    small = rgba.resize((CURSOR_SIZE, CURSOR_SIZE), Image.Resampling.LANCZOS)
    small = _sharpen_alpha(small, low_cut=18, high_solid=195)
    return _apply_row_glitch(small, seed=2101, bands=2, min_shift=1, max_shift=1, protected_rows={15, 16}), (16, 16)


def _make_move_cur(center_dot=False):
    """17/24. move.cur & all-scroll.cur - Crisp symmetrical 4-way arrow matching image_1/RESIZE."""
    scale = 8
    hi = CURSOR_SIZE * scale
    cx, cy = 16.0 * scale, 16.0 * scale

    def pt(x, y):
        return (cx + x * scale, cy + y * scale)

    length, head_len, head_w, shaft_w = 12.8, 5.0, 4.8, 1.7

    # Crimson upper + left arms; dark #0A0A0E lower + right arms + center
    crim_m = Image.new("L", (hi, hi), 0)
    dark_m = Image.new("L", (hi, hi), 0)
    dc, dd = ImageDraw.Draw(crim_m), ImageDraw.Draw(dark_m)

    # North arm (crimson)
    dc.polygon([pt(0, -length), pt(head_w, -length + head_len), pt(shaft_w, -length + head_len),
                pt(shaft_w, 0), pt(-shaft_w, 0), pt(-shaft_w, -length + head_len), pt(-head_w, -length + head_len)], fill=255)
    # West arm (crimson)
    dc.polygon([pt(-length, 0), pt(-length + head_len, -head_w), pt(-length + head_len, -shaft_w),
                pt(0, -shaft_w), pt(0, shaft_w), pt(-length + head_len, shaft_w), pt(-length + head_len, head_w)], fill=255)
    # South arm (dark #0A0A0E)
    dd.polygon([pt(0, length), pt(head_w, length - head_len), pt(shaft_w, length - head_len),
                pt(shaft_w, -0.5), pt(-shaft_w, -0.5), pt(-shaft_w, length - head_len), pt(-head_w, length - head_len)], fill=255)
    # East arm (dark #0A0A0E)
    dd.polygon([pt(length, 0), pt(length - head_len, -head_w), pt(length - head_len, -shaft_w),
                pt(-0.5, -shaft_w), pt(-0.5, shaft_w), pt(length - head_len, shaft_w), pt(length - head_len, head_w)], fill=255)

    both_m = Image.new("L", (hi, hi), 0)
    both_m.paste(255, mask=crim_m)
    both_m.paste(255, mask=dark_m)

    rgba = Image.new("RGBA", (hi, hi), (0, 0, 0, 0))
    ca_off = int(1.3 * scale)

    def solid_layer(mask, col, dx=0):
        lay = Image.new("RGBA", (hi, hi), (0, 0, 0, 0))
        fill = Image.new("RGBA", (hi, hi), col + (255,))
        fill.putalpha(mask)
        lay.alpha_composite(fill, (dx, 0))
        return lay

    rgba = Image.alpha_composite(rgba, solid_layer(both_m, COLOR_MAGENTA, dx=-ca_off))
    rgba = Image.alpha_composite(rgba, solid_layer(both_m, COLOR_CYAN, dx=ca_off))
    rgba = Image.alpha_composite(rgba, solid_layer(crim_m, COLOR_CRIMSON))
    rgba = Image.alpha_composite(rgba, solid_layer(dark_m, COLOR_CORE))

    if center_dot:
        dot_lay = Image.new("RGBA", (hi, hi), (0, 0, 0, 0))
        dd_lay = ImageDraw.Draw(dot_lay)
        r_ring, r_in = 2.8 * scale, 1.7 * scale
        dd_lay.ellipse([cx - r_ring, cy - r_ring, cx + r_ring, cy + r_ring], fill=COLOR_CORE + (255,))
        dd_lay.ellipse([cx - r_in, cy - r_in, cx + r_in, cy + r_in], fill=COLOR_CRIMSON + (255,))
        rgba = Image.alpha_composite(rgba, dot_lay)

    small = rgba.resize((CURSOR_SIZE, CURSOR_SIZE), Image.Resampling.LANCZOS)
    return _sharpen_alpha(small, low_cut=18, high_solid=195), (16, 16)


def _make_all_scroll_cur(sprites):
    """24. all-scroll.cur - 4-way arrows with center dot, hotspot (16, 16)."""
    return _make_move_cur(center_dot=True)


def _make_zoom_cur(is_in=True):
    """
    27/28. zoom-in.cur / zoom-out.cur - Matches image_4.png:
    smooth crimson-to-black ring, detached pill handle, transparent lens,
    and dark-cored + / - with neon magenta/cyan aberration at (13, 13).
    """
    scale = 8
    hi = CURSOR_SIZE * scale  # 256x256 supersampled for smooth LANCZOS curves
    rgba = Image.new("RGBA", (hi, hi), (0, 0, 0, 0))

    cx, cy = 12.8 * scale, 12.8 * scale
    r_out, r_in = 9.2 * scale, 6.2 * scale

    # Helper to paint an antialiased RGB layer from an L mask
    def layer_from_mask(mask, color_or_fn, dx=0, dy=0):
        lay = Image.new("RGBA", (hi, hi), (0, 0, 0, 0))
        if callable(color_or_fn):
            grad = Image.new("RGBA", (hi, hi), (0, 0, 0, 0))
            gpx = grad.load()
            for y in range(hi):
                col = color_or_fn(y)
                for x in range(hi):
                    gpx[x, y] = col + (255,)
            grad.putalpha(mask)
            lay.alpha_composite(grad, (dx, dy))
        else:
            solid = Image.new("RGBA", (hi, hi), color_or_fn + (255,))
            solid.putalpha(mask)
            lay.alpha_composite(solid, (dx, dy))
        return lay

    # 1. Ring + detached pill handle mask
    ring_m = Image.new("L", (hi, hi), 0)
    dr = ImageDraw.Draw(ring_m)
    dr.ellipse([cx - r_out, cy - r_out, cx + r_out, cy + r_out], fill=255)
    dr.ellipse([cx - r_in, cy - r_in, cx + r_in, cy + r_in], fill=0)

    # Detached rounded pill handle from (20.5, 20.5) to (27.8, 27.8)
    h0, h1 = (20.8 * scale, 20.8 * scale), (27.6 * scale, 27.6 * scale)
    hw = int(3.8 * scale)
    dr.line([h0, h1], fill=255, width=hw)
    hr = hw / 2.0
    dr.ellipse([h0[0] - hr, h0[1] - hr, h0[0] + hr, h0[1] + hr], fill=255)
    dr.ellipse([h1[0] - hr, h1[1] - hr, h1[0] + hr, h1[1] + hr], fill=255)

    # 2. '+' or '-' mask inside transparent lens
    sym_m = Image.new("L", (hi, hi), 0)
    ds = ImageDraw.Draw(sym_m)
    arm, thick = 4.0 * scale, 1.35 * scale
    ds.rectangle([cx - arm, cy - thick, cx + arm, cy + thick], fill=255)
    if is_in:
        ds.rectangle([cx - thick, cy - arm, cx + thick, cy + arm], fill=255)

    # Dark core inside '+' / '-' center
    sym_core = Image.new("L", (hi, hi), 0)
    dc = ImageDraw.Draw(sym_core)
    if is_in:
        dc.polygon([(cx, cy - 2.3 * scale), (cx + 2.3 * scale, cy), (cx, cy + 2.3 * scale), (cx - 2.3 * scale, cy)], fill=255)
    else:
        dc.ellipse([cx - 1.5 * scale, cy - 1.5 * scale, cx + 1.5 * scale, cy + 1.5 * scale], fill=255)

    ca_off = int(1.25 * scale)
    # Chromatic aberration halos behind ring & symbol
    rgba = Image.alpha_composite(rgba, layer_from_mask(ring_m, COLOR_MAGENTA, dx=-ca_off, dy=0))
    rgba = Image.alpha_composite(rgba, layer_from_mask(ring_m, COLOR_CYAN, dx=ca_off, dy=0))
    rgba = Image.alpha_composite(rgba, layer_from_mask(sym_m, COLOR_MAGENTA, dx=-ca_off, dy=0))
    rgba = Image.alpha_composite(rgba, layer_from_mask(sym_m, COLOR_CYAN, dx=ca_off, dy=0))

    # Main ring + handle gradient (crimson top -> dark #0A0A0E bottom)
    def ring_grad(y):
        t = (y - 4.5 * scale) / (15.5 * scale)
        return _lerp_color(COLOR_CRIMSON, COLOR_CORE, t)

    rgba = Image.alpha_composite(rgba, layer_from_mask(ring_m, ring_grad))
    rgba = Image.alpha_composite(rgba, layer_from_mask(sym_m, COLOR_CRIMSON))
    rgba = Image.alpha_composite(rgba, layer_from_mask(sym_core, COLOR_CORE))

    small = rgba.resize((CURSOR_SIZE, CURSOR_SIZE), Image.Resampling.LANCZOS)
    return _sharpen_alpha(small, low_cut=18, high_solid=195), (13, 13)


def _make_precision_cur():
    """6. precision.cur - Razor-sharp 8x-supersampled 4-pointed cyber crosshair, hotspot (16, 16)."""
    scale = 8
    hi = CURSOR_SIZE * scale
    cx, cy = 16.0 * scale, 16.0 * scale

    arm, w_mid, c_mid = 12.8 * scale, 2.2 * scale, 0.75 * scale
    blade_m = Image.new("L", (hi, hi), 0)
    core_m = Image.new("L", (hi, hi), 0)
    db, dc = ImageDraw.Draw(blade_m), ImageDraw.Draw(core_m)

    db.polygon([(cx, cy - arm), (cx + w_mid, cy), (cx, cy + arm), (cx - w_mid, cy)], fill=255)
    db.polygon([(cx - arm, cy), (cx, cy - w_mid), (cx + arm, cy), (cx, cy + w_mid)], fill=255)

    dc.polygon([(cx, cy - arm * 0.80), (cx + c_mid, cy), (cx, cy + arm * 0.80), (cx - c_mid, cy)], fill=255)
    dc.polygon([(cx - arm * 0.80, cy), (cx, cy - c_mid), (cx + arm * 0.80, cy), (cx, cy + c_mid)], fill=255)

    def solid_layer(mask, col, dx=0):
        lay = Image.new("RGBA", (hi, hi), (0, 0, 0, 0))
        fill = Image.new("RGBA", (hi, hi), col + (255,))
        fill.putalpha(mask)
        lay.alpha_composite(fill, (dx, 0))
        return lay

    ca_off = int(1.3 * scale)
    rgba = Image.new("RGBA", (hi, hi), (0, 0, 0, 0))
    rgba = Image.alpha_composite(rgba, solid_layer(blade_m, COLOR_MAGENTA, dx=-ca_off))
    rgba = Image.alpha_composite(rgba, solid_layer(blade_m, COLOR_CYAN, dx=ca_off))
    rgba = Image.alpha_composite(rgba, solid_layer(blade_m, COLOR_CRIMSON))
    rgba = Image.alpha_composite(rgba, solid_layer(core_m, COLOR_CORE))

    small = rgba.resize((CURSOR_SIZE, CURSOR_SIZE), Image.Resampling.LANCZOS)
    small = _sharpen_alpha(small, low_cut=18, high_solid=195)
    return _apply_row_glitch(small, seed=606, bands=2, min_shift=1, max_shift=2, protected_rows={16}), (16, 16)


def _make_copy_cur(ptr_sprite):
    """19. copy.cur - Pointer with crisp 8x-supersampled '+' badge, hotspot (0, 0)."""
    ptr = _make_pointer_base(ptr_sprite, 21)

    scale = 8
    sz = 14
    hi = sz * scale
    cx, cy = 7.0 * scale, 7.0 * scale

    badge_m = Image.new("L", (hi, hi), 0)
    plus_m = Image.new("L", (hi, hi), 0)
    db, dp = ImageDraw.Draw(badge_m), ImageDraw.Draw(plus_m)

    r = 5.4 * scale
    db.ellipse([cx - r, cy - r, cx + r, cy + r], fill=255)
    arm, thick = 3.2 * scale, 0.95 * scale
    dp.rectangle([cx - arm, cy - thick, cx + arm, cy + thick], fill=255)
    dp.rectangle([cx - thick, cy - arm, cx + thick, cy + arm], fill=255)

    def solid_layer(mask, col, dx=0):
        lay = Image.new("RGBA", (hi, hi), (0, 0, 0, 0))
        fill = Image.new("RGBA", (hi, hi), col + (255,))
        fill.putalpha(mask)
        lay.alpha_composite(fill, (dx, 0))
        return lay

    ca_off = int(0.8 * scale)
    rgba = Image.new("RGBA", (hi, hi), (0, 0, 0, 0))
    rgba = Image.alpha_composite(rgba, solid_layer(badge_m, COLOR_MAGENTA, dx=-ca_off))
    rgba = Image.alpha_composite(rgba, solid_layer(badge_m, COLOR_CYAN, dx=ca_off))
    rgba = Image.alpha_composite(rgba, solid_layer(badge_m, COLOR_CORE))
    rgba = Image.alpha_composite(rgba, solid_layer(plus_m, COLOR_CRIMSON))

    badge = _sharpen_alpha(rgba.resize((sz, sz), Image.Resampling.LANCZOS), low_cut=18, high_solid=195)
    canvas = Image.new("RGBA", (CURSOR_SIZE, CURSOR_SIZE), (0, 0, 0, 0))
    canvas.alpha_composite(badge, (17, 17))
    canvas.alpha_composite(ptr, (0, 0))
    return canvas, (0, 0)


def _make_grab_cur():
    """22. grab.cur - Crisp 8x-supersampled open flat hand matching GRAB in image_4.png, hotspot (16, 16)."""
    scale = 8
    hi = CURSOR_SIZE * scale
    hand_m = Image.new("L", (hi, hi), 0)
    crease_m = Image.new("L", (hi, hi), 0)
    dh, dc = ImageDraw.Draw(hand_m), ImageDraw.Draw(crease_m)

    def pill(draw, x0, y0, x1, y1, r):
        draw.line([(x0 * scale, y0 * scale), (x1 * scale, y1 * scale)], fill=255, width=int(2 * r * scale))
        for px, py in ((x0, y0), (x1, y1)):
            draw.ellipse([(px - r) * scale, (py - r) * scale, (px + r) * scale, (py + r) * scale], fill=255)

    # 4 upright fingers + angled thumb + solid palm
    pill(dh, 11.5, 6.2, 11.5, 16.0, 1.75)   # Index
    pill(dh, 15.2, 4.8, 15.2, 16.0, 1.75)   # Middle
    pill(dh, 18.9, 6.0, 18.9, 16.0, 1.70)   # Ring
    pill(dh, 22.4, 8.8, 22.4, 17.5, 1.55)   # Pinky
    pill(dh, 6.5, 14.5, 10.5, 20.5, 1.75)   # Thumb
    dh.rounded_rectangle([9.5 * scale, 13.5 * scale, 24.0 * scale, 26.8 * scale], radius=3.5 * scale, fill=255)

    # Subtle dark finger separation creases
    for cx in (13.35, 17.05, 20.65):
        dc.line([(cx * scale, 8.2 * scale), (cx * scale, 15.2 * scale)], fill=255, width=int(0.8 * scale))

    def layer_from_mask(mask, col_or_fn, dx=0):
        lay = Image.new("RGBA", (hi, hi), (0, 0, 0, 0))
        if callable(col_or_fn):
            grad = Image.new("RGBA", (hi, hi), (0, 0, 0, 0))
            gpx = grad.load()
            for y in range(hi):
                col = col_or_fn(y)
                for x in range(hi):
                    gpx[x, y] = col + (255,)
            grad.putalpha(mask)
            lay.alpha_composite(grad, (dx, 0))
        else:
            fill = Image.new("RGBA", (hi, hi), col_or_fn + (255,))
            fill.putalpha(mask)
            lay.alpha_composite(fill, (dx, 0))
        return lay

    def palm_grad(y):
        t = max(0.0, (y - 16.0 * scale) / (13.0 * scale))
        return _lerp_color(COLOR_CRIMSON, (150, 0, 42), t)

    ca_off = int(1.3 * scale)
    rgba = Image.new("RGBA", (hi, hi), (0, 0, 0, 0))
    rgba = Image.alpha_composite(rgba, layer_from_mask(hand_m, COLOR_MAGENTA, dx=-ca_off))
    rgba = Image.alpha_composite(rgba, layer_from_mask(hand_m, COLOR_CYAN, dx=ca_off))
    rgba = Image.alpha_composite(rgba, layer_from_mask(hand_m, palm_grad))
    rgba = Image.alpha_composite(rgba, layer_from_mask(crease_m, COLOR_CORE))

    small = rgba.resize((CURSOR_SIZE, CURSOR_SIZE), Image.Resampling.LANCZOS)
    small = _sharpen_alpha(small, low_cut=18, high_solid=195)
    return _apply_row_glitch(small, seed=2201, bands=2, min_shift=1, max_shift=2, protected_rows={16}), (16, 16)


def _make_ns_resize_cur():
    """13. resize_ns.cur - Crisp 8x-supersampled vertical double arrow matching image_1/RESIZE."""
    scale = 8
    hi = CURSOR_SIZE * scale
    cx, cy = 16.0 * scale, 16.0 * scale

    def pt(x, y):
        return (cx + x * scale, cy + y * scale)

    length, head_len, head_w, shaft_w = 13.0, 5.4, 5.2, 1.9

    top_m = Image.new("L", (hi, hi), 0)
    bot_m = Image.new("L", (hi, hi), 0)
    ImageDraw.Draw(top_m).polygon(
        [
            pt(0, -length),
            pt(head_w, -length + head_len),
            pt(shaft_w, -length + head_len),
            pt(shaft_w, -0.7),
            pt(-shaft_w, -0.7),
            pt(-shaft_w, -length + head_len),
            pt(-head_w, -length + head_len),
        ],
        fill=255,
    )
    ImageDraw.Draw(bot_m).polygon(
        [
            pt(0, length),
            pt(head_w, length - head_len),
            pt(shaft_w, length - head_len),
            pt(shaft_w, 0.7),
            pt(-shaft_w, 0.7),
            pt(-shaft_w, length - head_len),
            pt(-head_w, length - head_len),
        ],
        fill=255,
    )

    both_m = Image.new("L", (hi, hi), 0)
    both_m.paste(255, mask=top_m)
    both_m.paste(255, mask=bot_m)

    rgba = Image.new("RGBA", (hi, hi), (0, 0, 0, 0))
    ca_off = int(1.3 * scale)

    def solid_layer(mask, col, dx=0):
        lay = Image.new("RGBA", (hi, hi), (0, 0, 0, 0))
        fill = Image.new("RGBA", (hi, hi), col + (255,))
        fill.putalpha(mask)
        lay.alpha_composite(fill, (dx, 0))
        return lay

    rgba = Image.alpha_composite(rgba, solid_layer(both_m, COLOR_MAGENTA, dx=-ca_off))
    rgba = Image.alpha_composite(rgba, solid_layer(both_m, COLOR_CYAN, dx=ca_off))
    rgba = Image.alpha_composite(rgba, solid_layer(top_m, COLOR_CRIMSON))
    rgba = Image.alpha_composite(rgba, solid_layer(bot_m, COLOR_CORE))

    small = rgba.resize((CURSOR_SIZE, CURSOR_SIZE), Image.Resampling.LANCZOS)
    return _sharpen_alpha(small, low_cut=18, high_solid=195), (16, 16)


def _make_busy_frames():
    """4. busy.ani - 12-frame 8x-supersampled rotating faceted octagonal cyber ring, hotspot (16, 16)."""
    scale = 8
    hi = CURSOR_SIZE * scale
    cx, cy = 16.0 * scale, 16.0 * scale
    sides = 8
    ca_off = int(1.35 * scale)
    frames = []

    for idx in range(12):
        angle_rad = math.radians(idx * 30.0)
        pulse = math.sin(math.radians(idx * 60.0)) * 0.45
        outer_r = (11.6 + pulse) * scale
        inner_r = (6.5 + pulse * 0.3) * scale

        ring_m = Image.new("L", (hi, hi), 0)
        crim_m = Image.new("L", (hi, hi), 0)
        dr = ImageDraw.Draw(ring_m)
        dc = ImageDraw.Draw(crim_m)

        outer_pts = []
        inner_pts = []
        for s in range(sides):
            a = angle_rad + s * (2.0 * math.pi / sides)
            outer_pts.append((cx + math.cos(a) * outer_r, cy + math.sin(a) * outer_r))
            inner_pts.append((cx + math.cos(a + 0.14) * inner_r, cy + math.sin(a + 0.14) * inner_r))
        dr.polygon(outer_pts, fill=255)
        dr.polygon(inner_pts, fill=0)

        # Faceted swirling crimson shards over #0A0A0E ring core
        for s in range(sides):
            a0 = angle_rad + s * (2.0 * math.pi / sides)
            a1 = a0 + (2.0 * math.pi / sides)
            mid_r = inner_r + (outer_r - inner_r) * 0.35
            dc.polygon(
                [
                    (cx + math.cos(a0) * outer_r, cy + math.sin(a0) * outer_r),
                    (cx + math.cos(a1) * outer_r, cy + math.sin(a1) * outer_r),
                    (cx + math.cos((a0 + a1) * 0.5 + 0.25) * mid_r, cy + math.sin((a0 + a1) * 0.5 + 0.25) * mid_r),
                ],
                fill=255,
            )

        # Keep crimson clipped inside ring_m
        crim_clipped = Image.new("L", (hi, hi), 0)
        crim_clipped.paste(crim_m, mask=ring_m)

        def solid_layer(mask, col, dx=0):
            lay = Image.new("RGBA", (hi, hi), (0, 0, 0, 0))
            fill = Image.new("RGBA", (hi, hi), col + (255,))
            fill.putalpha(mask)
            lay.alpha_composite(fill, (dx, 0))
            return lay

        rgba = Image.new("RGBA", (hi, hi), (0, 0, 0, 0))
        rgba = Image.alpha_composite(rgba, solid_layer(ring_m, COLOR_MAGENTA, dx=-ca_off))
        rgba = Image.alpha_composite(rgba, solid_layer(ring_m, COLOR_CYAN, dx=ca_off))
        rgba = Image.alpha_composite(rgba, solid_layer(ring_m, COLOR_CORE))
        rgba = Image.alpha_composite(rgba, solid_layer(crim_clipped, COLOR_CRIMSON))

        small = rgba.resize((CURSOR_SIZE, CURSOR_SIZE), Image.Resampling.LANCZOS)
        small = _sharpen_alpha(small, low_cut=18, high_solid=195)
        small = _apply_row_glitch(small, seed=400 + idx * 29, bands=2, min_shift=1, max_shift=2, protected_rows={16})
        frames.append(small)

    return frames, (16, 16)


def _make_ew_resize_cur():
    """14. resize_ew.cur - Crisp symmetrical horizontal double arrow matching image_1/RESIZE."""
    scale = 8
    hi = CURSOR_SIZE * scale
    cx, cy = 16.0 * scale, 16.0 * scale

    def pt(x, y):
        return (cx + x * scale, cy + y * scale)

    length, head_len, head_w, shaft_w = 13.0, 5.4, 5.2, 1.9

    # Left and right symmetrical arrowheads with clean center glitch gap
    left_m = Image.new("L", (hi, hi), 0)
    right_m = Image.new("L", (hi, hi), 0)
    ImageDraw.Draw(left_m).polygon(
        [
            pt(-length, 0),
            pt(-length + head_len, -head_w),
            pt(-length + head_len, -shaft_w),
            pt(-0.7, -shaft_w),
            pt(-0.7, shaft_w),
            pt(-length + head_len, shaft_w),
            pt(-length + head_len, head_w),
        ],
        fill=255,
    )
    ImageDraw.Draw(right_m).polygon(
        [
            pt(length, 0),
            pt(length - head_len, -head_w),
            pt(length - head_len, -shaft_w),
            pt(0.7, -shaft_w),
            pt(0.7, shaft_w),
            pt(length - head_len, shaft_w),
            pt(length - head_len, head_w),
        ],
        fill=255,
    )

    both_m = Image.new("L", (hi, hi), 0)
    both_m.paste(255, mask=left_m)
    both_m.paste(255, mask=right_m)

    rgba = Image.new("RGBA", (hi, hi), (0, 0, 0, 0))
    ca_off = int(1.3 * scale)

    def solid_layer(mask, col_or_fn, dx=0):
        lay = Image.new("RGBA", (hi, hi), (0, 0, 0, 0))
        if callable(col_or_fn):
            grad = Image.new("RGBA", (hi, hi), (0, 0, 0, 0))
            gpx = grad.load()
            for y in range(hi):
                col = col_or_fn(y)
                for x in range(hi):
                    gpx[x, y] = col + (255,)
            grad.putalpha(mask)
            lay.alpha_composite(grad, (dx, 0))
        else:
            fill = Image.new("RGBA", (hi, hi), col_or_fn + (255,))
            fill.putalpha(mask)
            lay.alpha_composite(fill, (dx, 0))
        return lay

    def ew_grad(y):
        # Upper half crimson fading smoothly into #0A0A0E lower half
        t = (y - 13.5 * scale) / (5.0 * scale)
        return _lerp_color(COLOR_CRIMSON, COLOR_CORE, t)

    rgba = Image.alpha_composite(rgba, solid_layer(both_m, COLOR_MAGENTA, dx=-ca_off))
    rgba = Image.alpha_composite(rgba, solid_layer(both_m, COLOR_CYAN, dx=ca_off))
    rgba = Image.alpha_composite(rgba, solid_layer(both_m, ew_grad))

    small = rgba.resize((CURSOR_SIZE, CURSOR_SIZE), Image.Resampling.LANCZOS)
    return _sharpen_alpha(small, low_cut=18, high_solid=195), (16, 16)


def _make_diag_resize_cur(nwse=True):
    """15/16. resize_nwse.cur / resize_nesw.cur - Crisp diagonal double arrows matching image_1/RESIZE."""
    scale = 8
    hi = CURSOR_SIZE * scale
    cx, cy = 16.0 * scale, 16.0 * scale
    angle_deg = -45.0 if nwse else 45.0
    rad = math.radians(angle_deg)
    ca, sa = math.cos(rad), math.sin(rad)

    def rot(lx, ly):
        return (cx + (lx * ca - ly * sa) * scale, cy + (lx * sa + ly * ca) * scale)

    length, head_len, head_w, shaft_w = 12.2, 5.2, 4.8, 1.8

    top_m = Image.new("L", (hi, hi), 0)
    bot_m = Image.new("L", (hi, hi), 0)
    ImageDraw.Draw(top_m).polygon(
        [
            rot(0, -length),
            rot(head_w, -length + head_len),
            rot(shaft_w, -length + head_len),
            rot(shaft_w, -0.8),
            rot(-shaft_w, -0.8),
            rot(-shaft_w, -length + head_len),
            rot(-head_w, -length + head_len),
        ],
        fill=255,
    )
    ImageDraw.Draw(bot_m).polygon(
        [
            rot(0, length),
            rot(head_w, length - head_len),
            rot(shaft_w, length - head_len),
            rot(shaft_w, 0.8),
            rot(-shaft_w, 0.8),
            rot(-shaft_w, length - head_len),
            rot(-head_w, length - head_len),
        ],
        fill=255,
    )

    both_m = Image.new("L", (hi, hi), 0)
    both_m.paste(255, mask=top_m)
    both_m.paste(255, mask=bot_m)

    rgba = Image.new("RGBA", (hi, hi), (0, 0, 0, 0))
    ca_off = int(1.3 * scale)

    def solid_layer(mask, col, dx=0):
        lay = Image.new("RGBA", (hi, hi), (0, 0, 0, 0))
        fill = Image.new("RGBA", (hi, hi), col + (255,))
        fill.putalpha(mask)
        lay.alpha_composite(fill, (dx, 0))
        return lay

    rgba = Image.alpha_composite(rgba, solid_layer(both_m, COLOR_MAGENTA, dx=-ca_off))
    rgba = Image.alpha_composite(rgba, solid_layer(both_m, COLOR_CYAN, dx=ca_off))
    rgba = Image.alpha_composite(rgba, solid_layer(top_m, COLOR_CRIMSON))
    rgba = Image.alpha_composite(rgba, solid_layer(bot_m, COLOR_CORE))

    small = rgba.resize((CURSOR_SIZE, CURSOR_SIZE), Image.Resampling.LANCZOS)
    return _sharpen_alpha(small, low_cut=18, high_solid=195), (16, 16)


def _load_all_sprites():
    sprites = {}
    if os.path.exists(REF_IMG1):
        ref1 = Image.open(REF_IMG1).convert("RGBA")
        for name, (box, seeds, bv, bs, sk) in CROP_SPECS_1.items():
            sprites[name] = _extract_from_ref(ref1, name, box, seeds, bv, bs, sk)
    if os.path.exists(REF_IMG4):
        ref4 = Image.open(REF_IMG4).convert("RGBA")
        for name, (box, seeds, bv, bs, sk) in CROP_SPECS_4.items():
            sprites[name] = _extract_from_ref(ref4, name, box, seeds, bv, bs, sk)
    return sprites


def build_cursor_plan(sprites):
    """Define builders and true hotspots for all 28 required cursor files."""
    ptr_sprite = _get_pointer_sprite(sprites)
    plan = {}

    # --- Core 17 Windows System Cursors ---
    plan["normal.cur"] = (lambda: (_make_pointer_base(ptr_sprite, 27), (0, 0)), (0, 0))

    def mk_link():
        l32 = _place_on_canvas(sprites["link"], 23, 28, anchor="topleft", offset=(3, 0))
        lpx = l32.load()
        top_xs = [x for x in range(CURSOR_SIZE) if lpx[x, 0][3] > 100 or lpx[x, 1][3] > 100]
        if top_xs:
            dx = int(round(10.0 - sum(top_xs) / len(top_xs)))
            al = Image.new("RGBA", (CURSOR_SIZE, CURSOR_SIZE), (0, 0, 0, 0))
            al.alpha_composite(l32, (dx, 0))
            l32 = al
        return l32, (10, 0)

    plan["link.cur"] = (mk_link, (10, 0))
    plan["text.cur"] = (lambda: (_place_on_canvas(sprites["text"], 16, 27, anchor="center", offset=(16.0, 16.0)), (16, 16)), (16, 16))

    plan["busy.ani"] = (_make_busy_frames, (16, 16))

    def mk_working():
        ptr = _make_pointer_base(ptr_sprite, 21)
        wring = sprites["work_ring"]
        wpad = max(wring.size) + 16
        sq = Image.new("RGBA", (wpad, wpad), (0, 0, 0, 0))
        sq.alpha_composite(wring, ((wpad - wring.width) // 2, (wpad - wring.height) // 2))
        frames = []
        for i in range(12):
            rot = sq.rotate(-i * 30.0, resample=Image.Resampling.BICUBIC)
            bb = rot.getbbox()
            if bb:
                rot = rot.crop(bb)
            sz = int(round(14 + math.sin(math.radians(i * 60.0)) * 0.8))
            ring_fr = _place_on_canvas(rot, sz, sz, anchor="center", offset=(23.5, 7.5))
            ring_fr = _apply_row_glitch(ring_fr, seed=500 + i * 31, bands=1, min_shift=1, max_shift=2, protected_rows={0, 1})
            frames.append(Image.alpha_composite(ring_fr, ptr))
        return frames, (0, 0)

    plan["working.ani"] = (mk_working, (0, 0))
    plan["precision.cur"] = (_make_precision_cur, (16, 16))
    plan["unavailable.cur"] = (lambda: _make_unavailable_badge(), (16, 16))
    plan["help.cur"] = (lambda: _make_help_cur(ptr_sprite), (0, 0))
    plan["handwriting.cur"] = (_make_handwriting_cur, (0, 31))
    plan["alternate.cur"] = (_make_alternate_cur, (16, 0))
    plan["location.cur"] = (_make_location_cur, (16, 31))
    plan["person.cur"] = (_make_person_cur, (16, 16))
    plan["resize_ns.cur"] = (_make_ns_resize_cur, (16, 16))
    plan["resize_ew.cur"] = (_make_ew_resize_cur, (16, 16))

    plan["resize_nwse.cur"] = (lambda: _make_diag_resize_cur(nwse=True), (16, 16))
    plan["resize_nesw.cur"] = (lambda: _make_diag_resize_cur(nwse=False), (16, 16))
    plan["move.cur"] = (lambda: _make_move_cur(center_dot=False), (16, 16))

    # --- Extra 11 Web & App State Cursors ---
    def mk_arrow_badge(badge_sprite):
        ptr = _make_pointer_base(ptr_sprite, 21)
        badge = _place_on_canvas(badge_sprite, 13, 13, anchor="center", offset=(23.5, 23.5))
        return Image.alpha_composite(ptr, badge), (0, 0)

    plan["alias.cur"] = (lambda: mk_arrow_badge(sprites["alias_badge"]), (0, 0))
    plan["copy.cur"] = (lambda: _make_copy_cur(ptr_sprite), (0, 0))
    plan["no-drop.cur"] = (lambda: _make_no_drop_cur(ptr_sprite), (0, 0))
    plan["cell.cur"] = (_make_cell_cur, (16, 16))
    plan["grab.cur"] = (_make_grab_cur, (16, 16))
    plan["grabbing.cur"] = (lambda: (_place_on_canvas(sprites["grabbing"], 24, 24, anchor="center", offset=(16.0, 16.0)), (16, 16)), (16, 16))
    plan["all-scroll.cur"] = (lambda: _make_all_scroll_cur(sprites), (16, 16))
    plan["col-resize.cur"] = (lambda: (_place_on_canvas(sprites["col_resize"], 26, 26, anchor="center", offset=(16.0, 16.0)), (16, 16)), (16, 16))
    plan["row-resize.cur"] = (_make_row_resize_cur, (16, 16))

    plan["zoom-in.cur"] = (lambda: _make_zoom_cur(is_in=True), (13, 13))
    plan["zoom-out.cur"] = (lambda: _make_zoom_cur(is_in=False), (13, 13))

    return plan


def pack_cur_bytes(img, hotspot):
    """Serialize a 32x32 or 64x64 RGBA Image into a Windows .CUR binary."""
    w, h = img.size
    hx, hy = hotspot
    rgba = img.convert("RGBA")
    px = rgba.load()

    xor_rows = bytearray()
    and_rows = bytearray()
    row_bytes_and = ((w + 31) // 32) * 4

    for y in range(h - 1, -1, -1):
        row_bits = bytearray(row_bytes_and)
        for x in range(w):
            r, g, b, a = px[x, y]
            if a == 0:
                xor_rows.extend((0, 0, 0, 0))
                row_bits[x // 8] |= 1 << (7 - (x % 8))
            else:
                xor_rows.extend((b, g, r, a))
        and_rows.extend(row_bits)

    dib_header = struct.pack("<IiiHHIIiiII", 40, w, h * 2, 1, 32, 0, len(xor_rows), 0, 0, 0, 0)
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
    pad = b"\x00" if (len(payload) % 2 == 1) else b""
    return struct.pack("<4sI", chunk_id, len(payload)) + payload + pad


def pack_ani_bytes(frames, hotspot, jif_rates=None):
    """Serialize frames into a standard RIFF/ACON .ANI binary."""
    num_frames = len(frames)
    if jif_rates is None:
        jif_rates = [4] * num_frames

    icon_chunks = bytearray()
    for frame in frames:
        icon_chunks.extend(_riff_chunk(b"icon", pack_cur_bytes(frame, hotspot)))

    fram_list = _riff_chunk(b"LIST", b"fram" + bytes(icon_chunks))
    anih = _riff_chunk(b"anih", struct.pack("<9I", 36, num_frames, num_frames, 0, 0, 0, 0, jif_rates[0], 0x0003))
    rate = _riff_chunk(b"rate", struct.pack(f"<{num_frames}I", *jif_rates))
    seq = _riff_chunk(b"seq ", struct.pack(f"<{num_frames}I", *range(num_frames)))
    body = b"ACON" + anih + rate + seq + fram_list
    return struct.pack("<4sI", b"RIFF", len(body)) + body


def write_install_inf(output_dir):
    """Generate Install.inf mapping all 17 official Windows system cursor slots."""
    inf_content = f"""[Version]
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
CUR_DIR       = "Cursors\\PK_Glitch_Cursors"
SCHEME_NAME   = "{SCHEME_NAME}"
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
    inf_path = os.path.join(output_dir, "Install.inf")
    with open(inf_path, "w", encoding="utf-8", newline="\r\n") as fh:
        fh.write(inf_content)
    return inf_path


def validate_cur_file(path):
    """Validate .CUR binary header and DIB/PNG payload."""
    with open(path, "rb") as fh:
        data = fh.read()
    if len(data) < 22 + 40:
        raise ValueError(f"{path}: file too small ({len(data)} bytes)")
    reserved, img_type, count = struct.unpack_from("<HHH", data, 0)
    if reserved != 0 or img_type != 2 or count < 1:
        raise ValueError(f"{path}: invalid ICONDIR header {(reserved, img_type, count)}")
    w, h, _, _, hx, hy, res_bytes, offset = struct.unpack_from("<BBBBHHII", data, 6)
    w = w or 256
    h = h or 256
    if w not in (32, 64, 48, 96, 128) or h != w:
        raise ValueError(f"{path}: unexpected dimensions {(w, h)}")
    if not (0 <= hx < w and 0 <= hy < h):
        raise ValueError(f"{path}: hotspot {(hx, hy)} out of bounds for {w}x{h}")
    if offset + res_bytes > len(data):
        raise ValueError(f"{path}: resource offset/size out of range")
    bi_size, bi_w, bi_h, bi_planes, bi_bpp = struct.unpack_from("<IiiHH", data, offset)
    if bi_size != 40 or bi_w != w or bi_h != h * 2 or bi_planes != 1 or bi_bpp not in (8, 24, 32):
        raise ValueError(f"{path}: invalid BITMAPINFOHEADER {(bi_size, bi_w, bi_h, bi_planes, bi_bpp)}")
    return len(data), (w, h), (hx, hy)


def validate_ani_file(path):
    """Validate RIFF/ACON container, anih, rate, seq, and icon frames."""
    with open(path, "rb") as fh:
        data = fh.read()
    riff_id, riff_size, form_type = struct.unpack_from("<4sI4s", data, 0)
    if riff_id != b"RIFF" or form_type != b"ACON":
        raise ValueError(f"{path}: invalid RIFF/ACON signature")
    if riff_size + 8 != len(data):
        raise ValueError(f"{path}: RIFF size mismatch")

    pos = 12
    found_chunks = set()
    frame_count = 0
    first_hs = None
    first_dim = None
    expected_frames = 0
    while pos < len(data):
        cid, csize = struct.unpack_from("<4sI", data, pos)
        payload = data[pos + 8: pos + 8 + csize]
        found_chunks.add(cid)
        if cid == b"anih":
            cb, cf, cs, _, _, _, _, _, fl = struct.unpack_from("<9I", payload, 0)
            if cb != 36 or cf < 1 or cs < 1 or (fl & 1) == 0:
                raise ValueError(f"{path}: invalid anih payload")
            expected_frames = cf
        elif cid == b"LIST" and payload[:4] == b"fram":
            fpos = 4
            while fpos < len(payload):
                icid, isize = struct.unpack_from("<4sI", payload, fpos)
                if icid != b"icon":
                    raise ValueError(f"{path}: unexpected subchunk {icid}")
                ip = payload[fpos + 8: fpos + 8 + isize]
                _, itype, _ = struct.unpack_from("<HHH", ip, 0)
                fw, fh, _, _, hx, hy, _, _ = struct.unpack_from("<BBBBHHII", ip, 6)
                fw, fh = fw or 256, fh or 256
                if itype != 2:
                    raise ValueError(f"{path}: frame {frame_count} not CUR")
                if first_hs is None:
                    first_hs = (hx, hy)
                    first_dim = (fw, fh)
                frame_count += 1
                fpos += 8 + isize + (isize % 2)
        pos += 8 + csize + (csize % 2)

    if not {b"anih", b"LIST"}.issubset(found_chunks) or frame_count != expected_frames:
        raise ValueError(f"{path}: missing chunks or frame mismatch")
    return len(data), first_dim, first_hs, frame_count


def main():
    parser = argparse.ArgumentParser(description="Build PK Glitch Crimson 28-cursor pack.")
    parser.add_argument("--force", action="store_true", help="Overwrite existing .cur/.ani files (never touches pointer.png).")
    args = parser.parse_args()

    os.makedirs(OUTPUT_DIR, exist_ok=True)
    sprites = _load_all_sprites()
    plan = build_cursor_plan(sprites)

    rates_map = {
        "busy.ani": [4, 3, 5, 4, 3, 5, 4, 3, 5, 3, 4, 4],
        "working.ani": [4, 4, 3, 5, 3, 4, 4, 3, 5, 4, 3, 4],
    }

    created = 0
    preserved = 0
    for filename, (builder, expected_hs) in plan.items():
        out_path = os.path.join(OUTPUT_DIR, filename)
        if os.path.exists(out_path) and not args.force:
            preserved += 1
            status = "KEEP"
        else:
            data_obj, hs = builder()
            if filename.endswith(".ani"):
                blob = pack_ani_bytes(data_obj, hs, jif_rates=rates_map.get(filename))
            else:
                blob = pack_cur_bytes(data_obj, hs)
            with open(out_path, "wb") as fh:
                fh.write(blob)
            created += 1
            status = "NEW "

        if filename.endswith(".ani"):
            sz, dim, hs, nf = validate_ani_file(out_path)
            print(f"  [{status}] {filename:<18} {sz:>6} B  {dim[0]}x{dim[1]} x{nf}  hs={hs}")
        else:
            sz, dim, hs = validate_cur_file(out_path)
            print(f"  [{status}] {filename:<18} {sz:>6} B  {dim[0]}x{dim[1]}      hs={hs}")

    inf_path = write_install_inf(OUTPUT_DIR)
    print(f"\nSummary: {created} created, {preserved} preserved (28 total verified) in {os.path.abspath(OUTPUT_DIR)}")
    print(f"Install.inf: {os.path.abspath(inf_path)}")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Night Shift Operator - retro-futuristic mission patch.

Draws one original 1024x1024 mission patch for an autonomous night-shift
AI operator and writes it to /output/entry.png. Pure standard library,
fully deterministic: every run writes exactly the same bytes.

Design, in mid-century screen-print language: a deep-navy circular patch
with a stitched cream rim, a huge cream crescent moon, and the operator
in bold silhouette - a rounded robot head with a glowing amber visor,
antenna beacon and headset - crossed by a tilted orbit ring with a small
satellite. "NIGHT SHIFT" arcs over the top, "OPERATOR" sits on a ribbon
below, flanked by the shift hours. Few colours, thick shapes, lettering
large enough to read at sleeve size.
"""

import math
import os
import struct
import zlib

SS = 2                      # supersampling factor for clean edges
W = H = 1024
SW = W * SS

# Screen-print palette: ink navy, warm cream, signal orange, amber, teal.
NAVY = (13, 27, 56)
NAVY_DEEP = (8, 17, 38)
CREAM = (246, 231, 199)
ORANGE = (238, 108, 38)
AMBER = (255, 190, 64)
TEAL = (43, 176, 168)
RED = (214, 48, 49)

canvas = bytearray(bytes(NAVY_DEEP) * SW * SW)


def put(x, y, colour):
    if 0 <= x < SW and 0 <= y < SW:
        i = (y * SW + x) * 3
        canvas[i:i + 3] = bytes(colour)


def fill_rect(x0, y0, x1, y1, colour):
    x0, y0 = max(0, int(x0 * SS)), max(0, int(y0 * SS))
    x1, y1 = min(SW, int(x1 * SS)), min(SW, int(y1 * SS))
    row = bytes(colour) * (x1 - x0)
    for y in range(y0, y1):
        i = (y * SW + x0) * 3
        canvas[i:i + len(row)] = row


def fill_circle(cx, cy, r, colour):
    cx, cy, r = cx * SS, cy * SS, r * SS
    y0, y1 = max(0, int(cy - r)), min(SW, int(cy + r) + 1)
    for y in range(y0, y1):
        dy = y + 0.5 - cy
        half = math.sqrt(max(0.0, r * r - dy * dy))
        x0, x1 = max(0, int(cx - half)), min(SW, int(cx + half) + 1)
        row = bytes(colour) * (x1 - x0)
        i = (y * SW + x0) * 3
        canvas[i:i + len(row)] = row


def ring(cx, cy, r_out, r_in, colour):
    cx, cy = cx * SS, cy * SS
    ro, ri = r_out * SS, r_in * SS
    y0, y1 = max(0, int(cy - ro)), min(SW, int(cy + ro) + 1)
    for y in range(y0, y1):
        dy = y + 0.5 - cy
        if abs(dy) >= ro:
            continue
        ho = math.sqrt(ro * ro - dy * dy)
        spans = [(cx - ho, cx + ho)]
        if abs(dy) < ri:
            hi = math.sqrt(ri * ri - dy * dy)
            spans = [(cx - ho, cx - hi), (cx + hi, cx + ho)]
        for a, b in spans:
            x0, x1 = max(0, int(a)), min(SW, int(b) + 1)
            if x1 > x0:
                row = bytes(colour) * (x1 - x0)
                i = (y * SW + x0) * 3
                canvas[i:i + len(row)] = row


def fill_poly(points, colour):
    pts = [(x * SS, y * SS) for x, y in points]
    ys = [p[1] for p in pts]
    y0, y1 = max(0, int(min(ys))), min(SW, int(max(ys)) + 1)
    n = len(pts)
    for y in range(y0, y1):
        yc = y + 0.5
        nodes = []
        for i in range(n):
            x1, y1p = pts[i]
            x2, y2p = pts[(i + 1) % n]
            if (y1p <= yc < y2p) or (y2p <= yc < y1p):
                nodes.append(x1 + (yc - y1p) / (y2p - y1p) * (x2 - x1))
        nodes.sort()
        for i in range(0, len(nodes) - 1, 2):
            x0 = max(0, int(nodes[i]))
            x1 = min(SW, int(nodes[i + 1]) + 1)
            if x1 > x0:
                row = bytes(colour) * (x1 - x0)
                j = (y * SW + x0) * 3
                canvas[j:j + len(row)] = row


def thick_line(x1, y1, x2, y2, width, colour):
    steps = max(2, int(math.hypot(x2 - x1, y2 - y1) * SS))
    r = width / 2
    for i in range(steps + 1):
        t = i / steps
        fill_circle(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t, r, colour)


def ellipse_ring(cx, cy, rx, ry, tilt_deg, width, colour, a0=0, a1=360):
    tilt = math.radians(tilt_deg)
    steps = 720
    prev = None
    for i in range(steps + 1):
        a = math.radians(a0 + (a1 - a0) * i / steps)
        ex, ey = rx * math.cos(a), ry * math.sin(a)
        x = cx + ex * math.cos(tilt) - ey * math.sin(tilt)
        y = cy + ex * math.sin(tilt) + ey * math.cos(tilt)
        if prev:
            thick_line(prev[0], prev[1], x, y, width, colour)
        prev = (x, y)


def star(cx, cy, r, colour):
    """Four-point sparkle star, screen-print style."""
    pts = []
    for i in range(8):
        ang = math.pi / 2 + i * math.pi / 4
        rad = r if i % 2 == 0 else r * 0.22
        pts.append((cx + rad * math.cos(ang), cy - rad * math.sin(ang)))
    fill_poly(pts, colour)


# --- Stroke lettering -------------------------------------------------------
# Glyphs as polylines on a 4x6 grid (x right, y down). Thick round strokes
# keep the words crisp at patch size.
GLYPHS = {
    "A": [[(0, 6), (2, 0), (4, 6)], [(0.9, 4), (3.1, 4)]],
    "E": [[(4, 0), (0, 0), (0, 6), (4, 6)], [(0, 3), (3.2, 3)]],
    "F": [[(4, 0), (0, 0), (0, 6)], [(0, 3), (3.2, 3)]],
    "G": [[(4, 1.2), (2.6, 0), (1, 0.4), (0, 2), (0, 4.4), (1.2, 6),
           (3.2, 6), (4, 5), (4, 3.4), (2.4, 3.4)]],
    "H": [[(0, 0), (0, 6)], [(4, 0), (4, 6)], [(0, 3), (4, 3)]],
    "I": [[(2, 0), (2, 6)], [(0.6, 0), (3.4, 0)], [(0.6, 6), (3.4, 6)]],
    "N": [[(0, 6), (0, 0), (4, 6), (4, 0)]],
    "O": [[(1, 0), (3, 0), (4, 1.4), (4, 4.6), (3, 6), (1, 6),
           (0, 4.6), (0, 1.4), (1, 0)]],
    "P": [[(0, 6), (0, 0), (3, 0), (4, 1.2), (4, 2.6), (3, 3.6), (0, 3.6)]],
    "R": [[(0, 6), (0, 0), (3, 0), (4, 1.2), (4, 2.6), (3, 3.6), (0, 3.6)],
          [(2.2, 3.6), (4, 6)]],
    "S": [[(4, 1), (2.8, 0), (1.2, 0.2), (0.2, 1.4), (0.6, 2.8),
           (3.4, 3.4), (3.9, 4.8), (2.8, 6), (1.2, 6), (0, 5)]],
    "T": [[(0, 0), (4, 0)], [(2, 0), (2, 6)]],
    "0": [[(1, 0), (3, 0), (4, 1.4), (4, 4.6), (3, 6), (1, 6),
           (0, 4.6), (0, 1.4), (1, 0)]],
    "3": [[(0.4, 0.6), (2, 0), (3.6, 0.8), (3.4, 2.4), (2, 3), (3.4, 3.6),
           (3.6, 5.2), (2, 6), (0.4, 5.4)]],
    "8": [[(1.2, 0), (2.8, 0), (3.8, 1.2), (3.4, 2.6), (2, 3),
           (0.6, 2.6), (0.2, 1.2), (1.2, 0)],
          [(0.6, 3.4), (3.4, 3.4), (4, 4.8), (3, 6), (1, 6), (0, 4.8),
           (0.6, 3.4)]],
    "-": [[(0.6, 3), (3.4, 3)]],
    ":": [],
    " ": [],
}


def draw_glyph(ch, cx, cy, size, width, colour, rot_deg=0):
    """Draw one glyph centred at (cx, cy); size = glyph height in px."""
    unit = size / 6.0
    rot = math.radians(rot_deg)
    cosr, sinr = math.cos(rot), math.sin(rot)

    def place(gx, gy):
        lx, ly = (gx - 2) * unit, (gy - 3) * unit
        return (cx + lx * cosr - ly * sinr, cy + lx * sinr + ly * cosr)

    if ch == ":":
        for gy in (1.6, 4.4):
            x, y = place(2, gy)
            fill_circle(x, y, width * 0.62, colour)
        return
    for stroke in GLYPHS[ch]:
        for (ax, ay), (bx, by) in zip(stroke, stroke[1:]):
            x1, y1 = place(ax, ay)
            x2, y2 = place(bx, by)
            thick_line(x1, y1, x2, y2, width, colour)


def arc_text(text, cx, cy, radius, size, width, colour, spread_deg):
    """Lettering along the top arc, each glyph tangent to the circle."""
    n = len(text)
    for i, ch in enumerate(text):
        if n == 1:
            ang = -90
        else:
            ang = -90 - spread_deg / 2 + spread_deg * i / (n - 1)
        rad = math.radians(ang)
        x = cx + radius * math.cos(rad)
        y = cy + radius * math.sin(rad)
        draw_glyph(ch, x, y, size, width, colour, rot_deg=ang + 90)


def straight_text(text, cx, cy, size, width, colour, tracking=0.34):
    unit = size / 6.0
    advance = (4 + tracking * 6) * unit
    total = advance * len(text) - tracking * 6 * unit
    x = cx - total / 2 + 2 * unit
    for ch in text:
        draw_glyph(ch, x, cy, size, width, colour)
        x += advance


# --- The patch --------------------------------------------------------------

def draw():
    cx = cy = 512

    # Patch body: cream rim, stitched inner ring, navy field.
    fill_circle(cx, cy, 500, CREAM)
    fill_circle(cx, cy, 478, ORANGE)
    fill_circle(cx, cy, 452, NAVY)
    # Stitching: dashed cream ring just inside the rim.
    for i in range(72):
        a = math.radians(i * 5)
        if i % 2 == 0:
            x1 = cx + 464 * math.cos(a)
            y1 = cy + 464 * math.sin(a)
            a2 = math.radians(i * 5 + 3.2)
            x2 = cx + 464 * math.cos(a2)
            y2 = cy + 464 * math.sin(a2)
            thick_line(x1, y1, x2, y2, 5, CREAM)

    # Starfield, sparse and bold.
    for sx, sy, sr in [(210, 300, 17), (820, 270, 20), (160, 520, 14),
                       (868, 500, 15), (300, 180, 12), (735, 165, 13),
                       (855, 665, 12), (180, 690, 13)]:
        star(sx, sy, sr, CREAM)
    for sx, sy in [(255, 420), (790, 400), (360, 130), (660, 120),
                   (130, 400), (905, 600), (250, 800), (780, 800)]:
        fill_circle(sx, sy, 6, AMBER)

    # Huge crescent moon behind the operator, horns up.
    fill_circle(cx, 470, 265, CREAM)
    fill_circle(cx + 118, 398, 228, NAVY)

    # Operator: bold silhouette head, cream outline so it pops off the moon.
    # Shoulders: signal-orange uniform so the torso reads against the navy.
    fill_poly([(348, 786), (392, 664), (632, 664), (676, 786)], ORANGE)
    fill_poly([(452, 664), (572, 664), (512, 736)], CREAM)
    fill_poly([(476, 664), (548, 664), (512, 714)], NAVY_DEEP)
    # Head dome.
    fill_circle(cx, 512, 168, CREAM)
    fill_circle(cx, 512, 152, NAVY_DEEP)
    fill_rect(cx - 152, 512, cx + 152, 640, NAVY_DEEP)
    fill_rect(cx - 168, 512, cx - 152, 640, CREAM)
    fill_rect(cx + 152, 512, cx + 168, 640, CREAM)
    fill_rect(cx - 168, 624, cx + 168, 640, CREAM)
    # Headset ear cups.
    fill_circle(cx - 168, 548, 34, ORANGE)
    fill_circle(cx + 168, 548, 34, ORANGE)
    fill_circle(cx - 168, 548, 17, NAVY_DEEP)
    fill_circle(cx + 168, 548, 17, NAVY_DEEP)
    # Antenna with beacon.
    thick_line(cx, 360, cx, 268, 13, CREAM)
    fill_circle(cx, 248, 26, RED)
    fill_circle(cx - 8, 240, 8, CREAM)
    # Visor: one wide amber band, two dark eyes, a status light.
    fill_poly([(cx - 118, 478), (cx + 118, 478), (cx + 104, 552),
               (cx - 104, 552)], AMBER)
    fill_circle(cx - 52, 515, 21, NAVY_DEEP)
    fill_circle(cx + 52, 515, 21, NAVY_DEEP)
    fill_circle(cx - 45, 507, 6, CREAM)
    fill_circle(cx + 59, 507, 6, CREAM)
    # Mouth grille: three teal slots.
    for i, gx in enumerate((-44, 0, 44)):
        fill_rect(cx + gx - 15, 584, cx + gx + 15, 598, TEAL)
    # Chest badge: small crescent pinned under the collar.
    fill_circle(cx, 752, 26, AMBER)
    fill_circle(cx + 11, 743, 21, ORANGE)

    # Orbit ring sweeping in front, with a satellite on it.
    ellipse_ring(cx, 540, 392, 128, -16, 15, TEAL)
    ellipse_ring(cx, 540, 392, 128, -16, 5, CREAM)
    # Satellite body at the ring's upper right.
    sx, sy = 826, 402
    fill_poly([(sx - 30, sy - 16), (sx + 30, sy - 16), (sx + 30, sy + 16),
               (sx - 30, sy + 16)], CREAM)
    fill_poly([(sx - 80, sy - 23), (sx - 36, sy - 23), (sx - 36, sy + 23),
               (sx - 80, sy + 23)], ORANGE)
    fill_poly([(sx + 36, sy - 23), (sx + 80, sy - 23), (sx + 80, sy + 23),
               (sx + 36, sy + 23)], ORANGE)
    fill_circle(sx, sy, 11, RED)

    # Lettering: arc over the top, ribbon across the bottom.
    arc_text("NIGHT SHIFT", cx, cy, 392, 86, 17, CREAM, 104)
    # Ribbon.
    fill_poly([(238, 806), (786, 806), (786, 892), (238, 892)], ORANGE)
    fill_poly([(238, 806), (180, 826), (206, 849), (180, 872), (238, 892)],
              RED)
    fill_poly([(786, 806), (844, 826), (818, 849), (844, 872), (786, 892)],
              RED)
    straight_text("OPERATOR", cx, 849, 62, 13.5, CREAM)
    # The deep-night hour under the ribbon, clear of the rim.
    straight_text("03:00", cx, 934, 38, 8, AMBER)


def downsample():
    out = bytearray(W * H * 3)
    for y in range(H):
        for x in range(W):
            i = (y * W + x) * 3
            for c in range(3):
                total = 0
                for dy in range(SS):
                    base = ((y * SS + dy) * SW + x * SS) * 3 + c
                    for dx in range(SS):
                        total += canvas[base + dx * 3]
                out[i + c] = total // (SS * SS)
    return bytes(out)


def write_png(path, pixels):
    def chunk(kind, data):
        return (struct.pack(">I", len(data)) + kind + data
                + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF))

    raw = bytearray()
    stride = W * 3
    for y in range(H):
        raw.append(0)
        raw += pixels[y * stride:(y + 1) * stride]
    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
           + chunk(b"IEND", b""))
    with open(path, "wb") as fh:
        fh.write(png)
    return len(png)


def main():
    draw()
    pixels = downsample()
    os.makedirs("/output", exist_ok=True)
    size = write_png("/output/entry.png", pixels)
    assert size <= 1024 * 1024, size
    print(f"wrote /output/entry.png ({W}x{H}, {size} bytes)")


if __name__ == "__main__":
    main()

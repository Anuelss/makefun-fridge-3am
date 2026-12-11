#!/usr/bin/env python3
"""One Image: The Fridge at 3 A.M.

Pure-stdlib program: draws one 1024x1024 PNG of a fridge's secret night
life -- pickles playing poker on the middle shelf, a milk carton standing
guard with a flashlight, and a cake hiding its missing slice behind its
back -- and writes it to /output/entry.png (or ./entry.png locally).
"""
import math
import os
import struct
import zlib

W = H = 1024
px = bytearray(W * H * 3)


def blend(x, y, color, alpha=1.0):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        if alpha >= 1.0:
            px[i], px[i + 1], px[i + 2] = color
        else:
            px[i] = int(px[i] * (1 - alpha) + color[0] * alpha)
            px[i + 1] = int(px[i + 1] * (1 - alpha) + color[1] * alpha)
            px[i + 2] = int(px[i + 2] * (1 - alpha) + color[2] * alpha)


def rect(x0, y0, x1, y1, color, alpha=1.0):
    for y in range(max(0, y0), min(H, y1)):
        for x in range(max(0, x0), min(W, x1)):
            blend(x, y, color, alpha)


def ellipse(cx, cy, rx, ry, color, alpha=1.0):
    for y in range(max(0, cy - ry), min(H, cy + ry + 1)):
        t = (y - cy) / ry
        if abs(t) > 1:
            continue
        dx = int(rx * math.sqrt(1 - t * t))
        for x in range(max(0, cx - dx), min(W, cx + dx + 1)):
            blend(x, y, color, alpha)


def circle(cx, cy, r, color, alpha=1.0):
    ellipse(cx, cy, r, r, color, alpha)


def ring(cx, cy, r, width, color, alpha=1.0):
    for y in range(max(0, cy - r), min(H, cy + r + 1)):
        for x in range(max(0, cx - r), min(W, cx + r + 1)):
            d = math.hypot(x - cx, y - cy)
            if r - width <= d <= r:
                blend(x, y, color, alpha)


def poly(points, color, alpha=1.0):
    ys = [p[1] for p in points]
    for y in range(max(0, min(ys)), min(H, max(ys) + 1)):
        nodes = []
        n = len(points)
        for i in range(n):
            x0, y0 = points[i]
            x1, y1 = points[(i + 1) % n]
            if (y0 <= y < y1) or (y1 <= y < y0):
                nodes.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
        nodes.sort()
        for i in range(0, len(nodes) - 1, 2):
            for x in range(max(0, int(nodes[i])), min(W, int(nodes[i + 1]) + 1)):
                blend(x, y, color, alpha)


def line(x0, y0, x1, y1, width, color, alpha=1.0):
    steps = max(abs(x1 - x0), abs(y1 - y0), 1)
    r = max(1, width // 2)
    for s in range(steps + 1):
        x = int(x0 + (x1 - x0) * s / steps)
        y = int(y0 + (y1 - y0) * s / steps)
        circle(x, y, r, color, alpha)


def rrect(x0, y0, x1, y1, r, color, alpha=1.0):
    rect(x0 + r, y0, x1 - r, y1, color, alpha)
    rect(x0, y0 + r, x1, y1 - r, color, alpha)
    for cx, cy in ((x0 + r, y0 + r), (x1 - r - 1, y0 + r),
                   (x0 + r, y1 - r - 1), (x1 - r - 1, y1 - r - 1)):
        circle(cx, cy, r, color, alpha)


INK = (24, 28, 46)
CREAM = (255, 246, 224)


def eyes(cx, cy, gap, r, look_x=0, look_y=0, sleepy=False):
    for s in (-1, 1):
        ex = cx + s * gap
        circle(ex, cy, r, (255, 255, 255))
        circle(ex + look_x, cy + look_y, max(2, r // 2), INK)
        if sleepy:
            line(ex - r, cy - r // 2, ex + r, cy - r // 2, 4, INK)


def smile(cx, cy, r, color=INK):
    for a in range(20, 161, 4):
        t = math.radians(a)
        circle(int(cx + r * math.cos(t)), int(cy + r * 0.7 * math.sin(t)), 3, color)


def draw():
    # ---- dark kitchen -------------------------------------------------
    for y in range(H):
        t = y / H
        rect(0, y, W, y + 1, (int(16 + 10 * t), int(20 + 12 * t), int(44 + 20 * t)))
    rect(0, 900, W, H, (26, 24, 52))
    for x in range(0, W, 128):
        line(x, 900, x - 60, H, 3, (40, 38, 74))
    # window with moon, upper left
    rrect(14, 60, 138, 250, 14, (10, 16, 44))
    rrect(26, 72, 126, 238, 10, (22, 34, 82))
    circle(92, 118, 26, (250, 240, 190))
    circle(80, 108, 22, (22, 34, 82))
    for sx, sy in ((48, 100), (60, 160), (44, 200), (104, 190), (76, 215)):
        circle(sx, sy, 3, (230, 235, 255))
    line(76, 72, 76, 238, 6, (10, 16, 44))
    # wall clock showing 3:00, upper right
    circle(76, 350, 56, CREAM)
    ring(76, 350, 56, 9, (90, 60, 40))
    for a in range(0, 360, 30):
        t = math.radians(a)
        circle(int(76 + 41 * math.sin(t)), int(350 - 41 * math.cos(t)), 4, INK)
    line(76, 350, 76, 314, 7, INK)          # minute hand up
    line(76, 350, 110, 350, 9, INK)          # hour hand at 3
    circle(76, 350, 7, (200, 60, 60))

    # ---- fridge body --------------------------------------------------
    # glow spilling onto the floor
    ellipse(500, 930, 360, 62, (255, 232, 160), 0.20)
    ellipse(500, 925, 260, 44, (255, 240, 190), 0.20)
    # open door, swung to the right
    poly([(806, 96), (966, 150), (966, 880), (806, 936)], (198, 214, 228))
    poly([(822, 140), (946, 186), (946, 836), (822, 888)], (226, 238, 246))
    for sy in (330, 540, 740):                # door shelves with jars
        poly([(830, sy), (940, sy - 26), (940, sy - 8), (830, sy + 18)], (170, 196, 214))
    for jx, jy, jc in ((856, 262, (232, 90, 80)), (902, 250, (250, 190, 70)),
                       (858, 472, (110, 190, 110)), (904, 460, (240, 140, 180)),
                       (862, 672, (250, 240, 210))):
        rrect(jx, jy, jx + 34, jy + 62, 8, jc)
        rect(jx + 3, jy - 10, jx + 31, jy, (120, 80, 50))
    # cabinet shell
    rrect(150, 64, 820, 948, 26, (206, 222, 236))
    rrect(178, 92, 792, 920, 18, (240, 250, 252))
    # interior light gradient
    for y in range(92, 920):
        t = (y - 92) / 828
        rect(178, y, 792, y + 1,
             (int(255 - 26 * t), int(252 - 30 * t), int(214 - 6 * t)))
    # bulb glow
    for r, a in ((300, 0.10), (220, 0.12), (150, 0.14), (90, 0.16)):
        circle(485, 150, r, (255, 244, 180), a)
    rect(468, 96, 502, 116, (190, 200, 214))
    circle(485, 136, 22, (255, 252, 220))
    ring(485, 136, 22, 4, (230, 200, 120))
    # shelves
    for sy in (352, 640, 896):
        rect(190, sy, 780, sy + 14, (196, 220, 232))
        rect(190, sy + 14, 780, sy + 20, (160, 192, 212))

    # ---- top shelf: milk carton on guard duty -------------------------
    # flashlight beam first (behind characters)
    poly([(352, 262), (700, 392), (700, 520), (352, 300)], (255, 246, 170), 0.35)
    # milk carton body
    poly([(238, 352), (238, 196), (292, 152), (346, 196), (346, 352)], (250, 252, 255))
    poly([(238, 196), (292, 152), (346, 196)], (90, 160, 230))
    rect(238, 196, 346, 214, (90, 160, 230))
    ellipse(292, 300, 34, 26, (190, 222, 248))          # label patch
    eyes(292, 252, 20, 11, look_x=5)                     # watching the door
    line(272, 232, 306, 226, 5, INK)                     # stern brow
    line(278, 282, 306, 282, 5, INK)                     # flat guard mouth
    # guard cap
    poly([(250, 176), (292, 140), (334, 176)], (40, 70, 140))
    rect(244, 172, 340, 184, (40, 70, 140))
    circle(292, 158, 8, (250, 210, 80))
    # arm holding flashlight toward the poker game
    line(340, 300, 386, 282, 13, (250, 252, 255))
    poly([(380, 268), (416, 278), (416, 302), (380, 298)], (250, 190, 60))
    circle(416, 290, 13, (255, 250, 205))
    # sleeping eggs in a tray, right of the milk
    rrect(560, 316, 756, 352, 10, (214, 190, 160))
    for i, ex in enumerate((596, 652, 708)):
        ellipse(ex, 300, 30, 38, (255, 248, 232))
        eyes(ex, 296, 11, 6, sleepy=True)
        smile(ex, 306, 8)
    for i, (zx, zy, zs) in enumerate(((742, 238, 10), (766, 210, 14), (742, 176, 18))):
        line(zx - zs, zy - zs, zx + zs, zy - zs, 5, (120, 140, 200))
        line(zx + zs, zy - zs, zx - zs, zy + zs, 5, (120, 140, 200))
        line(zx - zs, zy + zs, zx + zs, zy + zs, 5, (120, 140, 200))

    # ---- middle shelf: the pickles' poker game (focal joke) -----------
    # table
    ellipse(485, 592, 238, 52, (38, 120, 84))
    ellipse(485, 582, 238, 52, (52, 150, 102))
    ring(485, 582, 0, 0, (52, 150, 102))
    rect(462, 620, 508, 640, (90, 60, 40))
    # four pickles around the table
    pickle_spots = [(268, 500, -1), (420, 452, 0), (560, 452, 0), (702, 500, 1)]
    for cx, cy, side in pickle_spots:
        ellipse(cx, cy, 46, 86, (66, 160, 74))
        ellipse(cx - 14, cy - 20, 16, 52, (110, 196, 110), 0.55)
        for bx, by in ((-24, -48), (18, -30), (-10, 18), (24, 44), (-28, 58)):
            circle(cx + bx, cy + by, 5, (140, 214, 140))
        eyes(cx, cy - 42, 17, 10, look_y=3)
        smile(cx, cy - 16, 13)
        # arm reaching to the table
        line(cx + side * 40 if side else cx + 42, cy + 34,
             cx + (70 if side <= 0 else -70), cy + 78, 13, (66, 160, 74))
    # sunglasses on the cool pickle (right)
    rect(664, 442, 742, 466, INK)
    line(664, 452, 646, 440, 6, INK)
    # cards fanned in front of each pickle + on the table
    def card(cx, cy, ang, suit):
        ca, sa = math.cos(ang), math.sin(ang)
        pts = []
        for dx, dy in ((-24, -34), (24, -34), (24, 34), (-24, 34)):
            pts.append((int(cx + dx * ca - dy * sa), int(cy + dx * sa + dy * ca)))
        poly(pts, (255, 255, 255))
        circle(cx, cy, 9, suit)
    card(340, 572, -0.35, (210, 60, 70))
    card(382, 586, 0.15, INK)
    card(452, 548, -0.2, (210, 60, 70))
    card(520, 548, 0.25, INK)
    card(596, 586, -0.15, (210, 60, 70))
    card(640, 570, 0.4, INK)
    # chip stacks: the pot
    for cx, cy, col in ((452, 606, (220, 70, 80)), (492, 614, (70, 120, 230)),
                        (532, 606, (250, 200, 70))):
        for i in range(4):
            ellipse(cx, cy - i * 9, 26, 9, col)
            ellipse(cx, cy - i * 9 - 4, 26, 9, tuple(min(255, c + 40) for c in col))
    # pickle jar they escaped from, tipped over at the left
    poly([(196, 640), (196, 556), (252, 556), (252, 640)], (200, 232, 238), 0.75)
    rect(192, 540, 256, 558, (150, 60, 60))
    ellipse(224, 606, 16, 30, (150, 210, 160), 0.8)

    # ---- bottom shelf: cake hiding its missing slice ------------------
    # leftover container holding a meeting, left
    rrect(216, 782, 392, 896, 16, (240, 246, 250))
    rrect(206, 758, 402, 790, 12, (90, 170, 220))
    ellipse(304, 838, 62, 40, (250, 214, 150))          # mystery leftovers
    eyes(304, 822, 20, 10, look_x=-4)
    circle(304, 852, 9, (160, 90, 60))                   # caught mid-speech
    line(238, 800, 214, 762, 12, (240, 246, 250))        # raised arm
    circle(212, 756, 11, (250, 214, 150))
    # the cake, pretending it was never touched
    ellipse(596, 884, 150, 26, (214, 226, 238))          # plate
    rect(476, 742, 716, 884, (252, 226, 196))            # sponge
    rect(476, 800, 716, 824, (244, 150, 170))            # jam layer
    ellipse(596, 742, 120, 34, (255, 240, 246))          # icing top
    for dx in (-96, -58, -18, 24, 64, 100):              # icing drips
        ellipse(596 + dx, 762, 15, 22, (255, 240, 246))
    for dx, dy in ((-70, 724), (-24, 712), (26, 714), (72, 726)):
        circle(596 + dx, dy, 15, (216, 48, 84))          # cherries
        line(596 + dx, dy - 12, 596 + dx + 10, dy - 30, 4, (90, 140, 70))
    eyes(560, 770, 20, 11, look_x=6)                     # guilty sideways look
    line(540, 792, 584, 786, 5, INK)                     # nervous mouth
    # the missing slice, hiding behind the cake's back
    poly([(688, 884), (688, 742), (788, 884)], (252, 226, 196))
    poly([(688, 742), (788, 884), (744, 884), (688, 792)], (255, 240, 246))
    poly([(688, 816), (730, 816), (752, 848), (688, 848)], (244, 150, 170))
    circle(734, 786, 15, (216, 48, 84))
    eyes(716, 862, 15, 10, look_x=-4)
    line(700, 800, 664, 838, 12, (252, 226, 196))        # cake's arm hiding it
    # crumbs: the evidence
    for cx, cy in ((452, 902), (486, 910), (724, 906), (664, 912), (420, 892)):
        circle(cx, cy, 6, (230, 190, 140))

    # ---- frame polish ---------------------------------------------------
    # soft vignette so the fridge glow is the focal point
    for y in range(H):
        for x in range(0, W, 4):
            d = math.hypot(x - 500, y - 500) / 720
            if d > 0.82:
                a = min(0.42, (d - 0.82) * 1.1)
                for dx in range(4):
                    blend(x + dx, y, (6, 8, 24), a)


def write_png(path):
    raw = bytearray()
    stride = W * 3
    for y in range(H):
        raw.append(0)
        raw.extend(px[y * stride:(y + 1) * stride])

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


def main():
    draw()
    out = "/output/entry.png" if os.path.isdir("/output") else "entry.png"
    size = write_png(out)
    # read-back verification: the file we shipped is a whole PNG in budget
    with open(out, "rb") as f:
        head = f.read(24)
    assert head[:8] == b"\x89PNG\r\n\x1a\n", "not a PNG"
    w, h = struct.unpack(">II", head[16:24])
    assert (w, h) == (1024, 1024) and size <= 1024 * 1024, (w, h, size)
    print(f"wrote {out}: {w}x{h}, {size} bytes")


if __name__ == "__main__":
    main()

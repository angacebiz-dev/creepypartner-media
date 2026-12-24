"""Tinfoil cowboy corner puppet (original character, Lodo Dec 23 2026: Canva media MAHemC8AXA4).
build() -> (sprites, meta): sprites[blink][width_i][open_i] = premultiplied RGBA uint8, mouth 0..8 open levels.
Source: assets/cowboy_full.png (2250x2550, stitched). Run directly to write a test sheet."""
import os, sys
import cv2, numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = next(p for p in (HERE + "/assets/cowboy_full.png", HERE + "/cowboy_full.png", "/home/claude/cow/cow_full.png") if os.path.exists(p))
FX, FY = 760, 380            # face crop offset inside the full drawing
CUT = 2500                   # keep a little of the jeans
LEVELS, WIDTHS = 9, (0.72, 0.9, 1.08)
MAXD = 58


def cutout():
    im = cv2.imread(SRC)[:CUT]
    h, w = im.shape[:2]
    big = cv2.copyMakeBorder(im, 4, 4, 4, 4, cv2.BORDER_CONSTANT, value=(231, 231, 231))
    m = np.zeros((h + 10, w + 10), np.uint8)
    for seed in [(1, 1), (w + 6, 1), (1, h // 2), (w + 6, h // 2), (1, h), (w + 6, h), (1680, 1700), (1160, h + 1), (1160, h - 40)]:
        if m[seed[1] + 1, seed[0] + 1] == 0:
            px = big[seed[1], seed[0]].astype(int)
            if px.min() > 205:
                cv2.floodFill(big.copy(), m, seed, 0, (16,) * 3, (16,) * 3, 4 | cv2.FLOODFILL_MASK_ONLY | cv2.FLOODFILL_FIXED_RANGE | (255 << 8))
    bg = m[5:5 + h, 5:5 + w]
    fg = 255 - bg
    n, lab, st, _ = cv2.connectedComponentsWithStats(fg, connectivity=4)
    fg = np.where(lab == 1 + np.argmax(st[1:, 4]), 255, 0).astype(np.uint8)
    fg = cv2.erode(fg, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5)))
    a = cv2.GaussianBlur(fg, (0, 0), 1.6)
    return np.dstack([im, a])


def mustache_mask(face):
    poly = np.array([(80, 505), (118, 440), (140, 395), (180, 365), (250, 392), (300, 372), (345, 358), (400, 375), (432, 420),
                     (445, 480), (475, 525), (440, 556), (400, 545), (385, 505), (330, 478), (250, 446), (200, 460), (155, 492), (135, 535), (95, 535)], np.int32)
    p = np.zeros(face.shape[:2], np.uint8); cv2.fillPoly(p, [poly], 255)
    dark = (face[..., 2] < 142).astype(np.uint8) * 255
    k = cv2.bitwise_and(p, dark)
    k = cv2.morphologyEx(k, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9)))
    return cv2.GaussianBlur(k, (0, 0), 1.1)


def smooth(x):
    x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)


def mouth(rgba, mm, lev, wf):
    o = lev / (LEVELS - 1); d = MAXD * o
    H, W = 800, 800
    face = rgba[FY:FY + H, FX:FX + W].copy(); orig = face.copy()
    if lev == 0:
        return face
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    wx = smooth((xx - 105) / 45) * (1 - smooth((xx - 400) / 150))
    prof = smooth((yy - 455) / 45) * (1 - smooth((yy - 705) / 85))
    # inverse map (fixed-point, displacement is small and smooth)
    sy = yy.copy()
    for _ in range(6):
        p = smooth((sy - 455) / 45) * (1 - smooth((sy - 705) / 85)); sy = yy - d * wx * p
    face = cv2.remap(orig, xx, sy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    # mouth cavity
    S = 3; cx, top = 262, 446
    rx = 84 * wf * (0.86 + 0.14 * o); hh = 26 + 88 * o
    L = np.zeros((H * S, W * S, 3), np.uint8); A = np.zeros((H * S, W * S), np.uint8)
    c = (int(cx * S), int((top + hh * 0.45) * S)); ax = (int(rx * S), int(hh * 0.55 * S))
    cv2.ellipse(A, c, ax, 0, 0, 360, 255, -1); inner = A.copy()
    L[:] = (28, 16, 66)
    t = np.zeros_like(A); cv2.ellipse(t, (c[0] + 8 * S, c[1] + int(ax[1] * 0.78)), (int(ax[0] * 0.66), int(ax[1] * 0.55)), 0, 0, 360, 255, -1)
    L[(t > 0) & (inner > 0)] = (88, 84, 205)
    t = np.zeros_like(A); cv2.ellipse(t, (c[0], c[1] - int(ax[1] * 0.98)), (int(ax[0] * 0.86), int(ax[1] * 0.62)), 0, 0, 360, 255, -1)
    L[(t > 0) & (inner > 0)] = (226, 238, 242)
    cv2.ellipse(A, c, ax, 0, 0, 360, 255, 7 * S); cv2.ellipse(L, c, ax, 0, 0, 360, (14, 12, 16), 7 * S)
    L = cv2.resize(L, (W, H), interpolation=cv2.INTER_AREA).astype(np.float32); A = cv2.resize(A, (W, H), interpolation=cv2.INTER_AREA)[..., None] / 255.0
    f = face[..., :3].astype(np.float32) * (1 - A) + L * A
    # mustache stays on top, lifting a touch
    up = -5 * o
    M = np.float32([[1, 0, 0], [0, 1, up]])
    mr = cv2.warpAffine(orig[..., :3], M, (W, H), borderMode=cv2.BORDER_REPLICATE).astype(np.float32); ma = cv2.warpAffine(mm, M, (W, H))[..., None] / 255.0
    f = f * (1 - ma) + mr * ma
    face[..., :3] = np.clip(f, 0, 255); face[..., 3] = np.maximum(face[..., 3], cv2.warpAffine(orig[..., 3], M, (W, H)) * (ma[..., 0] > 0.3))
    return face


def blink(face):
    f = face.copy(); hsv_skin = (118, 158, 222)
    for (cx, cy), (rx, ry), ang in [((221, 263), (33, 21), -3), ((367, 257), (52, 27), -4)]:
        cv2.ellipse(f, (cx, cy), (rx, ry), ang, 0, 360, (*hsv_skin, 255), -1, cv2.LINE_AA)
        cv2.ellipse(f, (cx, cy + 3), (rx, int(ry * 0.62)), ang, 8, 172, (18, 16, 20, 255), 6, cv2.LINE_AA)
    return f


def build(scale):
    full = cutout(); mm = mustache_mask(full[FY:FY + 800, FX:FX + 800, :3])
    out = []
    for b in (0, 1):
        row = []
        for wf in WIDTHS:
            col = []
            for lev in range(LEVELS):
                im = full.copy(); face = mouth(full, mm, lev, wf)
                im[FY:FY + 800, FX:FX + 800] = blink(face) if b else face
                pm = im.astype(np.float32); pm[..., :3] *= pm[..., 3:4] / 255.0
                col.append(cv2.resize(pm.astype(np.uint8), None, fx=scale, fy=scale, interpolation=cv2.INTER_AREA))
            row.append(col)
        out.append(row)
    return out


if __name__ == "__main__":
    S = build(0.36); t = []
    for b, w, l in [(0, 1, 0), (0, 1, 3), (0, 1, 5), (0, 2, 8), (0, 0, 6), (1, 1, 2)]:
        s = S[b][w][l].astype(np.float32); bg = np.full(s.shape[:2] + (3,), (90, 60, 30), np.float32)
        t.append((bg * (1 - s[..., 3:4] / 255) + s[..., :3]).astype(np.uint8)[:560, 180:700])
    cv2.imwrite("cow_test.jpg", np.vstack([np.hstack(t[:3]), np.hstack(t[3:])]))
    s = S[0][1][0].astype(np.float32); cv2.imwrite("cow_cut.jpg", (np.full(s.shape[:2] + (3,), (200, 60, 200), np.float32) * (1 - s[..., 3:4] / 255) + s[..., :3]).astype(np.uint8))

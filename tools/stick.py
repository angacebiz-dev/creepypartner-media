"""Stick-figure explainer clips for Creepy Partner (chalk on dark slate, non-graphic).
Usage: python3 stick.py scene.json out.mp4
scene: {"dur": s, "title": "...", "sub": "...", "items": [...]}
items:
  {"t":[a,b], "lines":[[[x,y],...], ...], "w":6, "col":"chalk|red|gold"}   progressively drawn polylines
  {"t":[a,b], "circle":[x,y,r], ...}                                       progressively drawn circle
  {"t":[a,b], "fig":[poseA, poseB]}  pose = {"x","y","s","la","ra","ll","rl","lean","head"} angles in deg (0 = down)
  {"t":[a,b], "walk":{"x0","x1","y","s"}}                                  walking figure
  {"t":[a,b], "text":"...", "xy":[x,y], "size":60, "col":"gold"}          fade-in text
  {"t":[a,b], "stamp":"REAL", "col":"red"}                                  stamp slam
  {"t":[a,b], "spin":[x,y,r,spokes]}                                        rotating wheel/screw
Coordinates are on a 1080x1920 canvas.
"""
import sys, json, math, subprocess
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np

W, H, FPS = 1080, 1920, 30
F = "/home/claude/partner/fonts/"
COL = {"chalk": (232, 226, 208), "red": (200, 40, 36), "gold": (242, 196, 62), "dim": (120, 114, 100)}

def bg():
    rng = np.random.default_rng(7)
    a = np.zeros((H, W, 3), np.float32); a[:] = (22, 20, 18)
    a += rng.normal(0, 6, (H, W, 1))
    yy, xx = np.mgrid[0:H, 0:W]
    v = 1 - 0.55 * (((xx - W / 2) / W) ** 2 + ((yy - H / 2) / H) ** 2) * 2.2
    return Image.fromarray(np.clip(a * v[..., None], 0, 255).astype(np.uint8))

BG = bg()

def ease(p): p = max(0, min(1, p)); return p * p * (3 - 2 * p)

def partial(pts, p):
    """first fraction p of a polyline"""
    seg = [math.dist(pts[i], pts[i + 1]) for i in range(len(pts) - 1)]
    tot = sum(seg) or 1; want = tot * p; out = [pts[0]]
    for i, L in enumerate(seg):
        if want >= L: out.append(pts[i + 1]); want -= L
        else:
            if L > 0:
                f = want / L; a, b = pts[i], pts[i + 1]; out.append((a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f))
            break
    return out

def line(d, pts, col, w):
    pts = [tuple(map(float, p)) for p in pts]
    if len(pts) >= 2:
        d.line(pts, fill=col, width=w, joint="curve")
        for p in (pts[0], pts[-1]):
            d.ellipse([p[0] - w / 2, p[1] - w / 2, p[0] + w / 2, p[1] + w / 2], fill=col)

def limb(x, y, ang, L):
    r = math.radians(ang); return (x + math.sin(r) * L, y + math.cos(r) * L)

def figure(d, P, col=COL["chalk"]):
    s = P.get("s", 1.0); x, y = P["x"], P["y"]; lean = math.radians(P.get("lean", 0)); w = int(10 * s)
    torso = 170 * s
    nx, ny = x + math.sin(lean) * torso * -1, y - math.cos(lean) * torso   # neck
    hr = 48 * s; hx, hy = nx + math.sin(lean) * -hr, ny - math.cos(lean) * hr
    hx += P.get("head", 0) * s
    d.ellipse([hx - hr, hy - hr, hx + hr, hy + hr], outline=col, width=w)
    line(d, [(x, y), (nx, ny)], col, w)
    sx, sy = x + (nx - x) * 0.85, y + (ny - y) * 0.85
    for a in ("la", "ra"):
        ang = P.get(a, 20 if a == "la" else -20)
        e = limb(sx, sy, ang, 80 * s); h = limb(*e, ang + P.get(a + "2", 0), 80 * s)
        line(d, [(sx, sy), e, h], col, w)
    for a in ("ll", "rl"):
        ang = P.get(a, 12 if a == "ll" else -12)
        k = limb(x, y, ang, 95 * s); f = limb(*k, ang + P.get(a + "2", 0), 95 * s)
        line(d, [(x, y), k, f], col, w)

def lerp_pose(a, b, p):
    keys = set(a) | set(b); return {k: a.get(k, b.get(k, 0)) + (b.get(k, a.get(k, 0)) - a.get(k, b.get(k, 0))) * p for k in keys}

def font(n, size):
    return ImageFont.truetype(F + n, size)

def render(scene, out):
    dur = scene["dur"]; n = int(dur * FPS)
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                           "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    tf = font("Anton-Regular.ttf", 92); sf = font("SpecialElite.ttf", 46)
    for i in range(n):
        t = i / FPS; im = BG.copy(); d = ImageDraw.Draw(im)
        if scene.get("title"):
            d.text((W / 2, 250), scene["title"], font=tf, fill=COL["gold"], anchor="mm")
        if scene.get("sub"):
            d.text((W / 2, 350), scene["sub"], font=sf, fill=COL["chalk"], anchor="mm")
        stamp = None
        for it in scene["items"]:
            a, b = it["t"]; col = COL.get(it.get("col", "chalk")); w = it.get("w", 8)
            if t < a: continue
            p = ease((t - a) / max(b - a, 1e-3))
            if "lines" in it:
                for pl in it["lines"]:
                    line(d, partial(pl, p), col, w)
            elif "circle" in it:
                cx, cy, r = it["circle"]; k = max(2, int(64 * p))
                pts = [(cx + r * math.cos(2 * math.pi * j / 64), cy + r * math.sin(2 * math.pi * j / 64)) for j in range(k + 1)]
                line(d, pts, col, w)
            elif "fig" in it:
                A, B = it["fig"]; figure(d, lerp_pose(A, B, p), col)
            elif "walk" in it:
                wk = it["walk"]; x = wk["x0"] + (wk["x1"] - wk["x0"]) * min(1, (t - a) / max(b - a, 1e-3))
                ph = math.sin((t - a) * 9) * 25 if t < b else 0
                figure(d, {"x": x, "y": wk["y"], "s": wk.get("s", 1), "ll": ph, "rl": -ph, "la": -ph * 0.8, "ra": ph * 0.8}, col)
            elif "text" in it:
                c = tuple(int(v * min(1, (t - a) / 0.4)) for v in col)
                d.text(tuple(it["xy"]), it["text"], font=font(it.get("font", "SpecialElite.ttf"), it.get("size", 56)), fill=c, anchor="mm")
            elif "spin" in it:
                cx, cy, r, k = it["spin"]; ang = (t - a) * it.get("speed", 1.5)
                d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=col, width=w)
                for j in range(k):
                    th = ang + 2 * math.pi * j / k
                    line(d, [(cx, cy), (cx + r * math.cos(th), cy + r * math.sin(th))], col, w)
            elif "stamp" in it:
                stamp = (it, t - a)
        if stamp:
            it, dt = stamp; sc = max(1.0, 1.8 - dt * 4); txt = it["stamp"]
            s = Image.new("RGBA", (900, 360), (0, 0, 0, 0)); sd = ImageDraw.Draw(s); c = COL.get(it.get("col", "red"))
            sd.rounded_rectangle([20, 20, 880, 340], 30, outline=c + (255,), width=18)
            sd.text((450, 185), txt, font=font("Anton-Regular.ttf", 230), fill=c + (255,), anchor="mm")
            s = s.rotate(-8, expand=True, resample=Image.BICUBIC)
            s = s.resize((int(s.width * sc * 0.8), int(s.height * sc * 0.8)), Image.BICUBIC)
            im.paste(s, (int(W / 2 - s.width / 2), int(it.get("y", 1500) - s.height / 2)), s)
        ff.stdin.write(im.tobytes())
    ff.stdin.close(); ff.wait()

if __name__ == "__main__":
    render(json.load(open(sys.argv[1])), sys.argv[2])

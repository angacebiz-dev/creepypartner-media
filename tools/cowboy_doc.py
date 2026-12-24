"""Conspiracy Short with the talking tinfoil cowboy in the bottom-left corner.
Usage: python3 cowboy_doc.py spec.json   (spec folder must hold narr.wav [mono 44.1k] and words.json [[word,start,end],...])
spec: {id, cover:{img,title,focus_y}, comment:"...", shots:[{at,img,mode,x,y,z,tint,label}], text:[{at,to,head,body}], hits:[t,...], punch:[[t0,t1],...]}
Image paths relative to /home/claude/partner/wk. Narration starts 0.5 s in (after the cover flash). All times are narration times."""
import json, math, os, re, subprocess, sys
import cv2, numpy as np, soundfile as sf
from PIL import Image, ImageDraw, ImageFont
from scipy.io import wavfile
from scipy.signal import butter, sosfilt
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, "/home/claude/partner")
import cowboy
from cover import make_cover

WK = "/home/claude/partner/wk/"; FONTS = "/home/claude/partner/fonts/"
W, H, FPS = 1080, 1920, 30
LEAD, OUTRO = 0.5, 3.4
PH = H                         # photos fill the whole screen (Lodo, Dec 23)
LUFS = -20                     # Lodo: the voice was far too loud at -14/-15
spec = json.load(open(sys.argv[1])); os.chdir(os.path.dirname(os.path.abspath(sys.argv[1])))
va, SR = sf.read("narr.wav"); assert SR == 44100 and va.ndim == 1
WORDS = json.load(open("words.json"))
TALK = len(va) / SR
TOTAL = LEAD + TALK + 0.25 + OUTRO
N = int(TOTAL * FPS)
A = lambda s: ImageFont.truetype(FONTS + "Anton-Regular.ttf", s)
DJ = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 26)

# ---------- cowboy ----------
SC = 0.235
SP = cowboy.build(SC); sh, sw = SP[0][0][0].shape[:2]
hop = SR / FPS
env = np.zeros(N); cen = np.zeros(N)
for i in range(N):
    a0 = int((i / FPS - LEAD) * SR); seg = va[max(a0, 0):max(a0 + int(hop * 1.3), 0)] if a0 > -hop else va[:0]
    if len(seg) > 200:
        env[i] = np.sqrt(np.mean(seg ** 2)); s = np.abs(np.fft.rfft(seg * np.hanning(len(seg)))); f = np.fft.rfftfreq(len(seg), 1 / SR)
        cen[i] = (s * f).sum() / (s.sum() + 1e-9)
ref = np.percentile(env[env > 1e-4], 92)
op = np.clip((env / ref - 0.07) / 0.8, 0, 1) ** 0.75
sm = np.zeros(N)
for i in range(N):
    p = sm[i - 1] if i else 0; k = 0.75 if op[i] > p else 0.55; sm[i] = p + (op[i] - p) * k
LV = np.clip(np.round(sm * (cowboy.LEVELS - 1)), 0, cowboy.LEVELS - 1).astype(int)
vo = cen[env > ref * 0.2]; q1, q2 = np.percentile(vo, 35), np.percentile(vo, 70)
WI = np.where(cen < q1, 0, np.where(cen < q2, 1, 2))
rng = np.random.default_rng(5); BL = np.zeros(N, int); t = 1.4
while t < TOTAL:
    i = int(t * FPS); BL[i:i + 4] = 1; t += rng.uniform(2.2, 4.6)
slow = np.convolve(sm, np.ones(7) / 7, "same")
PUNCH = np.zeros(N)
for a, b in spec.get("punch", []):
    PUNCH[int((a + LEAD) * FPS):int((b + LEAD) * FPS)] = 1
PUNCH = np.convolve(PUNCH, np.ones(5) / 5, "same")


PADX, PADY = 60, 60
sil = cv2.copyMakeBorder(SP[0][1][0][..., 3], PADY, PADY, PADX, PADX, cv2.BORDER_CONSTANT, value=0)
SHADOW = cv2.convertScaleAbs(cv2.GaussianBlur(cv2.dilate(sil, np.ones((9, 9), np.uint8)), (0, 0), 13), alpha=0.8)


def put_cowboy(fr, i):
    """whole figure, small, bottom-left corner, soft dark halo so he reads on any photo"""
    t = i / FPS; s = SP[BL[i]][WI[i]][LV[i]]
    z = 1 + 0.09 * PUNCH[i] + 0.005 * math.sin(t * 2.1); ang = 0.8 * math.sin(t * 1.3) + 1.3 * (slow[i] - 0.35)
    intro = min(max((t - 0.42) / 0.22, 0), 1); intro = 1 - (1 - intro) ** 3
    x_, y_ = 6, H - sh + 4
    y0 = y_ - 110; bw, bh = sw + 110, H - y0
    M = cv2.getRotationMatrix2D((sw * 0.5, sh), ang, z); M[0, 2] += x_ - (1 - intro) * 650; M[1, 2] += y_ - y0 - 5 * slow[i]
    roi = fr[y0:, :bw]
    Ms = M.copy(); Ms[:, 2] -= M[:, :2] @ np.array([PADX, PADY]); 
    shd = cv2.warpAffine(SHADOW, Ms, (bw, bh)); roi[:] = cv2.multiply(roi, cv2.cvtColor(255 - shd, cv2.COLOR_GRAY2BGR), scale=1 / 255.0)
    o = cv2.warpAffine(s, M, (bw, bh), flags=cv2.INTER_LINEAR, borderValue=(0, 0, 0, 0))
    roi[:] = cv2.add(cv2.multiply(roi, cv2.cvtColor(255 - o[..., 3], cv2.COLOR_GRAY2BGR), scale=1 / 255.0), o[..., :3])


# ---------- photos ----------
CR = {}
def credit(path, label):
    cf = os.path.dirname(WK + path) + "/credits.json"
    if cf not in CR: CR[cf] = json.load(open(cf)) if os.path.exists(cf) else {}
    m = CR[cf].get(os.path.basename(path), {})
    who = re.sub(r"\s+", " ", m.get("artist") or "Unknown")[:34]
    c = f"Photo: {who} / {m.get('license', '?')} / {m.get('src', 'Flickr')}"
    return (label + "\n" if label else "") + c

BASE = {}
def base(s):
    k = (s["img"], s.get("tint"))
    if k not in BASE:
        im = cv2.imread(WK + s["img"])
        if im.shape[1] < 1500:   # clean 2x upscale + light sharpen for full screen
            im = cv2.fastNlMeansDenoisingColored(im, None, 9 if s.get('soft') else 3, 9 if s.get('soft') else 4, 5, 15)
            im = cv2.resize(im, None, fx=2, fy=2, interpolation=cv2.INTER_LANCZOS4); im = im if s.get('soft') else cv2.addWeighted(im, 1.4, cv2.GaussianBlur(im, (0, 0), 2.2), -0.4, 0)
        tint = s.get("tint")
        if tint in ("grey", "greydark"):
            g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY); im = cv2.cvtColor(g, cv2.COLOR_GRAY2BGR)
        if tint == "night":
            im = cv2.convertScaleAbs(im, alpha=0.5); im = cv2.merge([cv2.convertScaleAbs(im[..., 0], alpha=1.25), im[..., 1], cv2.convertScaleAbs(im[..., 2], alpha=0.78)])
        if tint in ("dark", "greydark"): im = cv2.convertScaleAbs(im, alpha=0.55)
        BASE[k] = im
    return BASE[k]

yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
v = 1.0 - 0.55 * np.clip((((xx - W / 2) / W) ** 2 + ((yy - H * .42) / H) ** 2) * 1.7, 0, 1)
VIG = np.repeat((v * 255).astype(np.uint8)[..., None], 3, 2)
GR = [cv2.cvtColor(np.clip(rng.normal(9, 5, (H, W)), 0, 255).astype(np.uint8), cv2.COLOR_GRAY2BGR) for _ in range(5)]
SH = spec["shots"]


def photo(fr, s, p):
    im = base(s); ih, iw = im.shape[:2]
    c = max(W / iw, PH / ih) * s.get("z", 1.0)
    m = s.get("mode", "in"); z = c * {"in": 1.02 + 0.11 * p, "out": 1.13 - 0.11 * p, "left": 1.08, "right": 1.08}[m]
    fx, fy = s.get("x", 0.5), s.get("y", 0.5)
    if m == "left": fx = fx + 0.08 - 0.16 * p
    if m == "right": fx = fx - 0.08 + 0.16 * p
    vw, vh = W / z, PH / z
    cx = min(max(fx * iw, vw / 2), iw - vw / 2); cy = min(max(fy * ih, vh / 2), ih - vh / 2)
    M = np.float32([[z, 0, W / 2 - cx * z], [0, z, PH / 2 - cy * z]])
    o = cv2.warpAffine(im, M, (W, PH), flags=cv2.INTER_CUBIC if z > 1.2 else cv2.INTER_AREA, borderMode=cv2.BORDER_REPLICATE)
    fr[:] = o


LAY = {}
def blit(fr, key, draw):
    if key not in LAY:
        im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); draw(ImageDraw.Draw(im)); a = np.asarray(im); al = a[..., 3]
        ys, xs = np.where(al > 0); y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
        rgb = a[y0:y1, x0:x1, 2::-1].astype(np.float32) * (al[y0:y1, x0:x1, None] / 255.0)
        LAY[key] = (y0, y1, x0, x1, rgb.astype(np.uint8), cv2.cvtColor(255 - al[y0:y1, x0:x1], cv2.COLOR_GRAY2BGR))
    y0, y1, x0, x1, rgb, inv = LAY[key]
    fr[y0:y1, x0:x1] = cv2.add(cv2.multiply(fr[y0:y1, x0:x1], inv, scale=1 / 255.0), rgb)


def ctext(d, y, s, f, fill, sw=7):
    d.text(((W - d.textlength(s, font=f)) / 2, y), s, font=f, fill=fill, stroke_width=sw, stroke_fill=(0, 0, 0, 255))


def wrap(s, f, mx):
    d = ImageDraw.Draw(Image.new("L", (4, 4))); out = [""]
    for w in s.split():
        c = (out[-1] + " " + w).strip()
        if d.textlength(c, font=f) > mx: out.append(w)
        else: out[-1] = c
    return out


def headline(x):
    def f(d):
        ft = A(96); L = wrap(x["body"].upper(), ft, 930); y = 330
        if x.get("head"):
            hf = A(44); tw = d.textlength(x["head"].upper(), font=hf); d.rectangle((W / 2 - tw / 2 - 22, y - 78, W / 2 + tw / 2 + 22, y - 10), fill=(255, 214, 0, 255)); d.text((W / 2 - tw / 2, y - 76), x["head"].upper(), font=hf, fill=(0, 0, 0, 255))
        for i, l in enumerate(L): ctext(d, y + 14 + i * 116, l, ft, (255, 255, 255, 255), 8)
    return f


# captions: up to 3 words, active word yellow
CH = []; cur = []
for w in WORDS:
    cur.append(w)
    if len(cur) == 3 or re.search(r"[.,?!]$", w[0]): CH.append(cur); cur = []
if cur: CH.append(cur)
cl = lambda s: re.sub(r'[".,!]', "", s).upper()
def caption(ch, k):
    def f(d):
        sz = 98; txt = [cl(w[0]) for w in ch]
        while d.textlength(" ".join(txt), font=A(sz)) > 980: sz -= 4
        ft = A(sz); x = (W - d.textlength(" ".join(txt), font=ft)) / 2
        for j, s in enumerate(txt):
            d.text((x, 872), s, font=ft, fill=(255, 214, 0, 255) if j == k else (255, 255, 255, 255), stroke_width=9, stroke_fill=(0, 0, 0, 255)); x += d.textlength(s + " ", font=ft)
    return f


def outro(d):
    L = wrap(spec["comment"].upper(), A(104), 980)
    for i, l in enumerate(L): ctext(d, 210 + i * 126, l, A(104), (255, 214, 0, 255), 9)
    y = 250 + len(L) * 126
    ctext(d, y, "FOLLOW", A(76), (255, 255, 255, 255)); ctext(d, y + 92, "CREEPY PARTNER", A(118), (255, 255, 255, 255), 9)
    ctext(d, y + 250, "@creepypartner", A(58), (230, 230, 230, 255), 5)


def frame(i):
    t = i / FPS; n = t - LEAD; end = LEAD + TALK + 0.25
    fr = np.zeros((H, W, 3), np.uint8)
    j = max([k for k, s in enumerate(SH) if s["at"] <= max(n, SH[0]["at"])]); s = SH[j]
    t0 = s["at"]; t1 = SH[j + 1]["at"] if j + 1 < len(SH) else TALK + 0.25
    if t < end:
        photo(fr, s, min(max((n - t0) / (t1 - t0), 0), 1))
        if n - t0 < 0.07 and j: fr[:PH] = cv2.convertScaleAbs(fr[:PH], alpha=1.5, beta=22)
    else:
        photo(fr, {**SH[spec.get("outro_shot", 0)], "tint": "greydark"}, min((t - end) / OUTRO, 1))
    fr = cv2.multiply(fr, VIG, scale=1 / 255.0); fr = cv2.add(cv2.subtract(fr, (9, 9, 9, 0)), GR[i % 5])
    put_cowboy(fr, i)
    if t < end:
        for x in spec.get("text", []):
            if x["at"] <= n < x["to"]: blit(fr, "h" + str(x["at"]), headline(x))
        c = credit(s["img"], s.get("label"))
        blit(fr, "c" + c, lambda d: d.multiline_text((34, 188), c, font=DJ, fill=(240, 240, 240, 220), stroke_width=3, stroke_fill=(0, 0, 0, 235), spacing=6))
        hd = any(x["at"] <= n < x["to"] for x in spec.get("text", []))
        for ci, ch in enumerate(CH):
            e = CH[ci + 1][0][1] if ci + 1 < len(CH) else ch[-1][2] + 0.3
            if ch[0][1] - 0.02 <= n < min(e - 0.02, ch[-1][2] + 0.45):
                k = max([q for q, w in enumerate(ch) if w[1] - 0.02 <= n] or [0])
                if not hd: blit(fr, f"w{ci}_{k}", caption(ch, k))
    else:
        blit(fr, "outro", outro)
    return fr


def ff(cmd): subprocess.run(["ffmpeg", "-loglevel", "error", "-y"] + cmd, check=True)

if "--stills" in sys.argv:
    ts = [float(x) for x in sys.argv[sys.argv.index("--stills") + 1].split(",")]
    cv2.imwrite("stills.jpg", np.hstack([cv2.resize(frame(int(t * FPS)), (405, 720), interpolation=cv2.INTER_AREA) for t in ts])); sys.exit()

# ---------- music bed: drone, uneasy music box, heartbeat, hits ----------
n = int(SR * TOTAL); t = np.arange(n) / SR; r2 = np.random.default_rng(3)
lp = lambda x, hi: sosfilt(butter(4, hi, btype="low", fs=SR, output="sos"), x)
def ev(s, a, d):
    e = np.zeros(n); i0 = int(s * SR); q = np.concatenate([np.linspace(0, 1, max(int(a * SR), 1)), np.exp(-np.linspace(0, 6, int(d * SR)))])
    if 0 <= i0 < n: e[i0:i0 + len(q)] = q[:n - i0]
    return e
lfo = 0.6 + 0.4 * np.sin(2 * np.pi * 0.06 * t)
dr = (np.sin(2 * np.pi * 36.7 * t) + .7 * np.sin(2 * np.pi * 37.3 * t) + .5 * np.sin(2 * np.pi * 55 * t) + .25 * np.sin(2 * np.pi * 110 * t + np.sin(2 * np.pi * .15 * t)) + .12 * np.sin(2 * np.pi * 116.5 * t)) * lfo + .6 * lp(r2.standard_normal(n), 110)
dr /= np.abs(dr).max(); mb = np.zeros(n); NT = [440, 523.25, 659.25, 622.25, 415.3, 523.25, 440, 392]
for k, s in enumerate(np.arange(LEAD + 2.5, TOTAL - 2, 1.5)):
    f = NT[k % 8] * .985; mb += ev(s, .003, 1.3) * (np.sin(2 * np.pi * f * t) + .3 * np.sin(4 * np.pi * f * t))
mb /= np.abs(mb).max(); hb = np.zeros(n)
for s in np.arange(LEAD, TOTAL - 1, 1.5):
    for o, g_ in ((0, 1), (.22, .7)): hb += g_ * ev(s + o, .006, .35) * np.sin(2 * np.pi * 48 * (t - s - o))
hb /= np.abs(hb).max(); ht = np.zeros(n)
for s in [x + LEAD for x in spec.get("hits", [])] + [LEAD + TALK + .25]:
    ht += ev(s, .008, 2.4) * np.sin(2 * np.pi * np.cumsum(np.interp(t, [s, s + 2], [85, 30])) / SR)
ht /= np.abs(ht).max(); bed = .24 * dr + .075 * mb + .22 * hb + .5 * ht
bed *= np.clip(t / .4, 0, 1) * np.clip((TOTAL - t) / 1.2, 0, 1); bed = bed / np.abs(bed).max() * .6
wavfile.write("bed.wav", SR, bed.astype(np.float32))
wavfile.write("voice.wav", SR, np.concatenate([np.zeros(int(LEAD * SR)), va, np.zeros(n - int(LEAD * SR) - len(va))])[:n].astype(np.float32))
make_cover(WK + spec["cover"]["img"], spec["cover"]["title"], "cover.jpg", sub=spec["cover"].get("sub", "CREEPY PARTNER"), focus_y=spec["cover"].get("focus_y", .45))
cov = cv2.resize(cv2.imread("cover.jpg"), (W, H))
if os.path.exists("frames.mp4"): os.remove("frames.mp4")
P = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", "voice.wav", "-i", "bed.wav",
                      "-filter_complex", "[2:a]volume=0.8[b];[1:a][b]amix=inputs=2:duration=longest:normalize=0,loudnorm=I=" + str(LUFS) + ":TP=-3:LRA=11[a]", "-map", "0:v", "-map", "[a]",
                      "-c:v", "libx264", "-preset", "veryfast", "-b:v", "6M", "-maxrate", "8M", "-bufsize", "16M", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
                      "-movflags", "+faststart", "frames.mp4"], stdin=subprocess.PIPE)
for i in range(N):
    fr = cov if i < int(LEAD * FPS) else frame(i)
    P.stdin.write(cv2.cvtColor(fr, cv2.COLOR_BGR2RGB).tobytes())
P.stdin.close(); assert P.wait() == 0
os.replace("frames.mp4", f"CreepyPartner_{spec['id']}.mp4"); print("DONE", spec["id"], round(TOTAL, 1), "s")

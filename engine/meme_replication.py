"""FUN / MEME Reel: drone flight over DNA replication forks -- helicase unzipping the double helix,
DNA polymerase copying each strand 5'->3' (leading strand in one piece, lagging strand in Okazaki
fragments) and proofreading: a wrong letter is added, checked, and cut out.
Pseudo-3D renderer (same approach as meme_drone.py / meme_ribosome.py): ray-cast floor + depth-sorted sprites.
  python3 meme_replication.py test 1 5 9 14     -> PNG test frames
  python3 meme_replication.py sheet             -> contact sheet every 0.5 s
  python3 meme_replication.py render K N        -> part K of N (mp4, no audio)
  python3 meme_replication.py audio             -> music.wav
"""
import sys, os, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import soundfile as sf

W, H, FPS = 1080, 1920, 30
DUR = 16.0
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = "meme_replication"
FB = "/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf"
FM = "/usr/share/fonts/opentype/inter/Inter-SemiBold.otf"
MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"
F = 980.0
CX, CY = W / 2, 1040
FOG = np.array([30, 14, 52], float)

def hexc(h): h = h.lstrip("#"); return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], float)
def ease(x): x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)
def seg(x, a, b): return float(np.clip((x - a) / (b - a), 0, 1))

# ---------------- world constants ----------------
B = 12.0                   # spacing between bases (world units)
BEAT = 0.31                # one new base per 8th note (stylised speed, not real-time)
V = B / BEAT               # fork speed, world units / s
XS, XE = -2400.0, 2400.0
MZ = 10.0
LEAD_LAG = 40.0            # leading-strand polymerase sits this far behind the helicase
LF = 96.0                  # Okazaki fragment spacing (stylised)
Q, PD = 3.2, 1.0           # proofreading pause every Q s, lasting PD s
HERO_Y = -200.0

# ---------------- camera ----------------
KEYS = [(0.0, (-380, -2200, 1150), (80, -220, 0)),
        (4.5, (-300, -1300, 600), (120, -210, 20)),
        (8.5, (40, -760, 300), (250, -200, 30)),
        (12.5, (240, -560, 210), (360, -190, 30)),
        (16.0, (420, -470, 180), (520, -170, 30))]
def crom(p0, p1, p2, p3, u):
    return 0.5 * (2 * p1 + (-p0 + p2) * u + (2 * p0 - 5 * p1 + 4 * p2 - p3) * u ** 2 + (-p0 + 3 * p1 - 3 * p2 + p3) * u ** 3)
def cam(t):
    ts = [k[0] for k in KEYS]; Pp = [np.array(k[1], float) for k in KEYS]; L = [np.array(k[2], float) for k in KEYS]
    i = max(0, min(len(ts) - 2, np.searchsorted(ts, t, side="right") - 1))
    u = ease((t - ts[i]) / (ts[i + 1] - ts[i])) * 0.5 + 0.5 * (t - ts[i]) / (ts[i + 1] - ts[i])
    g = lambda A, j: A[max(0, min(len(A) - 1, j))]
    pos = crom(g(Pp, i - 1), g(Pp, i), g(Pp, i + 1), g(Pp, i + 2), u)
    tgt = crom(g(L, i - 1), g(L, i), g(L, i + 1), g(L, i + 2), u)
    fw = tgt - pos; fw /= np.linalg.norm(fw)
    up = np.array([0, 0, 1.0]); rt = np.cross(fw, up); rt /= np.linalg.norm(rt)
    roll = 0.07 * np.sin(2 * np.pi * t / DUR * 1.2)
    cu = np.cross(rt, fw)
    rt, cu = rt * np.cos(roll) + cu * np.sin(roll), cu * np.cos(roll) - rt * np.sin(roll)
    return pos, fw, rt, cu

def proj(Pt, C):
    pos, fw, rt, cu = C
    d = np.asarray(Pt, float) - pos
    z = d @ fw; x = d @ rt; y = d @ cu
    return CX + F * x / np.maximum(z, 1e-3), CY - F * y / np.maximum(z, 1e-3), z

def fogk(z): return float(np.clip((z - 350) / 3000, 0, 0.88))

# ---------------- nucleoplasm floor (ray cast) ----------------
GW, GH = 270, 480
gy, gx = np.mgrid[0:GH, 0:GW].astype(float)
def ground(C):
    pos, fw, rt, cu = C
    sx = (gx + 0.5) * W / GW; sy = (gy + 0.5) * H / GH
    dx = (sx - CX) / F; dy = -(sy - CY) / F
    ray = fw[None, None, :] + dx[..., None] * rt + dy[..., None] * cu
    hit = ray[..., 2] < -1e-4
    tz = -pos[2] / np.where(hit, ray[..., 2], -1e-4)
    X = pos[0] + ray[..., 0] * tz; Y = pos[1] + ray[..., 1] * tz
    n = (np.sin(X / 67) * np.sin(Y / 49) + 0.6 * np.sin((X + Y) / 41) + 0.4 * np.sin(X / 19 + np.sin(Y / 29))) / 2.0
    blobs = np.clip(np.sin(X / 150 + 0.7) * np.sin(Y / 130 + 1.1) * 1.6 - 0.6, 0, 1)
    col = hexc("#3A1D63") + n[..., None] * 20 + blobs[..., None] * hexc("#6D3FA8") * 0.30
    dist = tz * np.linalg.norm(ray, axis=-1)
    col = np.where((dist > 2400)[..., None], hexc("#3A1D63") + 6, col)
    fk = np.clip((dist - 350) / 3000, 0, 0.88)[..., None]
    col = col * (1 - fk) + FOG * fk
    sky = hexc("#0D0618") + (hexc("#2A1446") - hexc("#0D0618")) * np.clip(1 - gy / GH * 2, 0, 1)[..., None]
    col = np.where(hit[..., None], col, sky)
    im = Image.fromarray(np.clip(col, 0, 255).astype(np.uint8), "RGB").resize((W, H), Image.BICUBIC)
    return im.filter(ImageFilter.GaussianBlur(1.6)).convert("RGBA")

# ---------------- sprites ----------------
def sphere(r, col, spec=0.5):
    s = int(2 * r + 4); y, x = np.mgrid[0:s, 0:s].astype(float)
    nx, ny = (x - s / 2) / r, (y - s / 2) / r; r2 = nx ** 2 + ny ** 2
    nz = np.sqrt(np.clip(1 - r2, 0, 1)); m = np.clip((1 - np.sqrt(r2)) * r, 0, 1)
    lx, ly, lz = -0.4, -0.55, 0.73
    dif = np.clip(nx * lx + ny * ly + nz * lz, 0, 1)
    rgb = col[None, None, :] / 255 * (0.3 + 0.85 * dif)[..., None]
    sp = np.clip((nx * lx + ny * ly + nz * (lz + 1)) / np.sqrt(lx * lx + ly * ly + (lz + 1) ** 2), 0, 1) ** 35 * spec
    rgb = rgb + sp[..., None]
    return Image.fromarray(np.dstack([np.clip(rgb, 0, 1) * 255, m * 255]).astype(np.uint8), "RGBA")
def torus(r, col):
    """helicase: a ring seen from above-ish (hexameric ring look)"""
    s = int(2 * r + 4); y, x = np.mgrid[0:s, 0:s].astype(float)
    nx, ny = (x - s / 2) / r, (y - s / 2) / r; rr = np.sqrt(nx ** 2 + ny ** 2)
    ring = np.clip(1 - np.abs(rr - 0.66) / 0.34, 0, 1)
    m = np.clip(ring * 6, 0, 1)
    ang = np.arctan2(ny, nx)
    lobes = 0.85 + 0.15 * np.cos(6 * ang)
    sh = np.sqrt(np.clip(ring, 0, 1)) * lobes * (0.55 + 0.45 * np.clip(-(nx + ny) * 0.7 + 0.6, 0, 1))
    rgb = col[None, None, :] / 255 * (0.35 + 0.8 * sh)[..., None]
    return Image.fromarray(np.dstack([np.clip(rgb, 0, 1) * 255, m * 255]).astype(np.uint8), "RGBA")
BASECOL = {"A": "#F87171", "T": "#FBBF24", "G": "#34D399", "C": "#60A5FA"}
COMP = {"A": "T", "T": "A", "G": "C", "C": "G"}
BASE = {"heli": torus(64, hexc("#FB923C")), "pol": sphere(64, hexc("#38BDF8"), 0.6),
        "polL": sphere(64, hexc("#7DD3FC"), 0.6), "prim": sphere(24, hexc("#F472B6"), 0.8)}
for k, v in BASECOL.items(): BASE["b" + k] = sphere(24, hexc(v), 0.7)
for k, v in BASECOL.items(): BASE["n" + k] = sphere(24, hexc(v) * 0.75 + 255 * 0.25, 0.9)   # new strand: lighter
_SC = {}
def spr(key, d, fk):
    d = int(max(3, min(1400, d))); fb = round(fk * 10) / 10
    k = (key, d, fb)
    if k not in _SC:
        if len(_SC) > 6000: _SC.clear()
        im = BASE[key].resize((d, d), Image.BILINEAR)
        if fb > 0:
            a = np.asarray(im).astype(float)
            a[..., :3] = a[..., :3] * (1 - fb) + FOG * fb
            im = Image.fromarray(a.astype(np.uint8), "RGBA")
        _SC[k] = im
    return _SC[k]
_GC = {}
def glow(d, col):
    s = int(max(4, min(900, d))); k = (s, col)
    if k not in _GC:
        if len(_GC) > 800: _GC.clear()
        y, x = np.mgrid[0:s, 0:s].astype(float); r = np.hypot(x - s / 2, y - s / 2) / (s / 2)
        a = np.clip(1 - r, 0, 1) ** 2.2
        c = hexc(col)
        _GC[k] = Image.fromarray(np.dstack([np.full((s, s), c[0]), np.full((s, s), c[1]), np.full((s, s), c[2]), a * 170]).astype(np.uint8), "RGBA")
    return _GC[k]

# ---------------- world: DNA lines, one replication fork each ----------------
rng = np.random.default_rng(25)
XB = np.arange(XS, XE, B)
LINES = []        # dict(ry, x0, ph, seq, off)
for ry in np.arange(-1700, 1500, 250):
    hero = abs(ry - HERO_Y) < 1
    LINES.append(dict(ry=float(ry) + (0 if hero else rng.uniform(-30, 30)),
                      x0=40.0 if hero else rng.uniform(-900, 900),
                      ph=0.0 if hero else rng.uniform(0, Q),
                      seq="".join(rng.choice(list("ATGC"), len(XB))),
                      off=rng.uniform(0, LF), hero=hero))
HERO = [i for i, L in enumerate(LINES) if L["hero"]][0]

def paused(t, ph):
    """seconds of proofreading pause before time t"""
    if t <= ph: return 0.0
    k = np.arange(0, int((t - ph) / Q) + 1)
    return float(np.clip(t - (ph + k * Q), 0, PD).sum())
def pause_u(t, ph):
    """position inside the current pause (0..1) or None"""
    if t < ph: return None
    u = (t - ph) % Q
    return u / PD if u < PD else None
def fork_x(L, t): return L["x0"] + V * (t - paused(t, L["ph"]))
def sep(d): return 8 + 52 * ease(np.clip(d / 160, 0, 1)) * (d > 0)
def lagging(L, xf):
    """filled lagging-strand region list [(a, b)], primer positions, lagging polymerase x + hop height"""
    off = L["off"]
    kmax = int(np.floor((xf - LEAD_LAG - off) / LF))
    regs, prims = [], []
    polx, hop = None, 0.0
    for k in range(kmax, kmax - 60, -1):
        s = off + k * LF; lo = s - LF + B
        if s < XS - LF: break
        p = (xf - s - LEAD_LAG) / LF
        if p < 0: continue
        if p >= 1 or k < kmax:
            regs.append((lo, s))
        else:
            if p < 0.7:
                front = s - (p / 0.7) * (LF - B); regs.append((front, s)); polx = front
            else:
                regs.append((lo, s)); w = ease((p - 0.7) / 0.3)
                polx = lo + (s + LF - lo) * w; hop = 45 * np.sin(np.pi * w)
        prims.append(s)
    return regs, prims, polx, hop

def line_items(li, C, items, t):
    L = LINES[li]; ry = L["ry"]; seq = L["seq"]
    xf = fork_x(L, t)
    d = xf - XB
    sp = sep(d)
    pts = []    # (x, y, z, key, radius)
    top = [(XB[j], ry + sp[j], MZ, "b" + seq[j]) for j in range(len(XB))]
    bot = [(XB[j], ry - sp[j], MZ, "b" + COMP[seq[j]]) for j in range(len(XB))]
    pts += top + bot
    xl = xf - LEAD_LAG
    for j in np.nonzero(XB < xl)[0]:
        pts.append((XB[j], ry + sp[j] - 16, MZ, "n" + COMP[seq[j]]))
    regs, prims, polx, hop = lagging(L, xf)
    for (a, b) in regs:
        js = np.nonzero((XB >= a - 1e-6) & (XB <= b + 1e-6))[0]
        for j in js:
            key = "prim" if XB[j] > b - 2 * B + 1e-6 else "n" + seq[j]
            pts.append((XB[j], ry - sp[j] + 16, MZ, key))
    P = np.array([[p[0], p[1], p[2]] for p in pts]); keys = [p[3] for p in pts]
    pos, fw, rt, cu = C
    D = P - pos; z = D @ fw
    px = CX + F * (D @ rt) / np.maximum(z, 1e-3); py = CY - F * (D @ cu) / np.maximum(z, 1e-3)
    vis = (z > 110) & (z < 3800) & (px > -100) & (px < W + 100) & (py > -100) & (py < H + 100)
    for j in np.nonzero(vis)[0]:
        dd = F * 11 / z[j]
        if z[j] < 1700: items.append((z[j], "spr", keys[j], px[j], py[j], dd))
        else: items.append((z[j], "dot", keys[j], px[j], py[j], dd))
    # proteins
    hx, hy, hz = proj([xf + 4, ry, 34], C)
    if hz > 150: items.append((hz, "spr", "heli", hx, hy, F * 70 / hz))
    pu = pause_u(t, L["ph"])
    wob = 0.0 if pu is None else -6 * np.sin(np.pi * seg(pu, 0.3, 0.65))
    lx, ly, lz = proj([xl + 6 + wob, ry + sep(LEAD_LAG) - 12, 30], C)
    if lz > 150: items.append((lz - 2, "spr", "pol", lx, ly, F * 54 / lz))
    if polx is not None:
        dd = xf - polx
        ax, ay, az = proj([polx - 4, ry - sep(dd) + 12, 30 + hop], C)
        if az > 150: items.append((az - 2, "spr", "polL", ax, ay, F * 50 / az))
    # proofreading: wrong base just added ahead of the polymerase, flagged red, then cut out
    if pu is not None:
        j = int(np.argmin(np.abs(XB - (xl + B))))
        right = COMP[seq[j]]; wrong = {"A": "G", "T": "C", "G": "A", "C": "T"}[right]
        e = ease(seg(pu, 0.5, 1.0))
        Pt = np.array([xl + B + 14 + 40 * e, ry + sep(LEAD_LAG) - 16 - 50 * e, MZ + 26 + 200 * e])
        sx, sy, sz = proj(Pt, C)
        sc = ease(seg(pu, 0.0, 0.15)) * (1 - ease(seg(pu, 0.8, 1.0)))
        if sz > 150 and sc > 0.02:
            items.append((sz - 60, "glowspr", "n" + wrong, sx, sy, F * 20 * sc / sz, "#EF4444"))

def frame(f):
    t = f / FPS
    C = cam(t)
    im = ground(C)
    items = []
    for li in range(len(LINES)): line_items(li, C, items, t)
    items.sort(key=lambda it: -it[0])
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for it in items:
        z = it[0]; fk = fogk(z)
        key, x, y, dd = it[2], it[3], it[4], it[5]
        if dd < 1.2 or x + dd < 0 or x - dd > W or y + dd < 0 or y - dd > H: continue
        if it[1] == "dot":
            col = (BASE[key].getpixel((BASE[key].width // 2, BASE[key].height // 2))[:3])
            c = tuple(int(v) for v in (np.array(col) * (1 - fk) + FOG * fk)) + (230,)
            r = max(0.8, dd / 2); d.ellipse([x - r, y - r, x + r, y + r], fill=c)
            continue
        if it[1] == "glowspr":
            g = glow(dd * 3.2, it[6]); lay.alpha_composite(g, (int(x - g.width / 2), int(y - g.height / 2)))
        s = spr(key, dd, fk); lay.alpha_composite(s, (int(x - s.width / 2), int(y - s.height / 2)))
    im.alpha_composite(lay)
    im = Image.alpha_composite(im, VIG)
    for (t0, t1, what, txt, col) in LABELS:
        a = ease(seg(t, t0, t0 + 0.35)) * (1 - ease(seg(t, t1 - 0.35, t1)))
        if a <= 0.01: continue
        x, y, z = anchor(what, t, C)
        a *= seg(y, 640, 760) * (1 - seg(y, 1380, 1480)) * seg(x, 60, 140) * (1 - seg(x, 940, 1020))
        if a <= 0.01: continue
        pin(im, x, y, txt, col, a)
    pu = pause_u(t, LINES[HERO]["ph"])
    if pu is not None and 0.12 < pu < 0.6:
        x, y, z = anchor("typo", t, C)
        a = ease(seg(pu, 0.12, 0.2)) * (1 - ease(seg(pu, 0.5, 0.6)))
        r = max(18, F * 26 / z)
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        d.ellipse([x - r, y - r, x + r, y + r], outline=(239, 68, 68, int(255 * a)), width=5)
        bx, by = x + r + 34, y + 6
        d.ellipse([bx - 24, by - 24, bx + 24, by + 24], fill=(239, 68, 68, int(255 * a)))
        d.text((bx, by), "✗", font=FX, fill=(255, 255, 255, int(255 * a)), anchor="mm")
        im.alpha_composite(lay)
    hud(im, t)
    meme(im, t)
    return np.asarray(im.convert("RGB"))

LABELS = [(1.4, 4.4, "heli", "Helicase · the unzipper", "#FB923C"),
          (4.7, 8.3, "pol", "DNA polymerase · the copier", "#38BDF8"),
          (8.6, 12.4, "okaz", "Okazaki fragments · in chunks", "#F472B6"),
          (12.75, 14.1, "typo", "Wrong letter · cut out", "#EF4444")]
def anchor(what, t, C):
    L = LINES[HERO]; ry = L["ry"]; xf = fork_x(L, t); xl = xf - LEAD_LAG
    if what == "heli": return proj([xf + 4, ry, 60], C)
    if what == "pol": return proj([xl + 6, ry + sep(LEAD_LAG) - 12, 56], C)
    if what == "okaz":
        regs, prims, polx, hop = lagging(L, xf)
        a, b = regs[1] if len(regs) > 1 else regs[0]
        xm = (a + b) / 2; return proj([xm, ry - sep(xf - xm) + 16, MZ + 6], C)
    pu = pause_u(t, L["ph"]); e = 0 if pu is None else ease(seg(pu, 0.5, 1.0))
    return proj([xl + B + 14 + 40 * e, ry + sep(LEAD_LAG) - 16 - 50 * e, MZ + 36 + 200 * e], C)

FT = ImageFont.truetype(FB, 58); FS = ImageFont.truetype(FM, 29); FL = ImageFont.truetype(FB, 30); FH = ImageFont.truetype(MONO, 26)
FX = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 36)
WM = Image.open(os.path.join(HERE, "watermark.png")).convert("RGBA"); WM = WM.resize((int(WM.width * 80 / WM.height), 80))

def pin(im, x, y, txt, col, a):
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    c = tuple(int(v) for v in hexc(col))
    tw = d.textlength(txt, font=FL); bw, bh = tw + 56, 64
    bx = np.clip(x - bw / 2, 30, W - 30 - bw); by = y - 170
    d.line([x, y - 10, x, by + bh], fill=c + (230,), width=4)
    d.ellipse([x - 11, y - 11, x + 11, y + 11], fill=c + (255,), outline=(255, 255, 255, 255), width=3)
    d.rounded_rectangle([bx, by, bx + bw, by + bh], radius=32, fill=(20, 8, 36, 225), outline=c + (255,), width=3)
    d.text((bx + 28, by + 15), txt, font=FL, fill=(255, 255, 255, 255))
    if a < 1:
        arr = np.asarray(lay).copy(); arr[..., 3] = (arr[..., 3] * a).astype(np.uint8); lay = Image.fromarray(arr)
    im.alpha_composite(lay)

def make_vig():
    y, x = np.mgrid[0:H, 0:W].astype(float)
    r = np.hypot((x - W / 2) / W, (y - H / 2) / H)
    a = np.clip((r - 0.35) / 0.4, 0, 1) ** 1.5 * 170
    top = np.where(y < 420, 255, np.clip(1 - (y - 420) / 300, 0, 1) ** 1.4 * 245)
    bot = np.clip((y - 1530) / 170, 0, 1) ** 1.2 * 240
    al = np.clip(np.maximum(np.maximum(a, top), bot), 0, 255)
    return Image.fromarray(np.dstack([np.zeros((H, W, 3)), al]).astype(np.uint8), "RGBA")
VIG = make_vig()

def typos(t):
    ph = LINES[HERO]["ph"]
    if t < ph + 0.75 * PD: return 0
    return int((t - ph - 0.75 * PD) // Q) + 1

def hud(im, t):
    d = ImageDraw.Draw(im)
    c = (255, 255, 255, 220); L = 70; m = 60; y0, y1 = 520, 1560
    for (x, y, sx, sy) in [(m, y0, 1, 1), (W - m, y0, -1, 1), (m, y1, 1, -1), (W - m, y1, -1, -1)]:
        d.line([x, y, x + sx * L, y], fill=c, width=5); d.line([x, y, x, y + sy * L], fill=c, width=5)
    cx, cy = W / 2, 1040
    d.line([cx - 34, cy, cx - 12, cy], fill=c, width=3); d.line([cx + 12, cy, cx + 34, cy], fill=c, width=3)
    d.line([cx, cy - 34, cx, cy - 12], fill=c, width=3); d.line([cx, cy + 12, cx, cy + 34], fill=c, width=3)
    if int(t * 2) % 2 == 0: d.ellipse([m + 6, y0 + 22, m + 30, y0 + 46], fill=(239, 68, 68, 255))
    d.text((m + 42, y0 + 18), "REC", font=FH, fill=c)
    d.text((W - m - 250, y0 + 18), "NUCLEUS-CAM", font=FH, fill=c)
    ss = int(t); ff = int((t - ss) * FPS)
    d.text((m + 6, y1 - 50), f"00:00:{ss:02d}:{ff:02d}", font=FH, fill=c)
    s = f"TYPOS FIXED {typos(t):03d}"
    d.text((W - m - d.textlength(s, font=FH), y1 - 50), s, font=FH, fill=(252, 165, 165, 240))

def fit_font(lines, maxw=1000, size=58):
    while size > 40:
        f = ImageFont.truetype(FB, size)
        if max(sum(f.getlength(s) for s, _ in ln) for ln in lines) <= maxw: return f
        size -= 2
    return ImageFont.truetype(FB, size)
M1 = [[("Drone footage of your DNA", 0)], [("making a ", 0), ("copy", 1), (" of itself", 0)]]
M2 = [[("Checks ", 0), ("every letter", 1), (" it adds.", 0)], [("Me: submits my ", 0), ("thesis", 1), (" unread.", 0)]]
FT1, FT2 = fit_font(M1), fit_font(M2)

def meme(im, t):
    d = ImageDraw.Draw(im)
    if t < 8.4:
        a = 1.0 if t < 8.0 else 1 - ease(seg(t, 8.0, 8.4)); L = M1; ft = FT1     # fully drawn on frame 0
    else:
        a = ease(seg(t, 8.4, 8.8)); L = M2; ft = FT2
    if a > 0.01:
        y = 250
        for ln in L:
            tw = sum(d.textlength(s, font=ft) for s, _ in ln); x = (W - tw) / 2
            for s, hl in ln:
                col = (255, 212, 0) if hl else (255, 255, 255)
                d.text((x + 3, y + 4), s, font=ft, fill=(0, 0, 0, int(160 * a)))
                d.text((x, y), s, font=ft, fill=col + (int(255 * a),))
                x += d.textlength(s, font=ft)
            y += 78
    ss = ["real science: helicase unzips DNA; DNA polymerase adds",
          "each new letter 5'→3', checks the pairing and cuts out a",
          "wrong one. One strand is copied in short Okazaki fragments."]
    for k, s in enumerate(ss):
        d.text(((W - d.textlength(s, font=FS)) / 2, 1606 + k * 38), s, font=FS, fill=(235, 225, 245, 235))
    im.alpha_composite(WM, ((W - WM.width) // 2, 1748))

def audio():
    SR = 24000; n = int(DUR * SR); tt = np.arange(n) / SR; rng = np.random.default_rng(4)
    note = lambda m: 440 * 2 ** ((m - 69) / 12)
    beat = 2 * BEAT; bar = 4 * beat
    prog = [[53, 60, 64, 69], [50, 57, 60, 65], [46, 53, 57, 62], [48, 55, 60, 64]]
    pad = np.zeros(n); bass = np.zeros(n); dr = np.zeros(n); arp = np.zeros(n)
    for b in range(int(DUR / bar) + 1):
        c = prog[b % 4]; s0 = int(b * bar * SR); s1 = min(n, int((b + 1) * bar * SR))
        if s0 >= n: break
        sg = tt[s0:s1] - b * bar; env = np.minimum(1, sg / 0.5) * np.clip((bar - sg) / 0.5, 0, 1)
        for m in c:
            for det in (-0.15, 0.15): pad[s0:s1] += env * np.sin(2 * np.pi * note(m) * (1 + det / 100) * sg) + 0.2 * env * np.sin(2 * np.pi * 2 * note(m) * sg)
        for j in range(8):
            st = s0 + int(j * beat / 2 * SR); e = min(n, st + int(0.26 * SR)); q = np.arange(max(0, e - st)) / SR
            if j % 2 == 0: bass[st:e] += np.exp(-q * 7) * np.sin(2 * np.pi * note(c[0] - 12) * q)
            m = c[[0, 2, 1, 3, 2, 1, 3, 2][j]] + 12
            arp[st:e] += np.exp(-q * 11) * np.sin(2 * np.pi * note(m) * q) * (0.6 + 0.4 * np.sin(2 * np.pi * 4 * q))
        for j in range(4):
            st = s0 + int(j * beat * SR)
            if j in (0, 2) and (b >= 1 or j == 2):
                e = min(n, st + int(0.3 * SR)); q = np.arange(max(0, e - st)) / SR
                dr[st:e] += 1.3 * np.exp(-q * 12) * np.sin(2 * np.pi * (48 + 70 * np.exp(-q * 30)) * q)
            if j % 2 == 1 and b >= 1 and st < n - 10:
                e = min(n, st + int(0.18 * SR)); L = max(0, e - st)
                dr[st:e] += 0.5 * np.exp(-np.arange(L) / SR * 20) * np.convolve(rng.normal(0, 1, L), [1, -1], "same")
            for h in (0, 0.5):
                st2 = st + int(h * beat * SR); e2 = min(n, st2 + int(0.035 * SR)); L2 = max(0, e2 - st2)
                if L2 == 0: continue
                dr[st2:e2] += 0.12 * np.diff(rng.normal(0, 1, L2 + 1)) * np.exp(-np.arange(L2) / SR * 90)
    # soft 'tick' each time the hero polymerase adds a base (stops during proofreading pauses)
    ck = np.zeros(n); ph = LINES[HERO]["ph"]
    ts = np.arange(0, DUR, 1 / FPS / 4); g = np.array([t - paused(t, ph) for t in ts])
    for k in range(1, int(g[-1] / BEAT) + 1):
        idx = np.searchsorted(g, k * BEAT)
        if idx >= len(ts): break
        st = int(ts[idx] * SR); L = int(0.05 * SR)
        if st + L >= n: break
        q = np.arange(L) / SR
        ck[st:st + L] += np.sin(2 * np.pi * 1700 * q) * np.exp(-q * 120) + 0.4 * np.sin(2 * np.pi * 2500 * q) * np.exp(-q * 160)
    # error buzz when the wrong letter flashes red, 'snip' + pop when it is cut out
    bz = np.zeros(n); sn = np.zeros(n)
    for k in range(0, 6):
        t0 = ph + k * Q
        if t0 + 0.6 > DUR: break
        st = int((t0 + 0.12) * SR); L = int(0.28 * SR); q = np.arange(L) / SR
        bz[st:st + L] += np.sign(np.sin(2 * np.pi * 140 * q)) * 0.6 * np.exp(-q * 6) * np.minimum(1, q / 0.01)
        st = int((t0 + 0.5) * SR); L = int(0.12 * SR); q = np.arange(L) / SR
        sn[st:st + L] += np.sin(2 * np.pi * (600 + 5000 * q) * q) * np.exp(-q * 30)
        sn[st:st + int(0.02 * SR)] += rng.normal(0, 1, int(0.02 * SR)) * 0.8
    wh = np.zeros(n)
    for c0 in (4.4, 8.5, 12.4):
        st = int((c0 - 0.6) * SR); L = int(1.2 * SR); e = min(n, st + L)
        nz = np.convolve(rng.normal(0, 1, L), np.ones(30) / 30, "same")[: e - st]
        wh[st:e] += nz * np.sin(np.linspace(0, np.pi, L))[: e - st] ** 2
    zp = np.zeros(n); st = int(7.85 * SR); L = int(0.55 * SR); q = np.arange(L) / SR
    fr = 900 - 700 * (q / q[-1]); ph_ = 2 * np.pi * np.cumsum(fr) / SR
    zp[st:st + L] += np.sign(np.sin(ph_)) * 0.4 * np.minimum(1, q / 0.03) * np.clip((0.55 - q) / 0.08, 0, 1)
    pp = np.zeros(n)
    for c0 in (1.4, 4.7, 8.6, 12.7):
        st = int(c0 * SR); L = int(0.09 * SR); q = np.arange(L) / SR
        pp[st:st + L] += np.sin(2 * np.pi * (900 - 4000 * q) * q) * np.exp(-q * 40)
    nm = lambda x: x / (np.abs(x).max() + 1e-9)
    intro = np.clip(tt / 0.3, 0, 1); outro = np.clip((DUR - tt) / 1.2, 0, 1)
    mix = (0.20 * nm(pad) + 0.36 * nm(bass) + 0.42 * nm(dr) + 0.20 * nm(arp)) * np.clip(tt / 1.8, 0.35, 1)
    mix += 0.14 * nm(ck) + 0.16 * nm(bz) + 0.22 * nm(sn) + 0.30 * nm(wh) + 0.18 * nm(zp) + 0.22 * nm(pp)
    mix *= intro * outro
    mix = mix / np.abs(mix).max() * 0.9
    sf.write(f"{OUT}/music.wav", np.stack([mix, mix], 1), SR)

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    N = int(round(DUR * FPS))
    if sys.argv[1] == "test":
        for s in sys.argv[2:]:
            Image.fromarray(frame(int(round(float(s) * FPS)))).save(f"{OUT}/t_{float(s):05.2f}.png")
    elif sys.argv[1] == "sheet":
        ts = np.arange(0, DUR, 0.5); th = []
        for s in ts: th.append(Image.fromarray(frame(int(s * FPS))).resize((216, 384)))
        cols = 8; rows = (len(th) + cols - 1) // cols
        sh = Image.new("RGB", (216 * cols, 384 * rows))
        for i, im in enumerate(th): sh.paste(im, ((i % cols) * 216, (i // cols) * 384))
        sh.save(f"{OUT}/sheet.png")
    elif sys.argv[1] == "render":
        k, np_ = int(sys.argv[2]), int(sys.argv[3]); q = (N + np_ - 1) // np_; a, b = k * q, min(N, (k + 1) * q)
        p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                              "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "14", "-tune", "animation", "-preset", "medium", f"{OUT}/part{k}.mp4"], stdin=subprocess.PIPE)
        for f in range(a, b): p.stdin.write(frame(f).tobytes())
        p.stdin.close(); p.wait(); print("done", k, flush=True)
    elif sys.argv[1] == "audio":
        audio()

"""FUN / MEME Reel: drone flight over polysomes -- ribosomes reading mRNA three bases (one codon) at a time,
tRNAs delivering amino acids, protein chains growing out of the large subunit.
Pseudo-3D renderer (same approach as meme_drone.py / meme_atp.py): ray-cast ground + depth-sorted sprites.
  python3 meme_ribosome.py test 1 5 9 14     -> PNG test frames
  python3 meme_ribosome.py sheet             -> contact sheet every 0.5 s
  python3 meme_ribosome.py render K N        -> part K of N (mp4, no audio)
  python3 meme_ribosome.py audio             -> music.wav
"""
import sys, os, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import soundfile as sf

W, H, FPS = 1080, 1920, 30
DUR = 16.0
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = "meme_ribosome"
FB = "/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf"
FM = "/usr/share/fonts/opentype/inter/Inter-SemiBold.otf"
MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"
F = 980.0
CX, CY = W / 2, 1040
FOG = np.array([10, 34, 52], float)

def hexc(h): h = h.lstrip("#"); return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], float)
def ease(x): x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)
def seg(x, a, b): return float(np.clip((x - a) / (b - a), 0, 1))

# ---------------- world constants ----------------
B = 12.0              # spacing of mRNA bases (world units)
STEP = 3 * B          # one codon
P = 0.62              # seconds per elongation cycle (stylised; not real-time)
XS, XE = -2600.0, 2600.0   # 5' and 3' ends of every strand
MZ = 10.0             # height of the mRNA strand

# ---------------- camera ----------------
KEYS = [(0.0, (-300, -2500, 1650), (0, -250, 0)),
        (4.5, (-420, -1350, 640), (0, -300, 40)),
        (8.5, (-90, -760, 300), (260, -230, 60)),
        (12.5, (230, -520, 190), (470, -170, 70)),
        (16.0, (470, -410, 170), (700, -90, 70))]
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
    roll = 0.08 * np.sin(2 * np.pi * t / DUR * 1.2)
    cu = np.cross(rt, fw)
    rt, cu = rt * np.cos(roll) + cu * np.sin(roll), cu * np.cos(roll) - rt * np.sin(roll)
    return pos, fw, rt, cu

def proj(Pt, C):
    pos, fw, rt, cu = C
    d = np.asarray(Pt, float) - pos
    z = d @ fw; x = d @ rt; y = d @ cu
    return CX + F * x / np.maximum(z, 1e-3), CY - F * y / np.maximum(z, 1e-3), z

def fogk(z): return float(np.clip((z - 350) / 3000, 0, 0.88))

# ---------------- cytosol floor (ray cast) ----------------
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
    n = (np.sin(X / 61) * np.sin(Y / 53) + 0.6 * np.sin((X - Y) / 37) + 0.4 * np.sin(X / 17 + np.sin(Y / 23))) / 2.0
    blobs = np.clip(np.sin(X / 140 + 1.3) * np.sin(Y / 120) * 1.6 - 0.6, 0, 1)
    col = hexc("#0F4C5C") + n[..., None] * 22 + blobs[..., None] * hexc("#1B6F7A") * 0.35
    dist = tz * np.linalg.norm(ray, axis=-1)
    col = np.where((dist > 2400)[..., None], hexc("#0F4C5C") + 6, col)
    fk = np.clip((dist - 350) / 3000, 0, 0.88)[..., None]
    col = col * (1 - fk) + FOG * fk
    sky = hexc("#06121C") + (hexc("#0E2F42") - hexc("#06121C")) * np.clip(1 - gy / GH * 2, 0, 1)[..., None]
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
BASECOL = {"A": "#F87171", "U": "#FBBF24", "G": "#34D399", "C": "#60A5FA"}
AACOL = ["#F472B6", "#FB923C", "#A78BFA", "#F9A8D4", "#FDBA74", "#C4B5FD", "#FCA5A5"]
BASE = {"big": sphere(64, hexc("#F5E6C8"), 0.5), "small": sphere(64, hexc("#7DD3FC"), 0.6),
        "trna": sphere(40, hexc("#A3E635"), 0.8), "aa": sphere(40, hexc("#E879F9"), 0.9)}
for k, v in BASECOL.items(): BASE["b" + k] = sphere(24, hexc(v), 0.7)
for i, v in enumerate(AACOL): BASE["a%d" % i] = sphere(28, hexc(v), 0.8)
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
        _GC[k] = Image.fromarray(np.dstack([np.full((s, s), c[0]), np.full((s, s), c[1]), np.full((s, s), c[2]), a * 160]).astype(np.uint8), "RGBA")
    return _GC[k]

# ---------------- world: mRNA strands + polysomes ----------------
rng = np.random.default_rng(11)
STRANDS = []          # (ry, phase, sequence)
for ry in np.arange(-1700, 1500, 250):
    seq = "".join(rng.choice(list("AUGC"), int((XE - XS) / B) + 1))
    STRANDS.append((ry + rng.uniform(-30, 30), rng.uniform(0, 6.28), seq))
def strand_y(si, x):
    ry, ph, _ = STRANDS[si]
    return ry + 26 * np.sin(x / 190 + ph)

RIBO = []             # (strand, x at t=0, cycle phase, chain-shape phase)
for si in range(len(STRANDS)):
    x = XS - 900 + rng.uniform(0, 200)
    while x < XE:
        RIBO.append((si, x, rng.uniform(0, 1), rng.uniform(0, 6.28)))
        x += rng.uniform(150, 360)
RIBO = np.array(RIBO)
MAXCHAIN = 30

def ribo_state(rb, t):
    """returns x position, completed steps n, fraction of current cycle"""
    si, x0, ph, cph = rb
    u = t / P + ph
    n = np.floor(u); fr = u - n
    mv = ease(seg(fr, 0.72, 1.0))
    x = x0 + STEP * (n + mv)
    return x, int(n), fr, mv

def chain_point(cph, s):
    """position (relative to the exit tunnel) of the bead s positions away from the tunnel"""
    return np.array([-7.0 * s - 10 * np.sin(0.31 * s + cph),
                     16 * np.sin(0.23 * s + cph * 1.7) + 0.25 * s * np.sin(cph),
                     4.2 * s ** 0.85 + 6 * np.sin(0.4 * s + cph)])

def ribo_items(i, rb, t, C, items):
    si, x0, ph, cph = rb
    x, n, fr, mv = ribo_state(rb, t)
    if x < XS + 4 or x > XE - 4: return
    y = strand_y(int(si), x)
    cx, cy, cz = proj([x, y, 60], C)
    if cz < 170 or cz > 3800: return
    if not (-500 < cx < W + 500 and -500 < cy < H + 500): return
    items.append((cz + 3, "spr", "small", *proj([x, y, 26], C)[:2], F * 62 / max(cz, 1)))
    lz = proj([x - 4, y, 66], C)
    items.append((lz[2], "spr", "big", lz[0], lz[1], F * 82 / max(lz[2], 1)))
    if cz > 2300: return
    # protein chain: the newest residue sits at the exit tunnel; older ones are pushed outward
    nb = int(min(MAXCHAIN, max(0, (x - XS) / STEP)))
    ex = np.array([x - 30, y, 98])
    grow = ease(seg(fr, 0.45, 0.72))      # peptide bond made -> chain shifts out by one residue
    for k in range(nb):
        s = k + grow
        Pt = ex + chain_point(cph, s)
        sx, sy, sz = proj(Pt, C)
        if sz > 150:
            idx = int((n - k + 1000) % len(AACOL))
            items.append((sz, "spr", "a%d" % idx, sx, sy, F * 11 / sz))
    if cz > 1700: return
    # charged tRNA (green body + magenta amino acid) flies in, docks at the front of the ribosome,
    # hands over its amino acid, and leaves empty
    D = np.array([x + 30, y, 96])
    ang = cph + n * 1.3
    if fr < 0.45:
        a = ease(seg(fr, 0.0, 0.45))
        st = np.array([x + 40 + 230 * np.cos(ang), y + 230 * np.sin(ang), 280])
        Pt = st + (D - st) * a + np.array([0, 0, 40 * np.sin(np.pi * a)]); aa = 1.0
    elif fr < 0.62:
        Pt = D; aa = 1 - ease(seg(fr, 0.45, 0.6))
    else:
        b = ease(seg(fr, 0.62, 1.0)); ang2 = cph - n * 1.1 + 2.4
        en = np.array([x - 30 + 260 * np.cos(ang2), y + 260 * np.sin(ang2), 320])
        Pt = D + (en - D) * b; aa = 0.0
    sx, sy, sz = proj(Pt, C)
    if sz > 150:
        items.append((sz, "glowspr" if fr < 0.62 else "spr", "trna", sx, sy, F * 32 / sz, "#BEF264"))
        if aa > 0.05:
            sx2, sy2, sz2 = proj(Pt + np.array([0, 0, 24]), C)
            items.append((sz2 - 1, "spr", "aa", sx2, sy2, F * 16 * aa / sz2))

def strand_items(si, C, items, t):
    ry, ph, seq = STRANDS[si]
    xs = np.arange(XS, XE, B)
    ys = ry + 26 * np.sin(xs / 190 + ph)
    pos, fw, rt, cu = C
    D = np.stack([xs, ys, np.full_like(xs, MZ)], 1) - pos
    z = D @ fw; px = CX + F * (D @ rt) / np.maximum(z, 1e-3); py = CY - F * (D @ cu) / np.maximum(z, 1e-3)
    vis = (z > 40) & (z < 3800) & (px > -300) & (px < W + 300) & (py > -300) & (py < H + 300)
    for j in np.nonzero(vis)[0]:
        if z[j] < 110: continue
        if z[j] < 1500:
            items.append((z[j], "spr", "b" + seq[j], px[j], py[j], F * 11 / z[j]))
        elif j + 1 < len(xs) and vis[j + 1] and j % 2 == 0:
            items.append((z[j], "line", (px[j], py[j], px[min(j + 2, len(xs) - 1)], py[min(j + 2, len(xs) - 1)]),
                          max(1, F * 8 / z[j]), (230, 200, 120), 220))

LABELS = [(1.2, 4.4, "mrna", "mRNA · the instructions", "#FBBF24"),
          (4.6, 8.2, "ribo", "Ribosome · the factory", "#7DD3FC"),
          (8.6, 12.0, "trna", "tRNA · delivery rider", "#A3E635"),
          (12.2, 15.5, "chain", "Protein · the product", "#F472B6")]

FT = ImageFont.truetype(FB, 58); FS = ImageFont.truetype(FM, 29); FL = ImageFont.truetype(FB, 30); FH = ImageFont.truetype(MONO, 26)
WM = Image.open(os.path.join(HERE, "watermark.png")).convert("RGBA"); WM = WM.resize((int(WM.width * 80 / WM.height), 80))

def anchor(i, what, t):
    rb = RIBO[i]; x, n, fr, mv = ribo_state(rb, t); y = strand_y(int(rb[0]), x)
    if what == "ribo": return [x, y, 110]
    if what == "mrna": xx = x + 110; return [xx, strand_y(int(rb[0]), xx), MZ + 4]
    if what == "trna": return [x + 30, y, 100]
    s = 18; return list(np.array([x - 30, y, 98]) + chain_point(rb[3], s))

_PIN = {}
def nearest(t, C, what, tm):
    """pick the ribosome nearest the screen centre at the label's mid time (deterministic across parts)"""
    if what not in _PIN:
        C0 = cam(tm); best = None
        for i, rb in enumerate(RIBO):
            x = ribo_state(rb, tm)[0]
            if x < XS + 200 or x > XE - 200: continue
            sx, sy, sz = proj(anchor(i, what, tm), C0)
            if not (220 < sz < 1300) or not (260 < sx < 820 and 820 < sy < 1340): continue
            sc = abs(sx - CX) + abs(sy - 1120) * 0.7
            if what == "trna": sc += 0.6 * sz
            if best is None or sc < best[0]: best = (sc, i)
        _PIN[what] = None if best is None else best[1]
    i = _PIN[what]
    if i is None: return None
    return proj(anchor(i, what, t), C)

def frame(f):
    t = f / FPS
    C = cam(t)
    im = ground(C)
    items = []
    for si in range(len(STRANDS)): strand_items(si, C, items, t)
    for i, rb in enumerate(RIBO): ribo_items(i, rb, t, C, items)
    items.sort(key=lambda it: -it[0])
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for it in items:
        z = it[0]; fk = fogk(z)
        if it[1] == "line":
            (x0, y0, x1, y1), w, col, al = it[2], it[3], it[4], it[5]
            c = tuple(int(v) for v in (np.array(col) * (1 - fk) + FOG * fk)) + (al,)
            d.line([x0, y0, x1, y1], fill=c, width=int(min(w, 60)))
        else:
            key, x, y, dd = it[2], it[3], it[4], it[5]
            if dd < 2 or x + dd < 0 or x - dd > W or y + dd < 0 or y - dd > H: continue
            if it[1] == "glowspr":
                g = glow(dd * 2.6, it[6]); lay.alpha_composite(g, (int(x - g.width / 2), int(y - g.height / 2)))
            s = spr(key, dd, fk); lay.alpha_composite(s, (int(x - s.width / 2), int(y - s.height / 2)))
    im.alpha_composite(lay)
    im = Image.alpha_composite(im, VIG)
    for (t0, t1, what, txt, col) in LABELS:
        a = ease(seg(t, t0, t0 + 0.35)) * (1 - ease(seg(t, t1 - 0.35, t1)))
        if a <= 0.01: continue
        nc = nearest(t, C, what, (t0 + t1) / 2)
        if nc is None: continue
        x, y, z = nc
        a *= seg(y, 640, 760) * (1 - seg(y, 1380, 1480)) * seg(x, 60, 140) * (1 - seg(x, 940, 1020))
        if a <= 0.01: continue
        pin(im, x, y, txt, col, a)
    hud(im, t)
    meme(im, t)
    return np.asarray(im.convert("RGB"))

def pin(im, x, y, txt, col, a):
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    c = tuple(int(v) for v in hexc(col))
    tw = d.textlength(txt, font=FL); bw, bh = tw + 56, 64
    bx = np.clip(x - bw / 2, 30, W - 30 - bw); by = y - 170
    d.line([x, y - 10, x, by + bh], fill=c + (230,), width=4)
    d.ellipse([x - 11, y - 11, x + 11, y + 11], fill=c + (255,), outline=(255, 255, 255, 255), width=3)
    d.rounded_rectangle([bx, by, bx + bw, by + bh], radius=32, fill=(6, 22, 32, 225), outline=c + (255,), width=3)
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
    d.text((W - m - 250, y0 + 18), "CYTO-CAM 4K", font=FH, fill=c)
    ss = int(t); ff = int((t - ss) * FPS)
    d.text((m + 6, y1 - 50), f"00:00:{ss:02d}:{ff:02d}", font=FH, fill=c)
    # codon counter: one tick per elongation cycle
    cod = int(t / P)
    s = f"CODONS READ {cod:03d}"
    d.text((W - m - d.textlength(s, font=FH), y1 - 50), s, font=FH, fill=(190, 242, 100, 235))

def meme(im, t):
    d = ImageDraw.Draw(im)
    if t < 8.4:
        a = ease(seg(t, 0.2, 0.6)) * (1 - ease(seg(t, 8.0, 8.4)))
        L = [[("Drone footage of the busiest", 0)], [("factory", 1), (" in your cells", 0)]]
    else:
        a = ease(seg(t, 8.4, 8.8))
        L = [[("Reads ", 0), ("3 letters", 1), (" at a time.", 0)], [("Still faster than ", 0), ("my thesis", 1), (".", 0)]]
    if a > 0.01:
        y = 250
        for ln in L:
            tw = sum(d.textlength(s, font=FT) for s, _ in ln); x = (W - tw) / 2
            for s, hl in ln:
                col = (255, 212, 0) if hl else (255, 255, 255)
                d.text((x + 3, y + 4), s, font=FT, fill=(0, 0, 0, int(160 * a)))
                d.text((x, y), s, font=FT, fill=col + (int(255 * a),))
                x += d.textlength(s, font=FT)
            y += 78
    ss = ["real science: ribosomes read mRNA 3 bases (1 codon) at a time,",
          "tRNAs bring the matching amino acids, and many ribosomes",
          "can read one mRNA at once (a polysome)"]
    for k, s in enumerate(ss):
        d.text(((W - d.textlength(s, font=FS)) / 2, 1612 + k * 38), s, font=FS, fill=(215, 235, 240, 235))
    im.alpha_composite(WM, ((W - WM.width) // 2, 1748))

def audio():
    SR = 24000; n = int(DUR * SR); tt = np.arange(n) / SR; rng = np.random.default_rng(9)
    note = lambda m: 440 * 2 ** ((m - 69) / 12)
    bpm = 96.77; beat = 60 / bpm; bar = 4 * beat     # 8th note = 0.31 s -> one elongation cycle (0.62 s) = 1 beat
    prog = [[50, 57, 62, 65], [46, 53, 58, 62], [48, 55, 60, 64], [45, 52, 57, 60]]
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
    # 'clack' each time the ribosomes step forward one codon (the step ends at fr = 1 -> t = k*P)
    ck = np.zeros(n)
    for k in range(1, int(DUR / P) + 1):
        st = int(k * P * SR) - int(0.02 * SR); L = int(0.05 * SR)
        if st + L >= n: break
        q = np.arange(L) / SR
        ck[st:st + L] += np.sin(2 * np.pi * 1850 * q) * np.exp(-q * 120) + 0.5 * np.sin(2 * np.pi * 2700 * q) * np.exp(-q * 160)
    hum = np.sin(2 * np.pi * 88 * tt) + 0.4 * np.sin(2 * np.pi * 176 * tt + np.sin(2 * np.pi * 6 * tt))
    wh = np.zeros(n)
    for c0 in (4.4, 8.5, 12.4):
        st = int((c0 - 0.6) * SR); L = int(1.2 * SR); e = min(n, st + L)
        nz = np.convolve(rng.normal(0, 1, L), np.ones(30) / 30, "same")[: e - st]
        wh[st:e] += nz * np.sin(np.linspace(0, np.pi, L))[: e - st] ** 2
    # record-scratch style riser into the punchline
    zp = np.zeros(n); st = int(7.85 * SR); L = int(0.55 * SR); q = np.arange(L) / SR
    fr = 900 - 700 * (q / q[-1]); ph_ = 2 * np.pi * np.cumsum(fr) / SR
    zp[st:st + L] += np.sign(np.sin(ph_)) * 0.4 * np.minimum(1, q / 0.03) * np.clip((0.55 - q) / 0.08, 0, 1)
    pp = np.zeros(n)
    for c0 in (1.2, 4.6, 8.6, 12.2):
        st = int(c0 * SR); L = int(0.09 * SR); q = np.arange(L) / SR
        pp[st:st + L] += np.sin(2 * np.pi * (900 - 4000 * q) * q) * np.exp(-q * 40)
    nm = lambda x: x / (np.abs(x).max() + 1e-9)
    intro = np.clip(tt / 0.8, 0, 1); outro = np.clip((DUR - tt) / 1.2, 0, 1)
    mix = (0.20 * nm(pad) + 0.36 * nm(bass) + 0.42 * nm(dr) + 0.20 * nm(arp)) * np.clip(tt / 1.8, 0.35, 1)
    mix += 0.06 * nm(hum) + 0.16 * nm(ck) + 0.30 * nm(wh) + 0.18 * nm(zp) + 0.22 * nm(pp)
    mix *= intro * outro
    mix = mix / np.abs(mix).max() * 0.9
    sf.write(f"{OUT}/music.wav", np.stack([mix, mix], 1), SR)

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    N = int(round(DUR * FPS))
    if sys.argv[1] == "test":
        for s in sys.argv[2:]:
            Image.fromarray(frame(int(float(s) * FPS))).save(f"{OUT}/t_{float(s):05.2f}.png")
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
                              "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", "-preset", "veryfast", f"{OUT}/part{k}.mp4"], stdin=subprocess.PIPE)
        for f in range(a, b): p.stdin.write(frame(f).tobytes())
        p.stdin.close(); p.wait(); print("done", k, flush=True)
    elif sys.argv[1] == "audio":
        audio()

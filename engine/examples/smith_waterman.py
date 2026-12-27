# Smith–Waterman local alignment (ALGORITHM Reel, 28 Dec 2026). Narration: tts_sw.py
import sys as _s, os as _o; _s.path.insert(0, _o.path.join(_o.path.dirname(_o.path.abspath(__file__)), ".."))
from eng import *
import eng

# ---------- own theme: ember (warm charcoal, tangerine / lime / ice) ----------
eng.BG = "#140C0A"; eng.BGCMAP = LSC.from_list("g", [eng.BG, "#4A2210"]); eng.TEAL = "#FDBA74"; eng.MUTED = "#C9B6AA"; eng.GOLD = "#FDBA74"
BG = eng.BG; MUTED = eng.MUTED
TG = "#FB923C"; TGL = "#FFEDD5"; LI = "#A3E635"; LIL = "#ECFCCB"; IC = "#67E8F9"; RO = "#F472B6"
CARDC = "#24150F"; LN = "#5A3524"; TERM = "#1C110C"
eng.CARD = CARDC
NB = {"A": LI, "C": IC, "G": TG, "T": RO}

# ---------------- toy example, computed and checked in code (match +1, mismatch -1, gap -1) ----------------
TOP = "GATCTT"; SIDE = "CAGATC"
def sw(a, b, m=1, s=-1, d=-1):
    H = [[0] * (len(b) + 1) for _ in range(len(a) + 1)]
    for i in range(1, len(a) + 1):
        for j in range(1, len(b) + 1):
            H[i][j] = max(0, H[i-1][j-1] + (m if a[i-1] == b[j-1] else s), H[i-1][j] + d, H[i][j-1] + d)
    return H
def nw(a, b, m=1, s=-1, d=-1):
    F = [[0] * (len(b) + 1) for _ in range(len(a) + 1)]
    for i in range(len(a) + 1): F[i][0] = i * d
    for j in range(len(b) + 1): F[0][j] = j * d
    for i in range(1, len(a) + 1):
        for j in range(1, len(b) + 1):
            F[i][j] = max(F[i-1][j-1] + (m if a[i-1] == b[j-1] else s), F[i-1][j] + d, F[i][j-1] + d)
    return F
H = sw(SIDE, TOP)
assert H == [[0, 0, 0, 0, 0, 0, 0], [0, 0, 0, 0, 1, 0, 0], [0, 0, 1, 0, 0, 0, 0], [0, 1, 0, 0, 0, 0, 0],
             [0, 0, 2, 1, 0, 0, 0], [0, 0, 1, 3, 2, 1, 1], [0, 0, 0, 2, 4, 3, 2]]
MX = max(max(r) for r in H); assert MX == 4
assert [(i, j) for i in range(7) for j in range(7) if H[i][j] == MX] == [(6, 4)]   # unique best cell
# cell (1,1): C vs G mismatch, all three moves = -1 -> floored to 0
assert SIDE[0] == "C" and TOP[0] == "G" and (H[0][0] - 1, H[0][1] - 1, H[1][0] - 1) == (-1, -1, -1) and H[1][1] == 0
# traceback from the best cell along diagonal matches until a zero
PATH = [(6, 4), (5, 3), (4, 2), (3, 1), (2, 0)]
for (i, j), (i2, j2) in zip(PATH, PATH[1:]):
    assert SIDE[i-1] == TOP[j-1] and H[i][j] == H[i2][j2] + 1
assert H[2][0] == 0
ALN = (TOP[0:4], SIDE[2:6]); assert ALN == ("GATC", "GATC")
assert nw(SIDE, TOP)[6][6] == 0       # global (end-to-end) score of the same pair

CS = 96; GX = 252; GY = 1440      # grid left x, top y; rows i=0..6, cols j=0..6
def cxy(i, j): return GX + j * CS + CS / 2, GY - i * CS - CS / 2
def fmt(v): return str(v).replace("-", "−")

def tile(ax, x, y, b, al, s=70, z=10):
    if al <= 0.01: return
    c = MUTED if b == "-" else NB[b]
    ax.add_patch(FancyBboxPatch((x - s / 2 + 3, y - s / 2 + 3), s - 6, s - 6, boxstyle="round,pad=0,rounding_size=12",
                                fc=to_rgba(c, 0.18 * al), ec=to_rgba(c, al), lw=2.5, zorder=z))
    tx(ax, x, y, "–" if b == "-" else b, s * 0.42, c, al, z=z + 1, fam=MONO)

def lbl(ax, x, y, s, al, col=WHITE, size=24, z=14, ec=TG, fam=None):
    if al <= 0.01: return
    w = wpx(s, size) * (1.22 if fam else 1.08) + 56
    pill(ax, x, y, w, size * 2.3, CARDC, al, ec=ec, lw=2, z=z); tx(ax, x, y, s, size, col, al, z=z + 1, fam=fam)

# ---------------- scenes ----------------
def s2(ax, t, lt, a, v):   # two sequences, one similar region
    q = ease(seg(lt, 0.0, 0.5)); x0, x1 = 120, 960
    rng = np.random.default_rng(4)
    for k, (y, off) in enumerate([(1290, 0), (1110, 200)]):
        # bar
        ax.add_patch(FancyBboxPatch((x0, y - 26), x1 - x0, 52, boxstyle="round,pad=0,rounding_size=26", fc=to_rgba(MUTED, 0.16 * a * q), ec=to_rgba(MUTED, 0.6 * a * q), lw=2, zorder=9))
        for n in range(26):
            c = list(NB.values())[rng.integers(4)]
            ax.add_patch(Rectangle((x0 + 20 + n * 31.5, y - 14), 22, 28, fc=to_rgba(c, 0.35 * a * q), ec="none", zorder=9.5))
    e = ease(seg(lt, 1.0, 1.6))
    ra, rb = (330, 560), (530, 760)
    for (xa, xb), y in ((ra, 1290), (rb, 1110)):
        ax.add_patch(FancyBboxPatch((xa, y - 34), xb - xa, 68, boxstyle="round,pad=0,rounding_size=16", fc=to_rgba(TG, 0.25 * a * e), ec=to_rgba(TG, a * e), lw=3.5, zorder=11))
    for k in range(6):
        u = k / 5
        ax.plot([ra[0] + 15 + u * (ra[1] - ra[0] - 30), rb[0] + 15 + u * (rb[1] - rb[0] - 30)], [1254, 1146], color=to_rgba(TGL, 0.7 * a * e), lw=2.5, zorder=10)
    lbl(ax, 540, 930, "similar in one region only", a * ease(seg(lt, 1.6, 2.1)), TGL, 26)

def s3(ax, t, lt, a, v):
    q = ease(seg(lt, 0.1, 0.6))
    lbl(ax, 540, 1290, "Smith & Waterman · J. Mol. Biol. · 1981", a * q, TGL, 23)
    e = ease(seg(lt, 2.0, 2.5)); dx = 72; x0 = 540 - 3.5 * dx
    for r, (sq, sh, y) in enumerate(((TOP, 2, 1120), (SIDE, 0, 1000))):
        for n, ch in enumerate(sq):
            hit = (r == 0 and n < 4) or (r == 1 and n >= 2)
            tx(ax, x0 + (n + sh) * dx, y, ch, 44, NB[ch], a * e * (1 if hit else 0.3), fam=MONO)
    if e > 0:
        cx = x0 + 3.5 * dx; ring(ax, cx, 1060, 175, LI, a * e, lw=6, z=12)
        ax.plot([cx + 124, cx + 205], [1060 - 124, 1060 - 205], color=LI, lw=14, alpha=a * e, solid_capstyle="round", zorder=12)
    lbl(ax, 540, 760, "best LOCAL alignment", a * ease(seg(lt, 2.6, 3.1)), LIL, 28, ec=LI)

def s4(ax, t, lt, a, v):
    rows = [("match", "+1", LI, "G", "G", 0.2), ("mismatch", "−1", RO, "G", "C", 1.0), ("gap", "−1", TG, "A", "-", 2.0)]
    for k, (name, sc, c, b1, b2, t0) in enumerate(rows):
        q = ease(seg(lt, t0, t0 + 0.4)); y = 1330 - k * 200
        if q <= 0.01: continue
        card(ax, 110, y - 80, 860, 160, a * q, ec=c, fc=CARDC, z=8, lw=2.5)
        tile(ax, 200, y + 32, b1, a * q, s=62); tile(ax, 200, y - 34, b2, a * q, s=62)
        tx(ax, 290, y, name, 38, WHITE, a * q, ha="left", z=11)
        tx(ax, 900, y, sc, 64, c, a * q, ha="right", z=11, fam=MONO)

def grid(ax, t, lt, a, v):
    T = v.T
    def at(i): return t - T[i]
    q = ease(seg(at(5), 0.0, 0.6))
    for j, b in enumerate(TOP): tile(ax, cxy(0, j + 1)[0], GY + 50, b, a * ease(seg(at(5), 0.2 + 0.1 * j, 0.6 + 0.1 * j)), s=66)
    for i, b in enumerate(SIDE): tile(ax, GX - 50, cxy(i + 1, 0)[1], b, a * ease(seg(at(5), 1.2 + 0.1 * i, 1.6 + 0.1 * i)), s=66)
    tx(ax, cxy(0, 0)[0], GY + 50, "–", 26, MUTED, a * q, fam=MONO); tx(ax, GX - 50, cxy(0, 0)[1], "–", 26, MUTED, a * q, fam=MONO)
    onpath = set(PATH[:max(0, int(np.ceil(len(PATH) * seg(at(10), 0.2, 2.4))))]) if t >= T[10] else set()
    fill_order = [(i, j) for i in range(1, 7) for j in range(1, 7) if (i, j) != (1, 1)]
    fp = seg(t, T[8] + 0.05, T[8] + 2.0) * len(fill_order)
    for i in range(7):
        for j in range(7):
            x, y = GX + j * CS, GY - (i + 1) * CS
            hl = (i, j) in onpath
            fc = to_rgba(LI, 0.26 * a) if hl else to_rgba(CARDC, 0.92 * a * q)
            ax.add_patch(Rectangle((x + 3, y + 3), CS - 6, CS - 6, fc=fc, ec=to_rgba(LI if hl else LN, a * q), lw=2, zorder=8))
            if i == 0 or j == 0:
                k = i + j; al = ease(seg(at(5), 2.6 + 0.12 * k, 2.9 + 0.12 * k))
            elif (i, j) == (1, 1):
                al = ease(seg(at(7), 3.0, 3.4))
            else:
                al = ease(np.clip(fp - fill_order.index((i, j)), 0, 1))
            if al > 0.01:
                col = WHITE if H[i][j] > 0 else to_rgba(MUTED, 0.75)
                if (i, j) == (6, 4) and t >= T[9]: col = TG
                if (i, j) == (1, 1) and t < T[8]: col = TG
                tx(ax, x + CS / 2, y + CS / 2, fmt(H[i][j]), 34, col, a * al, z=10, fam=MONO)
    # lines 6-7: focus on cell (1,1)
    foc = win(t, T[6] - 0.1, T[8] + 0.1, 0.3)
    if foc > 0:
        x, y = cxy(1, 1)
        ax.add_patch(Rectangle((x - CS / 2 + 2, y - CS / 2 + 2), CS - 4, CS - 4, fc="none", ec=to_rgba(TG, a * foc), lw=4, zorder=11))
        sh = ease(seg(at(6), 0.2, 0.8))
        for (x0, y0) in (cxy(0, 0), cxy(0, 1), cxy(1, 0)):
            arrow(ax, x0 + (x - x0) * 0.36, y0 + (y - y0) * 0.36, x0 + (x - x0) * 0.86, y0 + (y - y0) * 0.86, WHITE, a * foc * sh, lw=4, z=12)
        e7 = win(t, T[7] - 0.05, T[8] + 0.1, 0.3)
        if e7 > 0:
            lbl(ax, 540, 690, "diag −1 · up −1 · left −1", a * e7 * ease(seg(at(7), 0.4, 0.8)), TGL, 24, fam=MONO)
            qq = pop(at(7), 3.4)
            if qq > 0: tx(ax, x + 62, y + 40, "?", 44 * qq, TG, a * e7, z=13)
    # line 9: best cell
    e9 = ease(seg(at(9), 0.6, 1.0)) if t >= T[9] else 0
    if e9 > 0:
        x, y = cxy(6, 4); pr = 1 + 0.05 * np.sin(t * 6)
        ring(ax, x, y, 44 * pr, TG, a * e9, lw=5, z=12)
        if t < T[10]: lbl(ax, 540, 690, "highest cell = 4", a * e9, TGL, 26)
    # line 10: traceback arrows
    if t >= T[10]:
        pr = seg(at(10), 0.2, 2.4) * (len(PATH) - 1)
        for k in range(len(PATH) - 1):
            u = np.clip(pr - k, 0, 1)
            if u <= 0: break
            (i0, j0), (i1, j1) = PATH[k], PATH[k + 1]
            xa, ya = cxy(i0, j0); xb, yb = cxy(i1, j1)
            ax.plot([xa, xa + (xb - xa) * u], [ya, ya + (yb - ya) * u], color=to_rgba(LI, 0.6 * a), lw=7, solid_capstyle="round", zorder=9)
            ring(ax, xa, ya, 34, LI, a, lw=3, z=9.5)
        if pr >= len(PATH) - 1:
            ring(ax, *cxy(*PATH[-1]), 34, RO, a, lw=4, z=9.5)
            lbl(ax, 540, 690, "reached 0 → stop", a * ease(seg(at(10), 2.4, 2.8)), LIL, 26, ec=LI)

def s11(ax, t, lt, a, v):
    q = ease(seg(lt, 0.0, 0.5)); S = 120; x0 = 540 - 1.5 * S
    tx(ax, 150, 1340, "top", 22, MUTED, a * q, w="semibold", ha="left"); tx(ax, 150, 1200, "side", 22, MUTED, a * q, w="semibold", ha="left")
    for k, (b1, b2) in enumerate(zip(*ALN)):
        e = ease(seg(lt, 0.2 + 0.15 * k, 0.6 + 0.15 * k)); x = x0 + k * S
        tile(ax, x, 1340, b1, a * e, s=104); tile(ax, x, 1200, b2, a * e, s=104)
        e2 = ease(seg(lt, 1.0 + 0.25 * k, 1.4 + 0.25 * k))
        pill(ax, x, 1065, 92, 58, LI, a * e2 * 0.95, z=11); tx(ax, x, 1065, "+1", 26, BG, a * e2, z=12, fam=MONO)
    tx(ax, 540, 940, "local score = 4", 44, LI, a * ease(seg(lt, 2.3, 2.7)), fam=MONO)
    lbl(ax, 540, 800, "end to end (global): 0", a * ease(seg(lt, 4.0, 4.5)), TGL, 26, fam=MONO)

def s12(ax, t, lt, a, v):
    q = ease(seg(lt, 0.0, 0.5))
    u = ease(seg(lt, 0.2, 2.2)); m = int(5 + 9 * u); n = int(4 + 7 * u)
    s = 520 / max(m, n + 3)
    xa = 540 - n * s / 2; ya = 1440
    for i in range(m):
        for j in range(n):
            ax.add_patch(Rectangle((xa + j * s + 2, ya - (i + 1) * s + 2), s - 4, s - 4, fc=to_rgba(TG, 0.3 * a * q), ec=to_rgba(TG, 0.8 * a * q), lw=1.5, zorder=9))
    tx(ax, 540, ya + 40, f"n = {n}", 26, IC, a * q, fam=MONO)
    tx(ax, xa - 30, ya - m * s / 2, f"m = {m}", 26, RO, a * q, fam=MONO, ha="right")
    lbl(ax, 540, 790, "work grows with m × n", a * ease(seg(lt, 1.6, 2.0)), TGL, 26)
    lbl(ax, 540, 690, "BLAST: approximates it, much faster", a * ease(seg(lt, 2.6, 3.0)), LIL, 24, ec=LI)

def s13(ax, t, lt, a, v):
    q = ease(seg(lt, 0.0, 0.4))
    tx(ax, 540, 1200, "H = max( diag, up, left,", 40, WHITE, a * q, fam=MONO)
    pr = 1 + 0.08 * np.sin(t * 7)
    ax.add_patch(FancyBboxPatch((540 - 60 * pr, 1060 - 50 * pr), 120 * pr, 100 * pr, boxstyle="round,pad=0,rounding_size=14", fc=to_rgba(TG, 0.25 * a * q), ec=to_rgba(TG, a * q), lw=4, ls="--", zorder=10))
    tx(ax, 540, 1060, "?", 56, TG, a * q, z=11)
    tx(ax, 660, 1060, ")", 44, WHITE, a * q, fam=MONO)

HOOK = dict(kicker="ONE TINY CHANGE", q="Global → local\nwith one tiny\nchange. What is it?",
            cover_q="Global → local:\none tiny change.\nWhat is it?",
            upto=1, reveal=14, pause=0.9, short="One tiny change: what is it?  Answer coming",
            answer="A floor of zero:\nno cell can go\nbelow 0.")

def V():
    sc = [(s2, 2, 2), (s3, 3, 3), (s4, 4, 4), (grid, 5, 10), (s11, 11, 11), (s12, 12, 12), (s13, 13, 13)]
    hd = [(2, 2, "THE PROBLEM", "One matching region"), (3, 3, "ALGORITHM", "Smith–Waterman"), (4, 4, "THE RULES", "Scoring"),
          (5, 6, "STEP 1", "Build the grid"), (7, 7, "STEP 2", "A strange zero"), (8, 9, "STEP 3", "Find the highest cell"),
          (10, 10, "STEP 4", "Trace back to zero"), (11, 11, "RESULT", "The local alignment"), (12, 12, "COST", "Time & speed"),
          (13, 13, "SO...", "Back to the question")]
    return Video("v_sw", "ALGORITHM", TG, sc, hd, gap=0.15, outro=2.0, hook=HOOK)

if __name__ == "__main__":
    V().main(sys.argv, seed=0)

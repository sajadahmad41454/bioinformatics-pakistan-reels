import sys as _s, os as _o; _s.path.insert(0, _o.path.join(_o.path.dirname(_o.path.abspath(__file__)), ".."))
import sys
from eng import *
import eng

# ---------- own theme: petrol ink, sunflower / sky / coral ----------
eng.BG = "#061219"; eng.BGCMAP = LSC.from_list("g", [eng.BG, "#0F3A47"]); eng.TEAL = "#FDE047"; eng.MUTED = "#A6BFC8"; eng.GOLD = "#FDE047"
BG = eng.BG; MUTED = eng.MUTED
SUN = "#FDE047"; SKYC = "#7DD3FC"; COR = "#FB7185"; LEAF = "#86EFAC"; CARDC = "#0C2430"; LN = "#1F4A5A"

# ---------------- toy example, computed and checked in code ----------------
import itertools
from scipy.cluster.hierarchy import linkage
from scipy.spatial.distance import squareform
SEQ = {"A": "ACGTTGCAAGTC", "B": "ACGTTGCTAGTC", "C": "ACCTAGCTAGTA", "D": "TCCTAGGTAGTA", "E": "TACAAGGCAGAA"}
N = list(SEQ)
ham = lambda a, b: sum(x != y for x, y in zip(a, b))
DM = np.array([[ham(SEQ[a], SEQ[b]) for b in N] for a in N])
assert DM.tolist() == [[0, 1, 4, 6, 9], [1, 0, 3, 5, 9], [4, 3, 0, 2, 6], [6, 5, 2, 0, 4], [9, 9, 6, 4, 0]]
Z = linkage(squareform(DM), method="average")
assert np.allclose(Z, [[0, 1, 1, 2], [2, 3, 2, 2], [5, 6, 4.5, 4], [4, 7, 7, 5]])
# hand UPGMA (size-weighted average) to double-check each stage shown on screen
def avg(g1, g2): return np.mean([DM[N.index(a), N.index(b)] for a in g1 for b in g2])
assert avg("AB", "C") == 3.5 and avg("AB", "D") == 5.5 and avg("AB", "E") == 9
assert avg("CD", "E") == 5 and avg("AB", "CD") == 4.5 and avg("ABCD", "E") == 7
# matrices shown per stage (lower triangle)
STAGES = [
    (["A", "B", "C", "D", "E"], ("A", "B")),
    (["AB", "C", "D", "E"], ("C", "D")),
    (["AB", "CD", "E"], ("AB", "CD")),
    (["ABCD", "E"], ("ABCD", "E")),
]
def dval(g1, g2):
    v = avg(g1, g2); return f"{v:g}"
# mismatch positions A vs B
DIFF_AB = [i for i in range(12) if SEQ["A"][i] != SEQ["B"][i]]; assert DIFF_AB == [7]

# tree geometry
LX = {"A": 220, "B": 360, "C": 520, "D": 660, "E": 860}
YL = 735; HS = 80
def hy(h): return YL + h * HS
NODES = {"AB": (290, 0.5), "CD": (590, 1.0), "ABCD": (440, 2.25), "ROOT": (650, 3.5)}
assert abs(NODES["AB"][0] - (LX["A"] + LX["B"]) / 2) < 1 and abs(NODES["CD"][0] - (LX["C"] + LX["D"]) / 2) < 1
assert abs(NODES["ABCD"][0] - (NODES["AB"][0] + NODES["CD"][0]) / 2) < 1 and abs(NODES["ROOT"][0] - (NODES["ABCD"][0] + LX["E"]) / 2) < 1

def lbl(ax, x, y, s, al, col=WHITE, size=22, z=14, ec=SUN, fam=None):
    if al <= 0.01: return
    w = wpx(s, size) * (1.25 if fam else 1.08) + 56
    pill(ax, x, y, w, size * 2.3, CARDC, al, ec=ec, lw=2, z=z); tx(ax, x, y, s, size, col, al, z=z + 1, fam=fam)

def seqrow(ax, x0, y, name, s, al, size=30, hl=(), dx=56, col=None):
    tx(ax, x0 - 50, y, name, size, col or SUN, al)
    for i, ch in enumerate(s):
        x = x0 + i * dx
        if i in hl: ax.add_patch(FancyBboxPatch((x - dx / 2 + 3, y - 26), dx - 6, 52, boxstyle="round,pad=0,rounding_size=10", fc=to_rgba(COR, 0.28 * al), ec=to_rgba(COR, al), lw=2, zorder=12))
        tx(ax, x, y, ch, size, BCOL[ch], al, fam=MONO, z=13)

def branch(ax, x0, y0, x1, y1, al, col, lw=5, prog=1.0):
    """elbow: vertical from child (x0,y0) up to y1, then horizontal to parent x1"""
    if al <= 0.01 or prog <= 0: return
    L1 = y1 - y0; L2 = abs(x1 - x0); tot = L1 + L2; d = prog * tot
    ya = y0 + min(d, L1)
    ax.plot([x0, x0], [y0, ya], color=col, lw=lw, alpha=al, solid_capstyle="round", zorder=11)
    if d > L1:
        xb = x0 + np.sign(x1 - x0) * (d - L1)
        ax.plot([x0, xb], [y1, y1], color=col, lw=lw, alpha=al, solid_capstyle="round", zorder=11)

# ---------------- scenes ----------------
def s0(ax, t, lt, a, v):
    t1 = v.T[1] - v.T[0]
    k = 1 - ease(seg(lt, t1 - 0.2, t1 + 0.4))
    for r, n in enumerate(N):
        e = ease(seg(lt, 0.2 + r * 0.25, 0.7 + r * 0.25)) * k
        seqrow(ax, 260, 1390 - r * 90, n, SEQ[n], a * e)
    # question tree sketch
    e = ease(seg(lt, 3.0, 3.8)) * k
    if e > 0:
        tx(ax, 540, 860, "?", 120, SUN, a * e)
        for x in (300, 420, 660, 780):
            ax.plot([x, x], [720, 790], color=MUTED, lw=4, alpha=a * e * 0.6, zorder=8)
        ax.plot([300, 420], [790, 790], color=MUTED, lw=4, alpha=a * e * 0.6); ax.plot([660, 780], [790, 790], color=MUTED, lw=4, alpha=a * e * 0.6)
    # line 1: name card
    e2 = ease(seg(lt, t1 - 0.1, t1 + 0.5))
    if e2 > 0:
        b = pop(lt, t1 - 0.1, 0.5)
        tx(ax, 540, 1290, "UPGMA", 140 * max(b, 0.01), SUN, a * e2)
        words = [("U", "nweighted"), ("P", "air"), ("G", "roup"), ("M", "ethod with"), ("A", "rithmetic mean")]
        for i, (c, rest) in enumerate(words):
            ee = ease(seg(lt, t1 + 0.4 + i * 0.35, t1 + 0.8 + i * 0.35))
            y = 1120 - i * 58
            tx(ax, 420, y, c, 38, SUN, a * ee, ha="right")
            tx(ax, 424, y, rest, 34, WHITE, a * ee, ha="left", w="semibold")
        ee = ease(seg(lt, t1 + 2.6, t1 + 3.1))
        lbl(ax, 540, 790, "Sokal & Michener, 1958", a * ee, WHITE, 26)

def s2(ax, t, lt, a, v):
    # compare A vs B, then the full distance matrix
    e = ease(seg(lt, 0.1, 0.6))
    seqrow(ax, 330, 1420, "A", SEQ["A"], a * e, size=26, dx=48, hl=DIFF_AB if lt > 0.9 else ())
    seqrow(ax, 330, 1350, "B", SEQ["B"], a * e, size=26, dx=48, hl=DIFF_AB if lt > 0.9 else ())
    tx(ax, 540, 1285, "1 difference", 24, COR, a * ease(seg(lt, 1.0, 1.4)))
    matrix(ax, ["A", "B", "C", "D", "E"], a, lt, reveal=(1.2, 3.6), y_top=1210)

def matrix(ax, labels, a, lt, reveal=None, y_top=1460, hl=None, col_hl=SUN, cell=110, x_c=540, sub=None, newrow=None):
    n = len(labels); w = cell * n
    x0 = x_c - w / 2 + 40; y0 = y_top
    fs = 26 if n >= 4 else 30
    for i, L in enumerate(labels):
        tx(ax, x0 + i * cell + cell / 2, y0 + 30, L, fs - 2, SUN if newrow and L in newrow else MUTED, a)
        tx(ax, x0 - 40, y0 - i * 80 - 40, L, fs - 2, SUN if newrow and L in newrow else MUTED, a, ha="right")
    k = 0; tot = n * (n - 1) / 2 + n
    for i in range(n):
        for j in range(n):
            if j > i: continue
            k += 1
            e = 1.0 if reveal is None else ease(seg(lt, reveal[0] + (reveal[1] - reveal[0]) * k / tot, reveal[0] + (reveal[1] - reveal[0]) * k / tot + 0.25))
            if e <= 0: continue
            cx = x0 + j * cell + cell / 2; cy = y0 - i * 80 - 40
            on = hl is not None and {labels[i], labels[j]} == set(hl)
            fc = to_rgba(col_hl, 0.30 * a * e) if on else to_rgba(CARDC, 0.95 * a * e)
            ax.add_patch(FancyBboxPatch((cx - cell / 2 + 5, cy - 35), cell - 10, 70, boxstyle="round,pad=0,rounding_size=12", fc=fc,
                                        ec=to_rgba(col_hl if on else LN, a * e), lw=3 if on else 1.5, zorder=9))
            val = "–" if i == j else dval(labels[i], labels[j])
            tx(ax, cx, cy, val, fs, WHITE if i != j else LN, a * e, fam=MONO, z=10)

def main(ax, t, lt, a, v):
    T = v.T
    def at(i): return t - T[i]
    def ph(i): return t >= T[i]
    # which stage of matrix
    if not ph(4): st, extra = 0, None
    elif not ph(5): st = 1
    elif not ph(6): st = 1
    elif not ph(7): st = 2
    else: st = 3
    labels, best = STAGES[st]
    hl = best
    newrow = None
    if ph(4) and st == 1: newrow = ["AB"]; hl = ("AB", "C")
    if ph(5) and st == 1: hl = ("C", "D")
    if st == 2: newrow = ["CD"]; hl = ("AB", "CD")
    if st == 3: newrow = ["ABCD"]; hl = ("ABCD", "E")
    # fade between stages
    tr = 1.0
    for i, dt in ((4, 0), (6, 0), (7, 0)):
        if ph(i): tr = min(tr, 0.25 + 0.75 * ease(seg(at(i), dt, dt + 0.5))) if at(i) < dt + 0.5 else tr
    ytop = 1470 if len(labels) == 5 else 1440
    matrix(ax, labels, a * tr, 0, None, y_top=ytop, hl=hl, newrow=newrow, cell=110 if len(labels) >= 4 else 150)
    # formulas
    if ph(4) and not ph(5):
        e = ease(seg(at(4), 3.0, 3.5))
        lbl(ax, 540, 1060 + 0, "AB→C = (A–C + B–C) / 2 = (4 + 3) / 2 = 3.5", a * e, WHITE, 20, ec=SUN, fam=None)
    if ph(6) and not ph(7):
        e = ease(seg(at(6), 0.4, 0.9))
        lbl(ax, 540, 1150, "AB→CD = (4 + 6 + 3 + 5) / 4 = 4.5", a * e, WHITE, 21, ec=SUN)
        e2 = ease(seg(at(6), 3.2, 3.7))
        lbl(ax, 540, 1075, "4.5  <  CD→E = 5   →  merge AB + CD", a * e2, LEAF, 21, ec=LEAF)
    if ph(7):
        e = ease(seg(at(7), 0.3, 0.8))
        lbl(ax, 540, 1215, "ABCD→E = (9 + 9 + 6 + 4) / 4 = 7", a * e, WHITE, 21, ec=SUN)
    # ---- tree ----
    ax.plot([110, 110], [YL, hy(3.7)], color=MUTED, lw=2, alpha=a * 0.8, zorder=6)
    for h in (0, 1, 2, 3):
        tx(ax, 98, hy(h), str(h), 16, MUTED, a * 0.9, ha="right", fam=MONO, w="normal")
        ax.plot([104, 116], [hy(h), hy(h)], color=MUTED, lw=2, alpha=a * 0.8, zorder=6)
    tx(ax, 70, hy(1.9), "height", 16, MUTED, a * 0.9, rot=90, w="semibold")
    for n_, x in LX.items():
        ax.add_patch(Circle((x, YL), 11, fc=SUN, ec=BG, lw=2, alpha=a, zorder=13))
        tx(ax, x, YL - 40, n_, 26, SUN, a)
    def grow(i, t0=0.8, d=1.2): return ease(seg(at(i), t0, t0 + d)) if ph(i) else 0
    gAB = grow(3, 2.6); gCD = grow(5, 0.5); gABCD = grow(6, 5.2); gR = grow(7, 1.8)
    xab, hab = NODES["AB"]; xcd, hcd = NODES["CD"]; xabcd, habcd = NODES["ABCD"]; xr, hr = NODES["ROOT"]
    colA = SKYC
    for (x0, y0, x1, y1, g, c) in [(LX["A"], YL, xab, hy(hab), gAB, colA), (LX["B"], YL, xab, hy(hab), gAB, colA),
                                    (LX["C"], YL, xcd, hy(hcd), gCD, LEAF), (LX["D"], YL, xcd, hy(hcd), gCD, LEAF),
                                    (xab, hy(hab), xabcd, hy(habcd), gABCD, SKYC), (xcd, hy(hcd), xabcd, hy(habcd), gABCD, LEAF),
                                    (xabcd, hy(habcd), xr, hy(hr), gR, SUN), (LX["E"], YL, xr, hy(hr), gR, SUN)]:
        branch(ax, x0, y0, x1, y1, a, c, prog=g)
    for (x, h, g, s) in [(xab, hab, gAB, "0.5"), (xcd, hcd, gCD, "1"), (xabcd, habcd, gABCD, "2.25"), (xr, hr, gR, "3.5")]:
        if g >= 0.99:
            glowdot(ax, x, hy(h), 9, WHITE, a, z=14)
            tx(ax, x + 16, hy(h) + 22, s, 18, WHITE, a, ha="left", fam=MONO)
    # equal root-to-tip
    if ph(7):
        e = ease(seg(at(7), 4.0, 4.5))
        if e > 0:
            ax.plot([150, 960], [hy(hr), hy(hr)], color=SUN, lw=2, ls="--", alpha=a * e * 0.8, zorder=7)
            for x in LX.values():
                ax.annotate("", xy=(x, YL + 14), xytext=(x, hy(hr) - 4), arrowprops=dict(arrowstyle="<->", color=to_rgba(SUN, a * e * 0.55), lw=1.5), zorder=7)
            lbl(ax, 540, 1110, "every tip: 3.5 from the root", a * e, SUN, 22)

def s8(ax, t, lt, a, v):
    # two mini trees: clock-like vs rates differ
    def mini(cx, al, long_=False, ok=True):
        y0 = 1000; s = 1.0
        xs = [cx - 150, cx - 50, cx + 50, cx + 150]
        top = 1330
        ya = 1150; yb = 1180
        tips = [y0, y0, y0, y0]
        if long_: tips = [y0, y0 - 0, y0 + 110, y0]
        # draw as rooted tree growing down from top (tips at bottom)
        c = LEAF if ok else COR
        ax.plot([xs[0], xs[0]], [ya, tips[0]], color=c, lw=5, alpha=al, zorder=11); ax.plot([xs[1], xs[1]], [ya, tips[1]], color=c, lw=5, alpha=al, zorder=11)
        ax.plot([xs[0], xs[1]], [ya, ya], color=c, lw=5, alpha=al, zorder=11)
        ax.plot([xs[2], xs[2]], [yb, tips[2]], color=c, lw=5, alpha=al, zorder=11); ax.plot([xs[3], xs[3]], [yb, tips[3]], color=c, lw=5, alpha=al, zorder=11)
        ax.plot([xs[2], xs[3]], [yb, yb], color=c, lw=5, alpha=al, zorder=11)
        m1 = (xs[0] + xs[1]) / 2; m2 = (xs[2] + xs[3]) / 2
        ax.plot([m1, m1], [ya, top], color=c, lw=5, alpha=al, zorder=11); ax.plot([m2, m2], [yb, top], color=c, lw=5, alpha=al, zorder=11)
        ax.plot([m1, m2], [top, top], color=c, lw=5, alpha=al, zorder=11)
        for x, ty in zip(xs, tips): ax.add_patch(Circle((x, ty), 10, fc=c, alpha=al, zorder=12))
        if not long_: ax.plot([cx - 190, cx + 190], [y0, y0], color=SUN, lw=2, ls="--", alpha=al * 0.8, zorder=11)
    e1 = ease(seg(lt, 0.3, 0.9)); e2 = ease(seg(lt, 4.2, 4.8))
    card(ax, 50, 900, 470, 560, a * e1, ec=LEAF, fc=CARDC, lw=2.5)
    mini(285, a * e1)
    tx(ax, 285, 1410, "molecular clock", 24, LEAF, a * e1)
    tx(ax, 285, 950, "equal rates → UPGMA ok", 20, WHITE, a * e1, w="semibold")
    card(ax, 560, 900, 470, 560, a * e2, ec=COR, fc=CARDC, lw=2.5)
    mini(795, a * e2, long_=True, ok=False)
    tx(ax, 795, 1410, "rates differ", 24, COR, a * e2)
    tx(ax, 795, 950, "UPGMA can give wrong tree", 20, WHITE, a * e2, w="semibold")
    e3 = ease(seg(lt, 8.3, 8.8))
    lbl(ax, 540, 800, "Neighbour joining: no clock assumed", a * e3, WHITE, 24, ec=SKYC)

CODE = ["from scipy.cluster.hierarchy import linkage", "from scipy.spatial.distance import squareform", "",
        "Z = linkage(squareform(D), method=\"average\")", "print(Z)"]
OUT = ["[[0.  1.  1.  2. ]", " [2.  3.  2.  2. ]", " [5.  6.  4.5 4. ]", " [4.  7.  7.  5. ]]"]
NOTE = ["A+B at 1", "C+D at 2", "AB+CD at 4.5", "E+ABCD at 7"]

def s9(ax, t, lt, a, v):
    q0 = ease(seg(lt, 0.1, 0.6))
    card(ax, 50, 880, 980, 620, a * q0, ec=SUN, fc="#071A22", lw=2.5)
    for k, c in enumerate(("#FB7185", "#FDE047", "#86EFAC")):
        ax.add_patch(Circle((95 + k * 34, 1465), 10, fc=c, alpha=a * q0, zorder=10))
    tx(ax, 540, 1465, "upgma.py", 18, MUTED, a * q0, fam=MONO, w="normal")
    for i, ln in enumerate(CODE):
        e = ease(seg(lt, 0.3 + 0.25 * i, 0.6 + 0.25 * i))
        col = SKYC if ln.startswith("from") else WHITE
        tx(ax, 85, 1400 - i * 46, ln, 19, col, a * e, fam=MONO, ha="left", w="normal")
    tx(ax, 85, 1145, "# columns: cluster, cluster, distance, size", 17, MUTED, a * ease(seg(lt, 1.8, 2.2)), fam=MONO, ha="left", w="normal")
    for i, ln in enumerate(OUT):
        e = ease(seg(lt, 2.0 + 0.3 * i, 2.3 + 0.3 * i))
        tx(ax, 85, 1090 - i * 44, ln, 21, LEAF, a * e, fam=MONO, ha="left", w="normal")
        tx(ax, 620, 1090 - i * 44, "← " + NOTE[i], 19, SUN, a * e, ha="left", w="semibold")
    b = pop(lt, 4.6)
    if b > 0:
        pill(ax, 540, 780, 380 * b, 84 * b, SUN, a, z=12); tx(ax, 540, 780, "Save for later", 28 * b, BG, a, z=13)

def V():
    sc = [(s0, 0, 1), (s2, 2, 2), (main, 3, 7), (s8, 8, 8), (s9, 9, 9)]
    hd = [(0, 0, "PHYLOGENETICS", "Sequences → tree"), (1, 1, "ALGORITHM", "UPGMA"),
          (2, 2, "STEP 1", "Distance matrix"), (3, 3, "STEP 2", "Join the closest pair"), (4, 4, "STEP 3", "Average the distances"),
          (5, 6, "REPEAT", "Closest pair again"), (7, 7, "LAST MERGE", "The root"), (8, 8, "THE CATCH", "A molecular clock"), (9, 9, "TRY IT", "SciPy: method=\"average\"")]
    return Video("v_upgma", "ALGORITHM", SUN, sc, hd, gap=0.25, start=0.4, outro=2.6)

if __name__ == "__main__":
    V().main(sys.argv, seed=2)

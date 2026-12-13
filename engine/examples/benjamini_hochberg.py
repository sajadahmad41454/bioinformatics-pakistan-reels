import sys as _s, os as _o; _s.path.insert(0, _o.path.join(_o.path.dirname(_o.path.abspath(__file__)), ".."))
import sys
from eng import *
import eng

# ---------- own theme: deep indigo, mint / violet / coral ----------
eng.BG = "#0A0A23"; eng.BGCMAP = LSC.from_list("g", [eng.BG, "#24205A"]); eng.TEAL = "#A78BFA"; eng.MUTED = "#B4B2D6"; eng.GOLD = "#34D399"
BG = eng.BG; MUTED = eng.MUTED
MINT = "#34D399"; VI = "#A78BFA"; CO = "#FB7185"; SUN = "#FCD34D"; CARDC = "#16153A"; LN = "#34306E"

# ---------------- toy example, computed and checked in code ----------------
P = [0.001, 0.008, 0.012, 0.022, 0.024, 0.041, 0.060, 0.074, 0.205, 0.890]   # sorted
m = len(P); q = 0.05
THR = [q * (i + 1) / m for i in range(m)]
OK = [P[i] <= THR[i] + 1e-12 for i in range(m)]
K = max(i + 1 for i in range(m) if OK[i])
assert K == 5 and OK == [True, True, True, False, True, False, False, False, False, False]
assert sum(p < 0.05 for p in P) == 6 and sum(p <= q / m for p in P) == 1
ADJ = [min(1, min(m * P[j] / (j + 1) for j in range(i, m))) for i in range(m)]
from scipy.stats import false_discovery_control
assert np.allclose(ADJ, false_discovery_control(P))
assert sum(a <= 0.05 for a in ADJ) == K
GENES = ["g7", "g2", "g9", "g4", "g1", "g10", "g3", "g6", "g8", "g5"]       # gene name of rank i
UNS = ["g1", "g2", "g3", "g4", "g5", "g6", "g7", "g8", "g9", "g10"]        # display order before sorting
RANK = {g: i for i, g in enumerate(GENES)}
def fmt(p): return f"{p:.3f}"

# chart geometry
X0, X1, YB, YT = 150, 990, 760, 1320; VMAX = 0.1
SL = (X1 - X0) / m
def bx(i): return X0 + SL * (i + 0.5)
def by(v): return YB + (YT - YB) * min(v, VMAX) / VMAX

def lbl(ax, x, y, s, al, col=WHITE, size=22, z=14, ec=VI):
    if al <= 0.01: return
    w = wpx(s, size) * 1.08 + 56
    pill(ax, x, y, w, size * 2.3, CARDC, al, ec=ec, lw=2, z=z); tx(ax, x, y, s, size, col, al, z=z + 1)

# ---------------- scenes ----------------
def s0(ax, t, lt, a, v):
    nx, ny = 40, 25; sx = 22; x0 = 540 - nx * sx / 2 + sx / 2; y0 = 1440
    rr = np.random.default_rng(7); red = set(rr.choice(nx * ny, 50, replace=False).tolist())
    q0 = ease(seg(lt, 0.1, 1.0)); t1 = v.T[1] - v.T[0]
    xs, ys, cs = [], [], []
    for k in range(nx * ny):
        i, j = k % nx, k // nx
        if (i + j) / (nx + ny) > q0 * 1.05: continue
        xs.append(x0 + i * sx); ys.append(y0 - j * sx)
        r_ = ease(seg(lt, t1 + 0.3 + (k % 50) * 0.03, t1 + 0.6 + (k % 50) * 0.03)) if k in red else 0
        cs.append(mixc(VI, CO, r_) + (a * (0.45 + 0.55 * r_),))
    if xs: ax.scatter(xs, ys, s=150, c=cs, marker="s", linewidths=0, zorder=8)
    tx(ax, 540, y0 + 50, "20,000 genes   (1 square = 20 genes)", 22, MUTED, a * q0, w="semibold")
    e = ease(seg(lt, 2.0, 2.5)) * (1 - ease(seg(lt, t1 - 0.3, t1)))
    lbl(ax, 540, 800, "one test per gene:  p < 0.05 ?", a * e, WHITE, 26)
    e2 = ease(seg(lt, t1 + 0.4, t1 + 0.9))
    lbl(ax, 540, 800, "20,000 × 0.05  ≈  1,000 hits by chance", a * e2, WHITE, 26, ec=CO)

def s2(ax, t, lt, a, v):
    b = pop(lt, 0.2, 0.5)
    if b > 0: tx(ax, 540, 1330, "BH", 150 * b, MINT, a)
    e = ease(seg(lt, 0.8, 1.3))
    tx(ax, 540, 1180, "Benjamini & Hochberg, 1995", 32, WHITE, a * e)
    tx(ax, 540, 1130, "J. R. Statist. Soc. B 57: 289–300", 21, MUTED, a * e, w="normal")
    e2 = ease(seg(lt, 4.2, 4.8))
    card(ax, 110, 780, 860, 280, a * e2, ec=MINT, fc=CARDC, lw=2.5)
    tx(ax, 540, 1005, "FALSE DISCOVERY RATE", 22, MINT, a * e2)
    tx(ax, 540, 925, "FDR = expected share of false hits", 32, WHITE, a * e2)
    tx(ax, 540, 845, "FDR 5%: on average, ≤ 5% of your hits are false", 22, MUTED, a * ease(seg(lt, 6.5, 7.0)), w="semibold")

def chart(ax, t, lt, a, v):
    T = v.T
    def at(i): return t - T[i]
    def ph(i): return t >= T[i]
    # ---- line 3: unsorted tiles ----
    sortu = ease(seg(at(4), 0.2, 1.8)) if ph(4) else 0.0
    grow = ease(seg(at(4), 1.2, 2.4)) if ph(4) else 0.0
    axes_al = a * ease(seg(at(4), 0.0, 0.6)) if ph(4) else 0
    if axes_al > 0:
        ax.plot([X0, X1 + 10], [YB, YB], color=MUTED, lw=2, alpha=axes_al, zorder=6)
        ax.plot([X0, X0], [YB, YT + 20], color=MUTED, lw=2, alpha=axes_al, zorder=6)
        for yv in (0.0, 0.025, 0.05, 0.075, 0.1):
            tx(ax, X0 - 14, by(yv), f"{yv:g}", 15, MUTED, axes_al, ha="right", fam=MONO, w="normal")
            if yv > 0: ax.plot([X0, X1], [by(yv), by(yv)], color=LN, lw=1, alpha=axes_al * 0.6, zorder=5)
        tx(ax, 70, (YB + YT) / 2, "p-value", 18, MUTED, axes_al, rot=90, w="semibold")
        tx(ax, X1 + 8, YB - 28, "rank", 17, MUTED, axes_al, w="semibold", ha="left")
    # threshold line (line 5)
    lin = ease(seg(at(5), 0.4, 2.4)) if ph(5) else 0
    if lin > 0:
        xe = X0 + (X1 - X0) * lin
        ax.plot([X0, xe], [YB, YB + (by(q) - YB) * (xe - X0) / (X1 - X0)], color=SUN, lw=4, alpha=a, zorder=20)
        for i in range(m):
            if bx(i) <= xe: ax.add_patch(Circle((bx(i), by(THR[i])), 8, fc=SUN, ec=BG, lw=2, alpha=a, zorder=21))
        if not ph(6):
            lbl(ax, 540, 1430, "threshold = rank / 10 × 0.05", a * ease(seg(at(5), 1.0, 1.5)), SUN, 24, ec=SUN)
    # scanning (line 6)
    scan = None
    if ph(6) and not ph(7):
        sp = seg(at(6), 0.6, 3.6) * (m - K + 1)
        scan = m - 1 - min(int(sp), m - K)
    found = ph(6) and at(6) > 3.6
    for k, g in enumerate(UNS):
        i = RANK[g]
        ux, uy = 180 + (k % 5) * 180, 1320 - (k // 5) * 260
        tx_, ty_ = bx(i), YB - 30
        x = ux + (tx_ - ux) * sortu; y = uy + (ty_ - uy) * sortu
        tile_al = a * (ease(seg(at(3), 0.3 + 0.08 * k, 0.7 + 0.08 * k)) if ph(3) else 0)
        if tile_al <= 0: continue
        # tile shrinking into rank label
        w_ = 150 - 100 * sortu; h_ = 190 - 150 * sortu
        if sortu < 0.98:
            ax.add_patch(FancyBboxPatch((x - w_ / 2, y - h_ / 2), w_, h_, boxstyle="round,pad=0,rounding_size=16",
                                        fc=to_rgba(CARDC, 0.95 * tile_al * (1 - sortu)), ec=to_rgba(VI, tile_al * (1 - sortu)), lw=2, zorder=9))
            tx(ax, x, y + 40 * (1 - sortu), g, 26, VI, tile_al * (1 - sortu), z=10)
            tx(ax, x, y - 30 * (1 - sortu), fmt(P[i]), 24, WHITE, tile_al * (1 - sortu), z=10, fam=MONO)
        if sortu > 0:
            tx(ax, tx_, YB - 28, str(i + 1), 20, WHITE, tile_al * sortu, fam=MONO)
            tx(ax, tx_, YB - 85, g, 15, MUTED, tile_al * sortu, w="semibold")
        # bar
        if grow > 0:
            hb = (by(P[i]) - YB) * grow
            col = VI; hl = 0
            if ph(6):
                if scan is not None and i >= scan: col = CO if not OK[i] or i > K - 1 else MINT
                if found and i < K: col = MINT
                if found and i >= K: col = CO
            if ph(8): col = MINT if i < K else mixc(VI, BG, 0.3)
            ax.add_patch(Rectangle((bx(i) - 28, YB), 56, max(hb, 3), fc=to_rgba(col, 0.75 * a), ec=to_rgba(col, a), lw=2, zorder=12))
            top_al = a * grow * (1 - ease(seg(at(8), 0, 0.3)) if ph(8) else 1)
            if P[i] > VMAX:
                tx(ax, bx(i), YT + 20, "↑", 22, col, top_al, z=13)
                tx(ax, bx(i), YT + 52, fmt(P[i]), 15, WHITE, top_al, fam=MONO, w="normal")
            else:
                tx(ax, bx(i), YB + hb + 22, fmt(P[i]), 15, WHITE, a * grow, fam=MONO, w="normal", z=22)
    if scan is not None:
        ax.add_patch(FancyBboxPatch((bx(scan) - 38, YB - 50), 76, YT - YB + 110, boxstyle="round,pad=0,rounding_size=14",
                                    fc="none", ec=to_rgba(WHITE, a * 0.9), lw=3, zorder=24))
    if ph(6) and not ph(7):
        e = ease(seg(at(6), 3.6, 4.1))
        lbl(ax, 540, 1430, "rank 5:  0.024 ≤ 0.025  ✓", a * e, MINT, 26, ec=MINT)
    if ph(7) and not ph(8):
        e = ease(seg(at(7), 0.2, 0.7))
        ax.annotate("", xy=(bx(3), by(P[3]) + 30), xytext=(bx(3) - 60, by(P[3]) + 220),
                    arrowprops=dict(arrowstyle="-|>", color=CO, lw=3, alpha=a * e, mutation_scale=22), zorder=25)
        tx(ax, bx(3) - 60, by(P[3]) + 250, "0.022 > 0.020, still in", 20, CO, a * e)
        e2 = ease(seg(at(7), 2.2, 2.7))
        ax.add_patch(FancyBboxPatch((X0 + 6, YB - 125), SL * K - 12, YT - YB + 150, boxstyle="round,pad=0,rounding_size=18",
                                    fc=to_rgba(MINT, 0.08 * a * e2), ec=to_rgba(MINT, a * e2), lw=3, zorder=4))
        lbl(ax, 540, 1430, "ranks 1–5 = discoveries", a * e2, MINT, 26, ec=MINT)
    # compare (line 8)
    if ph(8):
        rows = [("p < 0.05", 0.05, CO, "6 genes", 0.3), ("Bonferroni 0.05/10", 0.005, SUN, "1 gene", 2.4), ("Benjamini–Hochberg", None, MINT, "5 genes", 4.4)]
        for k, (nm, yv, col, res, t0) in enumerate(rows):
            e = ease(seg(at(8), t0, t0 + 0.5))
            if yv is not None:
                ax.plot([X0, X1], [by(yv), by(yv)], color=col, lw=3, ls="--", alpha=a * e, zorder=19)
            y = 1600 - 0 * k
        # compact result strip above the chart
        for k, (nm, yv, col, res, t0) in enumerate(rows):
            e = ease(seg(at(8), t0, t0 + 0.5)); x = 200 + k * 340
            if e <= 0: continue
            card(ax, x - 155, 1378, 310, 104, a * e, ec=col, fc=CARDC, lw=2.5, z=26)
            tx(ax, x, 1452, nm, 17 if k else 19, col, a * e, z=27, w="semibold")
            tx(ax, x, 1408, res, 30, WHITE, a * e, z=27)

def s9(ax, t, lt, a, v):
    q0 = ease(seg(lt, 0.1, 0.6))
    card(ax, 90, 930, 900, 560, a * q0, ec=MINT, fc=CARDC, lw=2.5)
    tx(ax, 140, 1440, "DESeq2  results()", 26, MINT, a * q0, fam=MONO, ha="left")
    cols = [(160, "gene"), (440, "pvalue"), (760, "padj")]
    for x, c in cols: tx(ax, x, 1375, c, 22, MUTED, a * q0, fam=MONO, ha="left", w="normal")
    ax.plot([140, 940], [1350, 1350], color=LN, lw=2, alpha=a * q0, zorder=9)
    for i in range(6):
        y = 1310 - i * 58; e = ease(seg(lt, 0.4 + 0.15 * i, 0.8 + 0.15 * i))
        hit = ADJ[i] <= 0.05
        tx(ax, 160, y, GENES[i], 22, WHITE, a * e, fam=MONO, ha="left", w="normal")
        tx(ax, 440, y, fmt(P[i]), 22, WHITE, a * e, fam=MONO, ha="left", w="normal")
        tx(ax, 760, y, f"{ADJ[i]:.3f}", 22, MINT if hit else CO, a * e, fam=MONO, ha="left")
    tx(ax, 540, 965, "toy values  ·  padj = Benjamini–Hochberg adjusted p", 18, MUTED, a * q0, w="normal")
    b = pop(lt, 3.6)
    if b > 0:
        pill(ax, 540, 810, 380 * b, 84 * b, MINT, a, z=12); tx(ax, 540, 810, "Save for later", 28 * b, BG, a, z=13)

def V():
    sc = [(s0, 0, 1), (s2, 2, 2), (chart, 3, 8), (s9, 9, 9)]
    hd = [(0, 1, "THE PROBLEM", "Testing 20,000 genes"), (2, 2, "STATISTICAL METHOD", "Benjamini–Hochberg FDR"),
          (3, 3, "TOY EXAMPLE", "10 genes, FDR 5%"), (4, 4, "STEP 1", "Sort and rank"), (5, 5, "STEP 2", "A threshold per rank"),
          (6, 7, "STEP 3", "Largest rank under the line"), (8, 8, "COMPARE", "Three cut-offs"), (9, 9, "IN PRACTICE", "DESeq2 padj")]
    return Video("v_bh", "ALGORITHM", MINT, sc, hd, gap=0.25, start=0.4, outro=2.6)

if __name__ == "__main__":
    V().main(sys.argv, seed=1)

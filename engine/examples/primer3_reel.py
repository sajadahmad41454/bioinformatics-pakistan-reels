import sys as _s, os as _o; _s.path.insert(0, _o.path.dirname(_o.path.abspath(__file__)))
from eng import *
import eng

# ---------- own theme: wine / burgundy "PCR bench", coral + lime + cyan + cream ----------
eng.BG = "#17060F"; eng.BGCMAP = LSC.from_list("g", [eng.BG, "#3D1026"]); eng.TEAL = "#FDA4AF"; eng.MUTED = "#D8B4C4"
BG = eng.BG; MUTED = eng.MUTED
CO = "#FB7185"; COL = "#FFE4E6"; LI = "#A3E635"; LIL = "#ECFCCB"; CY = "#67E8F9"; CYL = "#CFFAFE"; CR = "#FDE68A"
CARDC = "#2A0C1B"; LN = "#5B2140"; TERM = "#100309"
BASEC = {"A": "#F9A8D4", "C": CR, "G": LI, "T": CY}

# ---- real toy run (primer3-py 2.4.0, computed in this run) ----
LSEQ = "CGAAACTTGTTGGCCCAGTG"; RSEQ = "CCTCTGCGTGACCTGTCAAA"

def lbl(ax, x, y, s, al, col=WHITE, size=24, z=14, ec=CO, fam=None):
    if al <= 0.01: return
    w = (len(s) * size * 1.389 * 0.602 if fam else wpx(s, size)) * 1.08 + 64
    pill(ax, x, y, w, size * 2.4, CARDC, al, ec=ec, lw=2, z=z)
    tx(ax, x, y, s, size, col, al, z=z + 1, fam=fam, w="normal" if fam else "bold")

def term(ax, x, y, w, h, al, title="python", z=8):
    if al <= 0.01: return
    card(ax, x, y, w, h, al, ec=CO, z=z, r=18, fc=TERM, lw=2.5)
    ax.add_patch(FancyBboxPatch((x, y + h - 56), w, 56, boxstyle="round,pad=0,rounding_size=18", fc=to_rgba("#33101F", al), ec="none", zorder=z + 0.1))
    for j, c in enumerate(["#F87171", CR, LI]): ax.add_patch(Circle((x + 34 + j * 28, y + h - 28), 9, fc=to_rgba(c, al), zorder=z + 0.2))
    tx(ax, x + w / 2, y + h - 28, title, 17, MUTED, al, w="normal", z=z + 0.3, fam=MONO)

def typed(ax, x, y, lines, prog, al, size=21, col=COL, z=12, lh=46):
    n = 0
    for i, ln in enumerate(lines):
        k = int(np.clip(prog - n, 0, len(ln))); n += len(ln)
        if k <= 0: break
        c = col[i] if isinstance(col, list) else col
        tx(ax, x, y - i * lh, ln[:k], size, c, al, w="normal", ha="left", z=z, fam=MONO)

def tile(ax, x, y, b, al, s=34, z=10, dim=1.0):
    if al <= 0.01: return
    c = BASEC[b]
    ax.add_patch(FancyBboxPatch((x - s / 2, y - s / 2), s, s, boxstyle="round,pad=0,rounding_size=7", fc=to_rgba(c, 0.28 * al * dim), ec=to_rgba(c, al * dim), lw=1.6, zorder=z))
    tx(ax, x, y, b, s * 0.55, c, al * dim, z=z + 0.5, fam=MONO)

def parrow(ax, x0, x1, y, col, al, z=13, h=26):
    """block arrow from x0 to x1 (direction by sign)"""
    if al <= 0.01 or abs(x1 - x0) < 2: return
    d = np.sign(x1 - x0); hl = min(30, abs(x1 - x0) * 0.4)
    pts = [(x0, y - h / 2), (x1 - d * hl, y - h / 2), (x1 - d * hl, y - h), (x1, y), (x1 - d * hl, y + h), (x1 - d * hl, y + h / 2), (x0, y + h / 2)]
    ax.add_patch(Polygon(pts, closed=True, fc=to_rgba(col, 0.85 * al), ec=to_rgba(WHITE, 0.6 * al), lw=1.5, zorder=z))

RX0, RX1 = 90, 990
def gx(p): return RX0 + (RX1 - RX0) * p / 300

def tbar(ax, y, al, q=1.0, ticks=True):
    ax.add_patch(FancyBboxPatch((RX0, y - 11), (RX1 - RX0) * q, 22, boxstyle="round,pad=0,rounding_size=11", fc=to_rgba(CY, 0.25 * al), ec=to_rgba(CY, al), lw=2, zorder=9))
    if ticks:
        for p in (0, 100, 200, 300):
            tx(ax, gx(p), y - 42, str(p), 17, MUTED, al * q, w="normal", fam=MONO)

# ---------------- scenes ----------------
TOP = "GCTAAAGACAATTACA"
COMP = {"A": "T", "C": "G", "G": "C", "T": "A"}
def s0(ax, t, lt, a, v):
    x0 = 105; sp = 58
    for k, b in enumerate(TOP):
        x = x0 + k * sp
        tile(ax, x, 1250, b, a * ease(seg(lt, 0.2 + 0.03 * k, 0.5 + 0.03 * k)), s=50)
        tile(ax, x, 1180, COMP[b], a * ease(seg(lt, 0.4 + 0.03 * k, 0.7 + 0.03 * k)), s=50)
    tx(ax, 60, 1250, "5'", 18, MUTED, a * ease(seg(lt, 0.3, 0.6)), w="semibold")
    tx(ax, 60, 1180, "3'", 18, MUTED, a * ease(seg(lt, 0.3, 0.6)), w="semibold")
    h = ease(seg(lt, 1.4, 1.9))
    if h > 0:
        ax.add_patch(FancyBboxPatch((x0 + 4 * sp - 30, 1140), 8 * sp, 150, boxstyle="round,pad=0,rounding_size=14", fc=to_rgba(CR, 0.08 * a * h), ec=to_rgba(CR, a * h), lw=3, ls="--", zorder=8))
        tx(ax, x0 + 7.5 * sp, 1330, "region to copy", 22, CR, a * h, w="semibold")
    p1 = ease(seg(lt, 2.4, 3.1)); p2 = ease(seg(lt, 2.8, 3.5))
    if p1 > 0:
        parrow(ax, x0 - 25, x0 - 25 + (4 * sp - 5) * p1, 1085, LI, a * min(1, p1 * 2))
        tx(ax, x0 + 1.5 * sp, 1030, "left primer", 21, LIL, a * p1, w="semibold")
    if p2 > 0:
        xe = x0 + 15 * sp + 25
        parrow(ax, xe, xe - (4 * sp - 5) * p2, 1345, CO, a * min(1, p2 * 2))
        tx(ax, x0 + 13.5 * sp, 1400, "right primer", 21, COL, a * p2, w="semibold")
    b = pop(lt, 4.4)
    if b > 0: lbl(ax, 540, 860, "Primer3", a, COL, 40 * min(b, 1.1), ec=CO)

CODE1 = ["$ pip install primer3-py", ">>> import primer3", ">>> res = primer3.design_primers(",
         "...   seq_args={'SEQUENCE_TEMPLATE': tpl},"]
CODE2 = ["...   global_args={'PRIMER_OPT_SIZE': 20,", "...     'PRIMER_OPT_TM': 60.0,", "...     'PRIMER_PRODUCT_SIZE_RANGE':", "...         [[100, 200]]})"]
def s_code(ax, t, lt, a, v):
    d = v.T[2] - v.T[1]
    term(ax, 40, 760, 1000, 680, a, "python 3 · primer3-py 2.4.0")
    typed(ax, 70, 1330, CODE1, 120 * seg(lt, 0.3, 3.4), a, col=[CR, COL, COL, COL])
    typed(ax, 70, 1330 - 4 * 46, CODE2, 130 * seg(lt, d + 0.1, d + 2.6), a)
    for j, (s, x, t0) in enumerate([("20 bases", 220, d + 1.0), ("Tm 60 °C", 540, d + 2.4), ("100–200 bp", 860, d + 4.4)]):
        lbl(ax, x, 860, s, a * ease(seg(lt, t0, t0 + 0.4)), LIL, 25, ec=LI)

def s_scan(ax, t, lt, a, v):
    q = ease(seg(lt, 0.1, 0.6))
    tbar(ax, 1300, a, q)
    tx(ax, RX1, 1360, "toy template · 300 bases", 20, CY, a * q, w="semibold", ha="right")
    # sliding candidate windows
    u = seg(lt, 1.0, 5.0)
    if 0 < u < 1:
        p = 280 * u
        parrow(ax, gx(p), gx(p + 20), 1240, LI, a * 0.9)
        parrow(ax, gx(300 - p), gx(280 - p), 1180, CO, a * 0.9)
    cnt = int(round(2010 * ease(seg(lt, 1.0, 5.0))))
    for j, (side, okn, col, c2, x) in enumerate([("LEFT", 726, LI, LIL, 290), ("RIGHT", 706, CO, COL, 790)]):
        qa = ease(seg(lt, 1.0, 1.4))
        card(ax, x - 220, 880, 440, 220, a * qa, ec=col, fc=CARDC, z=9, lw=2.5)
        tx(ax, x, 1060, side + " candidates", 20, MUTED, a * qa, w="semibold", z=10)
        tx(ax, x, 990, f"{cnt:,}", 56, c2, a * qa, z=10, fam=MONO)
        tx(ax, x, 920, f"ok: {okn}", 26, col, a * ease(seg(lt, 5.2, 5.6)), z=10, fam=MONO)
    # left-side reasons
    r = ease(seg(lt, 5.6, 6.0))
    if r > 0:
        tx(ax, 90, 800, "PRIMER_LEFT_EXPLAIN", 19, MUTED, a * r, w="normal", ha="left", fam=MONO)
        for k, (nm, n, c) in enumerate([("low Tm", 594, CY), ("high Tm", 677, CO), ("hairpin", 11, CR), ("GC", 2, CR), ("ok", 726, LI)]):
            y = 745 - k * 0; x0 = 90
        tot = 2010; x = 90
        for k, (nm, n, c) in enumerate([("low Tm", 594, CY), ("high Tm", 677, CO), ("other", 13, CR), ("ok", 726, LI)]):
            w = 900 * n / tot * ease(seg(lt, 5.8 + 0.3 * k, 6.2 + 0.3 * k))
            ax.add_patch(Rectangle((x, 710), w, 50, fc=to_rgba(c, 0.75 * a), zorder=9))
            if n > 100: tx(ax, x + 900 * n / tot / 2, 735, f"{nm} {n}", 19, BG, a * ease(seg(lt, 6.2 + 0.3 * k, 6.5 + 0.3 * k)), z=10)
            x += 900 * n / tot

def s_pair(ax, t, lt, a, v):
    d = v.T[5] - v.T[4]
    tbar(ax, 1150, a)
    q = ease(seg(lt, 0.4, 1.0))
    if q > 0:
        parrow(ax, gx(33), gx(33) + (gx(53) - gx(33)) * q, 1210, LI, a)
        tx(ax, gx(33), 1280, "33", 26, LIL, a * q, fam=MONO)
        lbl(ax, 300, 1400, "PRIMER_LEFT_0 = [33, 20]", a * ease(seg(lt, 0.9, 1.3)), LIL, 21, ec=LI, fam=MONO)
        tx(ax, 540, 1335, "5'-" + LSEQ + "-3'", 22, LI, a * ease(seg(lt, 1.4, 1.8)), w="normal", fam=MONO)
    r = ease(seg(lt, d + 0.2, d + 0.8))
    if r > 0:
        parrow(ax, gx(179), gx(179) - (gx(179) - gx(159)) * r, 1090, CO, a)
        tx(ax, gx(178), 1020, "178", 26, COL, a * r, fam=MONO)
        lbl(ax, 700, 900, "PRIMER_RIGHT_0 = [178, 20]", a * ease(seg(lt, d + 0.7, d + 1.1)), COL, 21, ec=CO, fam=MONO)
        tx(ax, 540, 960, "5'-" + RSEQ + "-3'", 22, CO, a * ease(seg(lt, d + 1.2, d + 1.6)), w="normal", fam=MONO)
        tx(ax, 540, 835, "(opposite strand, reads right → left)", 18, MUTED, a * ease(seg(lt, d + 1.6, d + 2.0)), w="normal")
    p = ease(seg(lt, d + 3.4, d + 4.2))
    if p > 0:
        y = 740
        ax.plot([gx(33), gx(33) + (gx(179) - gx(33)) * p], [y, y], color=to_rgba(CR, a), lw=5, zorder=12)
        for xx_ in (gx(33), gx(179)): ax.plot([xx_, xx_], [y - 18, y + 18], color=to_rgba(CR, a * p), lw=4, zorder=12)
        b = pop(lt, d + 4.2)
        if b > 0: lbl(ax, 540, 650, "product: 146 bp", a, CR, 28 * min(b, 1.08), ec=CR)

def s_stats(ax, t, lt, a, v):
    d = v.T[7] - v.T[6]
    dim = 1 - 0.6 * ease(seg(lt, d - 0.2, d + 0.3))
    for j, (nm, col, c2, tm, x) in enumerate([("LEFT", LI, LIL, "59.97", 290), ("RIGHT", CO, COL, "60.25", 790)]):
        q = ease(seg(lt, 0.2 + 0.3 * j, 0.6 + 0.3 * j)) * dim
        card(ax, x - 225, 1010, 450, 420, a * q, ec=col, fc=CARDC, z=9, lw=2.5)
        tx(ax, x, 1385, nm + " PRIMER", 21, col, a * q, w="semibold", z=10)
        for k, (lab, val, t0) in enumerate([("length", "20", 0.6), ("GC %", "55.0", 2.0), ("Tm °C", tm, 3.4)]):
            qq = ease(seg(lt, t0 + 0.2 * j, t0 + 0.4 + 0.2 * j)) * dim
            tx(ax, x - 185, 1295 - k * 105, lab, 22, MUTED, a * qq, w="semibold", ha="left", z=10)
            tx(ax, x + 185, 1295 - k * 105, val, 40, c2, a * qq, ha="right", z=10, fam=MONO)
    if lt > d - 0.3:
        q = ease(seg(lt, d, d + 0.4))
        card(ax, 90, 640, 900, 330, a * q, ec=CR, fc=CARDC, z=13, lw=2.5)
        tx(ax, 140, 925, "PRIMER_PAIR_<n>_PENALTY", 19, MUTED, a * q, w="normal", ha="left", fam=MONO, z=14)
        pens = [0.281, 0.281, 0.283, 0.283, 0.630]
        for k, pv in enumerate(pens):
            qk = ease(seg(lt, d + 0.5 + 0.2 * k, d + 0.9 + 0.2 * k))
            y = 865 - k * 44
            col = CR if k == 0 else MUTED
            tx(ax, 140, y, f"pair {k}", 20, col, a * qk, w="normal", ha="left", fam=MONO, z=14)
            ax.add_patch(Rectangle((300, y - 12), 500 * pv / 0.7 * qk, 24, fc=to_rgba(CR if k == 0 else LN, a), zorder=14))
            tx(ax, 950, y, f"{pv:.3f}", 20, col, a * qk, w="normal", ha="right", fam=MONO, z=14)
        tx(ax, 540, 590, "lower = better", 24, CR, a * ease(seg(lt, d + 1.8, d + 2.2)), w="semibold", z=14)

CHK = [">>> L = res['PRIMER_LEFT_0_SEQUENCE']", ">>> R = res['PRIMER_RIGHT_0_SEQUENCE']",
       ">>> primer3.calc_hairpin(L).structure_found", "False",
       ">>> round(primer3.calc_heterodimer(L, R).tm, 1)", "-29.5"]
def s_check(ax, t, lt, a, v):
    term(ax, 40, 1000, 1000, 440, a, "check the pair")
    typed(ax, 70, 1330, CHK[:3], 130 * seg(lt, 0.1, 1.7), a, size=20)
    tx(ax, 70, 1330 - 3 * 46, CHK[3], 22, LI, a * ease(seg(lt, 1.8, 2.1)), w="bold", ha="left", fam=MONO, z=12)
    typed(ax, 70, 1330 - 4 * 46, [CHK[4]], 47 * seg(lt, 2.6, 3.6), a, size=20)
    tx(ax, 70, 1330 - 5 * 46, CHK[5], 22, CY, a * ease(seg(lt, 3.8, 4.1)), w="bold", ha="left", fam=MONO, z=12)
    # temperature scale
    q = ease(seg(lt, 4.2, 4.8))
    if q > 0:
        y0, y1 = 670, 950
        def ty(T): return y0 + (T + 40) / 110 * (y1 - y0)
        ax.add_patch(FancyBboxPatch((520, y0), 40, (y1 - y0) * q, boxstyle="round,pad=0,rounding_size=20", fc=to_rgba(LN, a), ec=to_rgba(MUTED, a), lw=2, zorder=9))
        for T in (-40, 0, 60):
            tx(ax, 500, ty(T), f"{T} °C", 18, MUTED, a * q, w="normal", ha="right", z=10)
        b1 = ease(seg(lt, 5.0, 5.4)); b2 = ease(seg(lt, 5.8, 6.2))
        if b1 > 0:
            ax.plot([560, 640], [ty(60), ty(60)], color=to_rgba(LI, a * b1), lw=4, zorder=11)
            tx(ax, 660, ty(60), "primer Tm ≈ 60", 22, LIL, a * b1, w="semibold", ha="left", z=11)
        if b2 > 0:
            ax.plot([560, 640], [ty(-29.5), ty(-29.5)], color=to_rgba(CY, a * b2), lw=4, zorder=11)
            tx(ax, 660, ty(-29.5), "dimer Tm −29.5", 22, CYL, a * b2, w="semibold", ha="left", z=11)

def s_idx(ax, t, lt, a, v):
    for r, (lab, base, col, y) in enumerate([("0-based (default)", 0, CO, 1300), ("PRIMER_FIRST_BASE_INDEX = 1", 1, LI, 1060)]):
        q = ease(seg(lt, 0.3 + 2.4 * r, 0.7 + 2.4 * r))
        tx(ax, 90, y + 90, lab, 22, col, a * q, w="semibold", ha="left", fam=MONO if r else None)
        for k in range(6):
            x = 150 + k * 140; idx = base + k
            tile_c = CARDC
            card(ax, x - 55, y - 40, 110, 80, a * q, ec=col, fc=tile_c, z=9, lw=2)
            tx(ax, x, y, str(idx) if k < 4 else ("…" if k == 4 else str(33 + base)), 30, WHITE, a * q, z=10, fam=MONO)
    q3 = ease(seg(lt, 3.6, 4.0))
    if q3 > 0:
        lbl(ax, 540, 840, "PRIMER_LEFT_0  = [34, 20]", a * q3, LIL, 23, ec=LI, fam=MONO)
        lbl(ax, 540, 740, "PRIMER_RIGHT_0 = [179, 20]", a * ease(seg(lt, 4.3, 4.7)), LIL, 23, ec=LI, fam=MONO)

def s_end(ax, t, lt, a, v):
    steps = [("design_primers", "set your rules", LI), ("[33, 20] · [178, 20]", "read the positions", CR), ("Tm · GC · penalty", "compare the pair", CY), ("calc_heterodimer", "check for dimers", CO)]
    for k, (s, sub, c) in enumerate(steps):
        q = pop(lt, 0.2 + 0.6 * k)
        if q <= 0: continue
        y = 1380 - k * 160
        pill(ax, 540, y, 640 * min(q, 1.05), 104, CARDC, a, ec=c, lw=3, z=10)
        tx(ax, 540, y + 14, s, 28 * min(q, 1.05), c, a, z=11, fam=MONO)
        tx(ax, 540, y - 28, sub, 18, MUTED, a, w="semibold", z=11)
        if k < 3: arrow(ax, 540, y - 56, 540, y - 104, MUTED, a * ease(seg(lt, 0.5 + 0.6 * k, 0.8 + 0.6 * k)), lw=3)

def V():
    sc = [(s0, 0, 0), (s_code, 1, 2), (s_scan, 3, 3), (s_pair, 4, 5), (s_stats, 6, 7), (s_check, 8, 8), (s_idx, 9, 9), (s_end, 10, 10)]
    hd = [(0, 0, "TOOL / PIPELINE", "PCR primer design\nwith Primer3"), (1, 2, "THE CODE", "design_primers()"), (3, 3, "TOY RUN", "2,010 candidates per side"),
          (4, 5, "THE BEST PAIR", "Where they bind"), (6, 7, "READ THE RESULT", "Tm, GC and penalty"), (8, 8, "CHECK IT", "Hairpins and dimers"),
          (9, 9, "WATCH OUT", "Zero-based positions"), (10, 10, "THE ROUTINE", "Primers in four steps")]
    return Video("v_p3", "TOOL / PIPELINE", CO, sc, hd, gap=0.2, start=0.4, outro=2.6)

if __name__ == "__main__":
    V().main(sys.argv, seed=1)

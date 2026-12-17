import sys as _s, os as _o; _s.path.insert(0, _o.path.dirname(_o.path.abspath(__file__)))
from eng import *
import eng

# ---------- own theme: graphite "mass-spec lab", amber + sky (b ions) + pink (y ions) + mint ----------
eng.BG = "#0A0D12"; eng.BGCMAP = LSC.from_list("g", [eng.BG, "#1F2A37"]); eng.TEAL = "#FCD34D"; eng.MUTED = "#A8B3C2"
BG = eng.BG; MUTED = eng.MUTED
AM = "#F59E0B"; AML = "#FEF3C7"; BI = "#38BDF8"; BIL = "#E0F2FE"; YI = "#F472B6"; YIL = "#FCE7F3"; MI = "#34D399"; MIL = "#D1FAE5"; RD = "#F87171"
CARDC = "#141A23"; LN = "#334155"; TERM = "#06080B"

# ---- real values computed in this run with pyteomics 5.0.2 ----
PROT = "MSKPLEAGRVFDLTKYPGESAWR"
PEPS = ["MSKPLEAGR", "VFDLTK", "YPGESAWR"]
PEP = "VFDLTK"
BION = [100.076, 247.144, 362.171, 475.255, 576.303]      # b1..b5
YION = [623.340, 476.271, 361.245, 248.160, 147.113]      # y5..y1 (index i -> pep[i+1:])
AAC = {"K": AM, "R": AM, "P": RD}

def lbl(ax, x, y, s, al, col=WHITE, size=24, z=14, ec=AM, fam=None):
    if al <= 0.01: return
    w = (len(s) * size * 1.389 * 0.602 if fam else wpx(s, size)) * 1.08 + 64
    pill(ax, x, y, w, size * 2.4, CARDC, al, ec=ec, lw=2, z=z)
    tx(ax, x, y, s, size, col, al, z=z + 1, fam=fam, w="normal" if fam else "bold")

def term(ax, x, y, w, h, al, title="python", z=8):
    if al <= 0.01: return
    card(ax, x, y, w, h, al, ec=AM, z=z, r=18, fc=TERM, lw=2.5)
    ax.add_patch(FancyBboxPatch((x, y + h - 56), w, 56, boxstyle="round,pad=0,rounding_size=18", fc=to_rgba("#1C2430", al), ec="none", zorder=z + 0.1))
    for j, c in enumerate(["#F87171", AM, MI]): ax.add_patch(Circle((x + 34 + j * 28, y + h - 28), 9, fc=to_rgba(c, al), zorder=z + 0.2))
    tx(ax, x + w / 2, y + h - 28, title, 17, MUTED, al, w="normal", z=z + 0.3, fam=MONO)

def typed(ax, x, y, lines, prog, al, size=21, col=AML, z=12, lh=46):
    n = 0
    for i, ln in enumerate(lines):
        k = int(np.clip(prog - n, 0, len(ln))); n += len(ln)
        if k <= 0: break
        c = col[i] if isinstance(col, list) else col
        tx(ax, x, y - i * lh, ln[:k], size, c, al, w="normal", ha="left", z=z, fam=MONO)

def bead(ax, x, y, aa, al, r=22, col=None, z=10):
    if al <= 0.01: return
    c = col or AAC.get(aa, "#94A3B8")
    ax.add_patch(Circle((x, y), r, fc=to_rgba(c, 0.25 * al), ec=to_rgba(c, al), lw=2, zorder=z))
    tx(ax, x, y, aa, r * 0.95, WHITE if c == "#94A3B8" else c, al, z=z + 0.5, fam=MONO)

# ---------------- scenes ----------------
def s0(ax, t, lt, a, v):
    # DNA strip -> protein chain -> scale
    dna = "ATGAGCAAACCG"
    for k, b in enumerate(dna):
        q = ease(seg(lt, 0.1 + 0.04 * k, 0.4 + 0.04 * k))
        x = 120 + k * 46
        ax.add_patch(FancyBboxPatch((x - 19, 1300 - 19), 38, 38, boxstyle="round,pad=0,rounding_size=7", fc=to_rgba(BCOL[b], 0.25 * a * q), ec=to_rgba(BCOL[b], a * q), lw=1.5, zorder=10))
        tx(ax, x, 1300, b, 19, BCOL[b], a * q, fam=MONO)
    tx(ax, 360, 1365, "genome: what could be made", 21, MUTED, a * ease(seg(lt, 0.5, 0.9)), w="semibold")
    q = ease(seg(lt, 1.4, 1.9))
    arrow(ax, 690, 1300, 760, 1300, MUTED, a * q, lw=3)
    # protein as a wiggly chain on the right
    xs = [800, 850, 895, 930, 960]; ys = [1300, 1340, 1300, 1255, 1300]
    for k, aa in enumerate("MSKPL"):
        qq = ease(seg(lt, 1.6 + 0.12 * k, 1.9 + 0.12 * k))
        if k: ax.plot([xs[k - 1], xs[k]], [ys[k - 1], ys[k]], color=to_rgba(MUTED, 0.6 * a * qq), lw=3, zorder=9)
        bead(ax, xs[k], ys[k], aa, a * qq, r=20)
    tx(ax, 880, 1395, "proteins", 21, MUTED, a * ease(seg(lt, 2.0, 2.4)), w="semibold")
    # mass spectrometer "scale"
    s = ease(seg(lt, 2.8, 3.4))
    if s > 0:
        card(ax, 290, 820, 500, 300, a * s, ec=AM, fc=CARDC, lw=3, z=9)
        tx(ax, 540, 1075, "MASS SPECTROMETER", 20, AM, a * s, w="semibold", z=10)
        for k in range(14):
            h = [20, 60, 30, 140, 40, 25, 180, 50, 30, 90, 20, 120, 35, 15][k] * ease(seg(lt, 3.2 + 0.05 * k, 3.6 + 0.05 * k))
            ax.add_patch(Rectangle((330 + k * 30, 860), 8, h, fc=to_rgba(BI if k % 2 else YI, a), zorder=10))
        tx(ax, 760, 845, "m/z", 18, MUTED, a * s, w="normal", ha="right", z=10, fam=MONO)

def protein_row(ax, y, a, lt, cut, t0=0.2):
    x0 = 72; sp = 41.5
    pos = []
    gap = 0
    for k, aa in enumerate(PROT):
        if k in (9, 15): gap += 26 * cut
        x = x0 + k * sp + gap - 26 * cut
        pos.append(x)
        bead(ax, x, y, aa, a * ease(seg(lt, t0 + 0.025 * k, t0 + 0.3 + 0.025 * k)), r=19)
    return pos

def s_cut(ax, t, lt, a, v):
    cut = ease(seg(lt, 3.0, 3.8))
    pos = protein_row(ax, 1250, a, lt, cut)
    tx(ax, 540, 1330, "toy protein · 23 amino acids", 21, MUTED, a * ease(seg(lt, 0.4, 0.8)), w="semibold")
    # scissors marks after K / R
    for k, aa in enumerate(PROT):
        if aa in "KR" and k < len(PROT) - 1:
            q = ease(seg(lt, 1.2, 1.6))
            xm = (pos[k] + pos[k + 1]) / 2
            nxtP = PROT[k + 1] == "P"
            c = RD if nxtP else AM
            if q > 0:
                ax.plot([xm, xm], [1200, 1300], color=to_rgba(c, a * q), lw=3, ls="--" if nxtP else "-", zorder=12)
                tx(ax, xm, 1170, "no cut (P)" if nxtP else "cut", 18, c, a * q * (ease(seg(lt, 2.0, 2.4)) if nxtP else 1), w="bold", z=12)
    tx(ax, 540, 1080, "after K or R …", 28, AM, a * ease(seg(lt, 1.0, 1.4)), w="bold")
    tx(ax, 540, 1025, "… but usually not before P", 28, RD, a * ease(seg(lt, 2.0, 2.4)), w="bold")
    b = pop(lt, 3.9)
    if b > 0: lbl(ax, 540, 880, "trypsin", a, AML, 36 * min(b, 1.1), ec=AM)

CODE = ["$ pip install pyteomics", ">>> from pyteomics import parser, mass",
        ">>> protein = 'MSKPLEAGRVFDLTKYPGESAWR'", ">>> parser.cleave(protein, 'trypsin')"]
OUT = "{'YPGESAWR', 'MSKPLEAGR', 'VFDLTK'}"
def s_code(ax, t, lt, a, v):
    d = v.T[3] - v.T[2]
    term(ax, 40, 960, 1000, 480, a, "python 3 · pyteomics 5.0.2")
    typed(ax, 70, 1330, CODE, 125 * seg(lt, 0.3, 3.6), a, size=20, col=[AM, AML, AML, AML])
    tx(ax, 70, 1330 - 4 * 46 - 6, OUT, 21, MI, a * ease(seg(lt, 3.8, 4.2)), w="bold", ha="left", fam=MONO, z=12)
    q = ease(seg(lt, d + 0.1, d + 0.6))
    if q > 0:
        # three peptide rows
        for j, p in enumerate(PEPS):
            qq = ease(seg(lt, d + 0.1 + 0.3 * j, d + 0.5 + 0.3 * j))
            y = 830 - j * 90
            for k, aa in enumerate(p):
                bead(ax, 200 + k * 46, y, aa, a * qq, r=20)
            tx(ax, 120, y, f"{j+1}", 22, MUTED, a * qq, w="bold")
        h = ease(seg(lt, d + 1.6, d + 2.0))
        if h > 0:
            ax.add_patch(FancyBboxPatch((200 + 2 * 46 - 30, 830 - 32), 2 * 46 + 14, 64, boxstyle="round,pad=0,rounding_size=14", fc="none", ec=to_rgba(RD, a * h), lw=3, zorder=13))
            tx(ax, 640, 830, "K·P stays joined", 24, RD, a * h, w="bold", ha="left")

WCODE = [">>> mass.calculate_mass(sequence='VFDLTK')", "721.401",
         ">>> mass.calculate_mass(sequence='VFDLTK',", "...     ion_type='M', charge=2)", "361.708"]
def s_weigh(ax, t, lt, a, v):
    term(ax, 40, 1000, 1000, 440, a, "weigh the peptide")
    typed(ax, 70, 1330, [WCODE[0]], 45 * seg(lt, 0.3, 1.6), a, size=20)
    tx(ax, 70, 1330 - 46, WCODE[1], 22, MI, a * ease(seg(lt, 1.8, 2.1)), w="bold", ha="left", fam=MONO, z=12)
    typed(ax, 70, 1330 - 2 * 46, WCODE[2:4], 75 * seg(lt, 3.6, 5.4), a, size=20)
    tx(ax, 70, 1330 - 4 * 46, WCODE[4], 22, MI, a * ease(seg(lt, 5.6, 5.9)), w="bold", ha="left", fam=MONO, z=12)
    # peptide + 2 protons
    q = ease(seg(lt, 5.8, 6.3))
    for k, aa in enumerate(PEP):
        bead(ax, 300 + k * 56, 850, aa, a * q, r=24)
    for j in range(2):
        qq = ease(seg(lt, 6.4 + 0.3 * j, 6.8 + 0.3 * j))
        glowdot(ax, 300 + 5 * 56 + 70 + j * 50, 850 + 30 - j * 20, 13, AM, a * qq, z=11)
        tx(ax, 300 + 5 * 56 + 70 + j * 50, 850 + 30 - j * 20, "+", 18, BG, a * qq, z=12)
    tx(ax, 540, 755, "(721.401 + 2 × 1.007) ÷ 2 = 361.708", 25, AML, a * ease(seg(lt, 7.6, 8.1)), w="normal", fam=MONO)
    b = pop(lt, 8.6)
    if b > 0: lbl(ax, 540, 650, "m/z 361.71", a, AML, 32 * min(b, 1.1), ec=AM)

def s_break(ax, t, lt, a, v):
    sp = 120; x0 = 540 - 2.5 * sp; y = 1250
    br = ease(seg(lt, 1.0, 1.8))
    for k, aa in enumerate(PEP):
        if k < 5:
            ax.plot([x0 + k * sp + 30, x0 + (k + 1) * sp - 30], [y, y], color=to_rgba(MUTED, a * 0.8), lw=4, zorder=9)
        bead(ax, x0 + k * sp, y, aa, a * ease(seg(lt, 0.1 + 0.06 * k, 0.4 + 0.06 * k)), r=34)
    # show one break: after F (b2 / y4)
    if br > 0:
        xm = x0 + 1.5 * sp
        ax.plot([xm - 10, xm + 10], [y - 40, y + 40], color=to_rgba(AM, a * br), lw=5, zorder=12)
        tx(ax, xm, y + 70, "bond breaks", 20, AM, a * br, w="semibold")
    q1 = ease(seg(lt, 1.8, 2.4)); q2 = ease(seg(lt, 3.6, 4.2))
    if q1 > 0:
        for k in range(2):
            bead(ax, 200 + k * 80 - 40 * (1 - q1), 1000, PEP[k], a * q1, r=30, col=BI)
        tx(ax, 240, 920, "b2 = VF", 26, BIL, a * q1, w="bold")
        tx(ax, 240, 870, "keeps the start (N-term)", 19, BI, a * q1, w="semibold")
    if q2 > 0:
        for k in range(4):
            bead(ax, 620 + k * 80 + 40 * (1 - q2), 1000, PEP[k + 2], a * q2, r=30, col=YI)
        tx(ax, 740, 920, "y4 = DLTK", 26, YIL, a * q2, w="bold")
        tx(ax, 740, 870, "keeps the end (C-term)", 19, YI, a * q2, w="semibold")
    # ion table
    tq = ease(seg(lt, 4.6, 5.1))
    if tq > 0:
        card(ax, 90, 610, 900, 210, a * tq, ec=LN, fc=CARDC, z=9)
        tx(ax, 140, 780, "b", 22, BI, a * tq, w="bold", ha="left", z=10, fam=MONO)
        tx(ax, 140, 700, "y", 22, YI, a * tq, w="bold", ha="left", z=10, fam=MONO)
        for i in range(5):
            qq = ease(seg(lt, 4.8 + 0.1 * i, 5.1 + 0.1 * i))
            tx(ax, 255 + i * 160, 780, f"{BION[i]:.2f}", 20, BIL, a * qq, w="normal", z=10, fam=MONO)
            tx(ax, 255 + i * 160, 700, f"{YION[i]:.2f}", 20, YIL, a * qq, w="normal", z=10, fam=MONO)
        tx(ax, 540, 645, "computed with calculate_mass(ion_type='b' / 'y', charge=1)", 15, MUTED, a * tq, w="normal", z=10)

MX0, MX1, MY0 = 110, 1000, 760
def mzx(m): return MX0 + (MX1 - MX0) * m / 700
HB = [0.55, 0.9, 0.6, 0.7, 0.45]; HY = [0.5, 0.75, 1.0, 0.8, 0.65]
def spectrum(ax, a, q, hl=None, ytop=420):
    ax.plot([MX0, MX1], [MY0, MY0], color=to_rgba(MUTED, a * q), lw=2.5, zorder=9)
    for m in (0, 200, 400, 600):
        tx(ax, mzx(m), MY0 - 30, str(m), 16, MUTED, a * q, w="normal", fam=MONO)
    tx(ax, MX1, MY0 - 62, "m/z", 17, MUTED, a * q, w="normal", ha="right", fam=MONO)
    for i in range(5):
        for m, h, c in ((BION[i], HB[i], BI), (YION[i], HY[i], YI)):
            ax.plot([mzx(m), mzx(m)], [MY0, MY0 + ytop * h * q], color=to_rgba(c, a), lw=5, zorder=10, solid_capstyle="butt")

def s_ladder(ax, t, lt, a, v):
    q = ease(seg(lt, 0.2, 1.2))
    spectrum(ax, a, q, ytop=420)
    tx(ax, MX0, 1395, "toy spectrum (simulated from VFDLTK)", 19, MUTED, a * q, w="semibold", ha="left")
    tx(ax, MX0, 1350, "b ions", 22, BI, a * q, w="bold", ha="left")
    tx(ax, MX0 + 130, 1350, "y ions", 22, YI, a * q, w="bold", ha="left")
    g = ease(seg(lt, 2.2, 2.8))
    if g > 0:
        x1, x2 = mzx(BION[0]), mzx(BION[1]); yb = MY0 + 420 * 0.9 + 15
        for x_, m in ((x1, BION[0]), (x2, BION[1])):
            tx(ax, x_ - 52, MY0 + 420 * (HB[0] if m == BION[0] else HB[1]) - 10, f"{m:.2f}", 17, BIL, a * g, w="normal", fam=MONO)
        ax.annotate("", xy=(x2, yb + 40), xytext=(x1, yb + 40), arrowprops=dict(arrowstyle="<|-|>", color=to_rgba(AM, a * g), lw=3, mutation_scale=20), zorder=12)
        tx(ax, (x1 + x2) / 2 + 40, yb + 85, "147.07", 26, AML, a * g, w="bold", fam=MONO)
    b = pop(lt, 4.6)
    if b > 0:
        lbl(ax, 740, 1300, "147.07 = F (phenylalanine)", a, AML, 22 * min(b, 1.1), ec=AM)

def s_search(ax, t, lt, a, v):
    d = v.T[8] - v.T[7]
    q = ease(seg(lt, 0.2, 0.8))
    # database -> predicted spectra cards
    card(ax, 90, 1080, 260, 300, a * q, ec=AM, fc=CARDC, z=9, lw=2.5)
    tx(ax, 220, 1335, "DATABASE", 19, AM, a * q, w="semibold", z=10)
    for k in range(5):
        ax.add_patch(Rectangle((130, 1270 - k * 40), 180 * [1, 0.8, 0.9, 0.6, 0.75][k], 14, fc=to_rgba(MUTED, 0.5 * a * q), zorder=10))
    arrow(ax, 370, 1230, 450, 1230, MUTED, a * ease(seg(lt, 1.0, 1.4)), lw=3)
    cands = [("VFDLTK", 361.708, 10, MI), ("LDFVTK", 361.708, 4, RD)]
    for j, (p, pm, m, c) in enumerate(cands):
        qq = ease(seg(lt, 1.4 + 0.5 * j, 1.9 + 0.5 * j))
        y = 1300 - j * 160
        card(ax, 470, y - 60, 520, 120, a * qq, ec=LN, fc=CARDC, z=9)
        tx(ax, 500, y + 18, p, 30, WHITE, a * qq, w="bold", ha="left", fam=MONO, z=10)
        tx(ax, 500, y - 30, f"precursor m/z {pm:.3f}", 18, MUTED, a * qq, w="normal", ha="left", fam=MONO, z=10)
        r = ease(seg(lt, d + 2.2 + 0.8 * j, d + 2.6 + 0.8 * j))
        if r > 0:
            tx(ax, 960, y, f"{m}/10", 36, c, a * r, w="bold", ha="right", fam=MONO, z=10)
    tq = ease(seg(lt, d + 0.6, d + 1.0))
    if tq > 0:
        lbl(ax, 540, 920, "same mass  ·  361.708", a * tq, AML, 22, ec=AM, fam=MONO)
    # fragment match strip
    s = ease(seg(lt, d + 1.6, d + 2.2))
    if s > 0:
        tx(ax, 90, 820, "peaks matched (±0.02)", 19, MUTED, a * s, w="semibold", ha="left")
        for j, (p, _, m, c) in enumerate(cands):
            y = 760 - j * 70
            tx(ax, 90, y, p, 20, c, a * s, w="normal", ha="left", fam=MONO)
            for k in range(10):
                on = k < m
                qk = ease(seg(lt, d + 2.0 + 0.8 * j + 0.05 * k, d + 2.3 + 0.8 * j + 0.05 * k))
                ax.add_patch(FancyBboxPatch((300 + k * 66, y - 18), 54, 36, boxstyle="round,pad=0,rounding_size=8", fc=to_rgba(c if on else LN, (0.85 if on else 0.5) * a * qk), ec="none", zorder=10))

def s_end(ax, t, lt, a, v):
    steps = [("CUT", "trypsin · parser.cleave", AM), ("WEIGH", "calculate_mass · m/z", AML), ("BREAK", "b ions + y ions", BI), ("SEARCH", "match predicted peaks", MI)]
    for k, (s, sub, c) in enumerate(steps):
        q = pop(lt, 0.1 + 0.45 * k)
        if q <= 0: continue
        y = 1380 - k * 160
        pill(ax, 540, y, 640 * min(q, 1.05), 104, CARDC, a, ec=c, lw=3, z=10)
        tx(ax, 540, y + 14, s, 30 * min(q, 1.05), c, a, z=11)
        tx(ax, 540, y - 28, sub, 18, MUTED, a, w="semibold", z=11, fam=MONO)
        if k < 3: arrow(ax, 540, y - 56, 540, y - 104, MUTED, a * ease(seg(lt, 0.4 + 0.45 * k, 0.7 + 0.45 * k)), lw=3)

def V():
    sc = [(s0, 0, 0), (s_cut, 1, 1), (s_code, 2, 3), (s_weigh, 4, 4), (s_break, 5, 5), (s_ladder, 6, 6), (s_search, 7, 8), (s_end, 9, 9)]
    hd = [(0, 0, "DOMAIN EXPLORER", "Proteomics:\nweighing proteins"), (1, 1, "STEP 1 · CUT", "Trypsin digestion"), (2, 3, "THE CODE", "parser.cleave()"),
          (4, 4, "STEP 2 · WEIGH", "Mass over charge"), (5, 5, "STEP 3 · BREAK", "b ions and y ions"), (6, 6, "READ THE SPECTRUM", "Gaps = amino acids"),
          (7, 8, "STEP 4 · SEARCH", "Which peptide fits?"), (9, 9, "THE ROUTINE", "Bottom-up proteomics")]
    return Video("v_prot", "DOMAIN EXPLORER", AM, sc, hd, gap=0.2, start=0.4, outro=2.6)

if __name__ == "__main__":
    V().main(sys.argv, seed=2)

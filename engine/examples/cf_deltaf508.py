import sys as _s, os as _o; _s.path.insert(0, _o.path.join(_o.path.dirname(_o.path.abspath(__file__)), ".."))
from eng import *
import eng

# ---------- own theme: plum night with coral (mutation) + mint (normal) ----------
eng.BG = "#160A22"; eng.BGCMAP = LSC.from_list("g", [eng.BG, "#3A1650"]); eng.TEAL = "#F9A8D4"; eng.MUTED = "#C9B6DA"
BG = eng.BG; MUTED = eng.MUTED
CO = "#FF6B6B"; COL_ = "#FFE1E1"; MI = "#5EEAD4"; MIL = "#CCFBF1"; LA = "#C4B5FD"; LAL = "#EDE9FE"; GO = "#FCD34D"; GOL = "#FEF3C7"
CARDC = "#24103A"; LN = "#4A2A6B"
NT = {"A": "#5EEAD4", "T": "#7DD3FC", "G": "#86EFAC", "C": "#FDE68A"}

# ---- real sequence window (CFTR c.1516-1530, codons 506-510), checked in code ----
from Bio.Seq import Seq
NORM = "ATCATCTTTGGTGTT"
PAT = NORM[:5] + NORM[8:]           # c.1521_1523delCTT (ClinVar 7105)
assert NORM[5:8] == "CTT" and PAT == "ATCATTGGTGTT"
assert str(Seq(NORM).translate()) == "IIFGV" and str(Seq(PAT).translate()) == "IIGV"
PATG = NORM[:5] + "---" + NORM[8:]  # gapped display row
NCOD = [NORM[k:k + 3] for k in range(0, 15, 3)]; PCOD = ["ATC", "ATT", None, "GGT", "GTT"]

def lbl(ax, x, y, s, al, col=WHITE, size=24, z=14, ec=CO):
    if al <= 0.01: return
    w = wpx(s, size) * 1.08 + 64
    pill(ax, x, y, w, size * 2.4, CARDC, al, ec=ec, lw=2, z=z)
    tx(ax, x, y, s, size, col, al, z=z + 1)

def chrom(ax, x0, x1, y, h, al, cen=0.38, z=8, bands=True):
    if al <= 0.01: return
    xc = x0 + (x1 - x0) * cen
    for a_, b_ in ((x0, xc - 6), (xc + 6, x1)):
        ax.add_patch(FancyBboxPatch((a_, y - h / 2), b_ - a_, h, boxstyle=f"round,pad=0,rounding_size={h/2}", fc=to_rgba(LAL, 0.9 * al), ec=to_rgba(LA, al), lw=2, zorder=z))
    if bands:
        rng = np.random.default_rng(7)
        for xb in np.linspace(x0 + 25, x1 - 25, 17):
            if abs(xb - xc) < 25: continue
            ax.add_patch(Rectangle((xb, y - h / 2 + 2), rng.uniform(8, 22), h - 4, fc=to_rgba("#7C5BA6", 0.8 * al), ec="none", zorder=z + 0.1))

# ---------------- scenes ----------------
def s0(ax, t, lt, a, v):
    b = pop(lt, 0.2, 0.5)
    if b > 0: tx(ax, 540, 1220, "1989", 150 * min(b, 1.1), WHITE, a, z=12)
    q = ease(seg(lt, 0.9, 1.4))
    chrom(ax, 140, 940, 930, 70, a * q)
    mx = 160 + 760 * ease(seg(lt, 1.4, 4.6))
    ring(ax, mx, 930, 70, GO, a * q, lw=6, z=12)
    ax.plot([mx + 50, mx + 100], [880, 820], color=GO, lw=10, alpha=a * q, zorder=12, solid_capstyle="round")
    lbl(ax, 540, 720, "no protein to start from", a * ease(seg(lt, 2.2, 2.7)), COL_, 26)

def lungs(ax, cx, cy, s, al, z=9):
    ax.plot([cx, cx], [cy + 150 * s, cy + 30 * s], color=LA, lw=10 * s, alpha=al, zorder=z, solid_capstyle="round")
    for sg in (-1, 1):
        ax.plot([cx, cx + sg * 55 * s], [cy + 30 * s, cy - 10 * s], color=LA, lw=8 * s, alpha=al, zorder=z, solid_capstyle="round")
        ax.add_patch(Ellipse((cx + sg * 95 * s, cy - 40 * s), 150 * s, 250 * s, fc=to_rgba(LA, 0.12 * al), ec=to_rgba(LA, al), lw=4, zorder=z - 0.1))

def s1(ax, t, lt, a, v):
    q1 = pop(lt, 0.3); q2 = pop(lt, 0.9)
    if q1 > 0:
        lungs(ax, 300, 1100, min(q1, 1.1), a)
        lbl(ax, 300, 760, "lungs", a, LAL, 24, ec=LA)
    if q2 > 0:
        xs = np.linspace(640, 920, 200); ys = 1120 + 90 * np.sin((xs - 640) / 280 * 3 * np.pi) * np.linspace(1, 0.6, 200)
        ys = ys - (xs - 640) * 0.5
        ax.plot(xs, ys, color=LA, lw=26 * min(q2, 1.1), alpha=0.25 * a, zorder=9, solid_capstyle="round")
        ax.plot(xs, ys, color=LA, lw=5, alpha=a, zorder=9.1)
        lbl(ax, 780, 760, "digestive system", a, LAL, 24, ec=LA)
    # mucus blobs accumulating
    rng = np.random.default_rng(3)
    for k in range(26):
        side = k % 2
        st = 1.4 + 0.12 * k
        g = ease(seg(lt, st, st + 0.5))
        if g <= 0: continue
        if side == 0: x, y = 300 + rng.uniform(-150, 150), 1060 + rng.uniform(-110, 60)
        else:
            xx_ = rng.uniform(660, 900); x, y = xx_, 1120 + 90 * np.sin((xx_ - 640) / 280 * 3 * np.pi) * 0.8 - (xx_ - 640) * 0.5
        glowdot(ax, x, y + 3 * np.sin(t * 2 + k), 9 + 5 * g, "#BEF264", a * g * 0.85, z=10)
    lbl(ax, 540, 1420, "thick, sticky mucus", a * ease(seg(lt, 3.0, 3.5)), GOL, 26, ec=GO)

def genepair(ax, cx, cy, cols, al, z=9):
    for j, c in enumerate(cols):
        x = cx - 28 + 56 * j
        ax.add_patch(FancyBboxPatch((x - 16, cy - 90), 32, 180, boxstyle="round,pad=0,rounding_size=16", fc=to_rgba(c, 0.85 * al), ec="none", zorder=z))
        ax.add_patch(Rectangle((x - 16, cy - 12), 32, 24, fc=to_rgba(BG, 0.7 * al), ec="none", zorder=z + 0.1))

def s2(ax, t, lt, a, v):
    for k, cx in enumerate((300, 780)):
        q = pop(lt, 0.2 + 0.3 * k)
        if q > 0:
            genepair(ax, cx, 1250, [MI, CO], a * min(q, 1))
            tx(ax, cx, 1110, "carrier", 24, MUTED, a, w="semibold")
    for cx in (300, 780): arrow(ax, cx, 1080, 540 + (cx - 540) * 0.2, 960, MUTED, a * ease(seg(lt, 1.2, 1.7)), lw=4)
    q = pop(lt, 1.7)
    if q > 0:
        genepair(ax, 540, 840, [CO, CO], a * min(q, 1))
        tx(ax, 540, 700, "both copies mutated  →  CF", 26, COL_, a * ease(seg(lt, 2.0, 2.4)))
    for j, (s, c) in enumerate((("working copy", MI), ("mutant copy", CO))):
        qq = a * ease(seg(lt, 3.2 + 0.3 * j, 3.6 + 0.3 * j))
        ax.add_patch(Circle((330 + 300 * j, 1440), 12, fc=to_rgba(c, qq), zorder=12))
        tx(ax, 352 + 300 * j, 1440, s, 21, WHITE, qq, w="semibold", ha="left")

def s3(ax, t, lt, a, v):
    q = ease(seg(lt, 0.1, 0.6))
    chrom(ax, 120, 960, 1300, 64, a * q)
    tx(ax, 120, 1375, "chromosome 7", 24, LAL, a * q, w="semibold", ha="left")
    rx = 120 + 840 * 0.74
    z_ = ease(seg(lt, 0.8, 1.4))
    if z_ > 0:
        ax.add_patch(Rectangle((rx - 22, 1262), 44, 76, fc="none", ec=to_rgba(GO, a * z_), lw=4, zorder=12))
        tx(ax, rx, 1375, "7q31", 22, GO, a * z_, w="semibold")
        ax.plot([rx - 22, 100], [1262, 1080], color=GO, lw=2, alpha=0.6 * a * z_, zorder=9, ls="--")
        ax.plot([rx + 22, 980], [1262, 1080], color=GO, lw=2, alpha=0.6 * a * z_, zorder=9, ls="--")
        ax.add_patch(FancyBboxPatch((100, 1020), 880, 60, boxstyle="round,pad=0,rounding_size=14", fc=to_rgba(CARDC, a * z_), ec=to_rgba(GO, a * z_), lw=2.5, zorder=10))
        tx(ax, 540, 965, "about 1–2 million bases", 24, GOL, a * z_, w="semibold")
    # walking (small hops) then jumping (big arcs)
    hops = [(130, 190), (190, 250), (250, 310), (310, 370)] + [(370, 560), (560, 760)] + [(760, 820)]
    for k, (x0, x1) in enumerate(hops):
        st = 1.6 + 0.45 * k; g = ease(seg(lt, st, st + 0.4))
        if g <= 0: continue
        hgt = 40 if (x1 - x0) < 100 else 150
        xs = np.linspace(x0, x0 + (x1 - x0) * g, 40); ys = 1085 + hgt * np.sin(np.pi * (xs - x0) / (x1 - x0))
        ax.plot(xs, ys, color=(LA if hgt < 100 else MI), lw=4, alpha=a, zorder=11)
        ax.add_patch(Circle((x0 + (x1 - x0) * g, 1080), 8, fc=to_rgba(WHITE, a), zorder=12))
    tx(ax, 250, 860, "walking", 24, LAL, a * ease(seg(lt, 1.6, 2.0)), w="semibold")
    tx(ax, 560, 860, "jumping", 24, MIL, a * ease(seg(lt, 3.4, 3.8)))
    b = pop(lt, 4.9)
    if b > 0:
        pill(ax, 860, 1050, 170 * min(b, 1.1), 74, CO, a, z=13)
        tx(ax, 860, 1050, "CFTR", 30 * min(b, 1.1), WHITE, a, z=14)
        lbl(ax, 540, 720, "gene found: CFTR", a * ease(seg(lt, 5.2, 5.6)), COL_, 28)

def s4(ax, t, lt, a, v):
    # membrane
    for yy_ in (1130, 990):
        for x in np.arange(60, 1030, 34):
            if 470 < x < 610: continue
            ax.add_patch(Circle((x, yy_), 14, fc=to_rgba(LA, 0.55 * a), ec="none", zorder=9))
    q = pop(lt, 0.3)
    if q > 0:
        for sg in (-1, 1):
            ax.add_patch(FancyBboxPatch((540 + sg * 50 - 35, 920), 70, 280, boxstyle="round,pad=0,rounding_size=30", fc=to_rgba(CO, 0.85 * a), ec="none", zorder=10))
        tx(ax, 540, 1330, "CFTR channel", 26 * min(q, 1.1), COL_, a)
    for k in range(5):
        ph = (lt * 0.45 + k / 5) % 1
        if lt < 1.0: continue
        y = 1250 - 330 * ph
        x = 540 + (0 if 900 < y < 1220 else 140 * np.sin(k * 2.1) * (abs(y - 1060) / 190 - 0.85))
        aa = a * np.sin(np.pi * ph)
        glowdot(ax, x, y, 13, GO, aa, z=11)
        tx(ax, x + 100, y, "Cl⁻", 18, GOL, aa, ha="left", z=12)
    tx(ax, 120, 1180, "outside", 20, MUTED, a * ease(seg(lt, 0.6, 1.0)), w="semibold", ha="left")
    tx(ax, 120, 935, "inside", 20, MUTED, a * ease(seg(lt, 0.6, 1.0)), w="semibold", ha="left")
    lbl(ax, 540, 760, "1,480 amino acids", a * ease(seg(lt, 1.6, 2.0)), LAL, 24, ec=LA)

def s5(ax, t, lt, a, v):
    d = v.T[6] - v.T[5]
    x0 = 148; st = 56
    q = ease(seg(lt, 0.2, 0.7))
    tx(ax, x0 - 20, 1300, "normal", 22, MIL, a * q, w="semibold", ha="left")
    tx(ax, x0 - 20, 950, "patient", 22, COL_, a * q, w="semibold", ha="left")
    hl = lt > d + 0.3
    letters_al = lambda i: a * ease(seg(lt, 0.3 + 0.05 * i, 0.6 + 0.05 * i))
    for i, ch in enumerate(NORM):
        al = letters_al(i)
        if hl and 5 <= i <= 7:
            ax.add_patch(FancyBboxPatch((x0 + i * st - 25, 1200), 50, 56, boxstyle="round,pad=0,rounding_size=8", fc=to_rgba(CO, 0.35 * al), ec=to_rgba(CO, al), lw=2, zorder=10))
        tx(ax, x0 + i * st, 1228, ch, 36, NT[ch], al, fam=MONO, z=11)
    for i, ch in enumerate(PATG):
        al = letters_al(i) * ease(seg(lt, 1.0, 1.4))
        tx(ax, x0 + i * st, 1030, "–" if ch == "-" else ch, 36, CO if ch == "-" else NT[ch], al, fam=MONO, z=11)
        if ch != "-":
            ax.plot([x0 + i * st] * 2, [1080, 1178], color=MUTED, lw=2.5, alpha=0.6 * al * ease(seg(lt, 1.6, 2.0)), zorder=9)
    if hl:
        lbl(ax, 540, 1400, "C T T  missing", a * ease(seg(lt, d + 0.3, d + 0.7)), COL_, 26)
        tx(ax, 540, 880, "15 bases  →  12 bases", 26, WHITE, a * ease(seg(lt, d + 1.2, d + 1.6)))
        g = ease(seg(lt, d + 2.4, d + 2.9))
        for k in range(5):
            xa = x0 + 3 * k * st - 24; xb = x0 + (3 * k + 2) * st + 24
            ax.plot([xa, xa, xb, xb], [1180, 1170, 1170, 1180], color=GO, lw=3, alpha=a * g, zorder=12)
        lbl(ax, 540, 740, "3 bases = 1 codon → frame intact", a * ease(seg(lt, d + 3.2, d + 3.7)), GOL, 24, ec=GO)

def s7(ax, t, lt, a, v):
    xs = [540 + (k - 2) * 180 for k in range(5)]
    for k in range(5):
        q = ease(seg(lt, 0.2 + 0.15 * k, 0.5 + 0.15 * k))
        isF = k == 2
        tx(ax, xs[k], 1400, str(506 + k), 20, GO if isF else MUTED, a * q, w="semibold", fam=MONO)
        card(ax, xs[k] - 70, 1300, 140, 64, a * q, ec=(CO if isF else LN), fc=CARDC, z=9, r=12, lw=3 if isF else 1.5)
        tx(ax, xs[k], 1332, NCOD[k], 26, MIL, a * q, w="normal", fam=MONO)
        qa = ease(seg(lt, 1.4 + 0.15 * k, 1.7 + 0.15 * k))
        tx(ax, xs[k], 1230, "IIFGV"[k], 40, CO if isF else WHITE, a * qa, fam=MONO)
        # patient
        qp = ease(seg(lt, 3.0 + 0.15 * k, 3.3 + 0.15 * k))
        if PCOD[k] is None:
            ax.add_patch(FancyBboxPatch((xs[k] - 70, 1050), 140, 64, boxstyle="round,pad=0,rounding_size=12", fc="none", ec=to_rgba(CO, a * qp), lw=2.5, ls="--", zorder=9))
            tx(ax, xs[k], 1082, "—", 26, CO, a * qp, fam=MONO)
        else:
            is507 = k == 1
            card(ax, xs[k] - 70, 1050, 140, 64, a * qp, ec=(GO if is507 else LN), fc=CARDC, z=9, r=12, lw=3 if is507 else 1.5)
            tx(ax, xs[k], 1082, PCOD[k], 26, GOL if is507 else COL_, a * qp, w="normal", fam=MONO)
            qa2 = ease(seg(lt, 4.2 + 0.15 * k, 4.5 + 0.15 * k))
            tx(ax, xs[k], 980, str(Seq(PCOD[k]).translate()), 40, WHITE, a * qa2, fam=MONO)
    tx(ax, 540, 1160, "patient", 22, COL_, a * ease(seg(lt, 2.8, 3.1)), w="semibold")
    b = pop(lt, 6.0)
    if b > 0:
        lbl(ax, 540, 850, "Phe508 (F) is gone", a, COL_, 28 * min(b, 1.08))
    tx(ax, 540, 720, "codon 507: ATC → ATT, still isoleucine (I)", 22, GOL, a * ease(seg(lt, 6.6, 7.1)), w="semibold")

def s8(ax, t, lt, a, v):
    g = ease(seg(lt, 0.3, 2.0))
    cx, cy, R = 540, 1100, 230
    ax.add_patch(Wedge((cx, cy), R, 90 - 360 * 0.30 * g, 90, width=70, fc=to_rgba(LA, 0.5 * a), ec="none", zorder=9))
    ax.add_patch(Wedge((cx, cy), R, 90 - 360 * g, 90 - 360 * 0.30 * g, width=70, fc=to_rgba(CO, 0.95 * a), ec="none", zorder=9.5))
    # coral share = 70% (drawn clockwise from 12 o'clock after the 30% lavender part)
    tx(ax, cx, cy + 20, f"~{int(round(70 * g))}%", 74, WHITE, a * ease(seg(lt, 0.3, 0.6)))
    tx(ax, cx, cy - 55, "of CF mutations", 22, MUTED, a * ease(seg(lt, 0.6, 1.0)), w="semibold")
    b = pop(lt, 3.2)
    if b > 0: lbl(ax, 540, 790, "F508del", a, COL_, 34 * min(b, 1.08))
    tx(ax, 540, 680, "Kerem et al., Science 1989", 22, MUTED, a * ease(seg(lt, 3.6, 4.0)), w="semibold")

def s9(ax, t, lt, a, v):
    # ER on the left, cell surface membrane on the right
    q = ease(seg(lt, 0.1, 0.5))
    card(ax, 90, 880, 260, 360, a * q, ec=LA, fc=CARDC, z=8)
    tx(ax, 220, 1200, "ER", 30, LAL, a * q)
    tx(ax, 220, 1155, "(where it is made)", 18, MUTED, a * q, w="normal")
    for y in np.arange(830, 1320, 32): ax.add_patch(Circle((930, y), 13, fc=to_rgba(LA, 0.55 * a * q), ec="none", zorder=9))
    tx(ax, 930, 1370, "cell surface", 22, LAL, a * q, w="semibold")
    # misfolded chain that crumbles
    br = ease(seg(lt, 1.6, 3.0))
    rng = np.random.default_rng(5)
    s_ = np.linspace(0, 1, 40)
    px = 160 + 130 * s_ + 30 * np.sin(s_ * 19) ; py = 950 + 200 * s_ + 40 * np.cos(s_ * 23)
    off = rng.normal(0, 1, (40, 2)) * 60 * br
    if br < 0.05:
        ax.plot(px, py, color=CO, lw=6, alpha=a * ease(seg(lt, 0.4, 0.9)), zorder=11, solid_capstyle="round")
    else:
        for k in range(39):
            ax.plot([px[k] + off[k, 0], px[k + 1] + off[k, 0]], [py[k] + off[k, 1], py[k + 1] + off[k, 1]], color=CO, lw=6, alpha=a * (1 - 0.7 * br), zorder=11, solid_capstyle="round")
    tx(ax, 220, 820, "folds poorly", 22, COL_, a * ease(seg(lt, 0.8, 1.2)), w="semibold") if br < 0.5 else tx(ax, 220, 820, "broken down", 22, COL_, a, w="semibold")
    g = ease(seg(lt, 2.4, 3.0))
    ax.plot([380, 870], [1060, 1060], color=MUTED, lw=4, ls="--", alpha=a * g, zorder=10)
    b = pop(lt, 3.0)
    if b > 0:
        for sg in (-1, 1): ax.plot([625 - 45 * b, 625 + 45 * b], [1060 - sg * 45 * b, 1060 + sg * 45 * b], color=CO, lw=10, alpha=a, zorder=12, solid_capstyle="round")
    lbl(ax, 540, 690, "never reaches the surface", a * ease(seg(lt, 3.3, 3.8)), COL_, 26)

def s10(ax, t, lt, a, v):
    q = ease(seg(lt, 0.1, 0.6))
    card(ax, 70, 820, 940, 600, a * q, ec=LA, fc=CARDC, z=8, lw=2.5)
    tx(ax, 110, 1370, "ClinVar  ·  Variation ID 7105", 22, MUTED, a * q, w="semibold", ha="left")
    rows = [("gene", "CFTR  (7q31.2)", LAL), ("cDNA", "NM_000492.4:c.1521_1523del", MIL), ("protein", "NP_000483.3:p.Phe508del", COL_),
            ("type", "3 bp in-frame deletion", GOL)]
    for k, (lab, val, c) in enumerate(rows):
        qq = a * ease(seg(lt, 0.6 + 0.4 * k, 1.0 + 0.4 * k))
        y = 1280 - k * 95
        tx(ax, 110, y, lab, 20, MUTED, qq, w="semibold", ha="left")
        tx(ax, 260, y, val, 23, c, qq, w="normal", ha="left", fam=MONO)
    b = pop(lt, 2.5)
    if b > 0:
        pill(ax, 540, 900, 520 * min(b, 1.05), 70, CO, a, z=10)
        tx(ax, 540, 900, "Pathogenic · cystic fibrosis", 24 * min(b, 1.05), WHITE, a, z=11)
    lbl(ax, 540, 700, "1,000+ known CFTR mutations", a * ease(seg(lt, 3.2, 3.7)), LAL, 24, ec=LA)

def s11(ax, t, lt, a, v):
    steps = [("map", "chromosome 7 region", LA), ("walk + jump", "reach CFTR", MI), ("align", "find the 3-base gap", GO), ("translate", "F508 missing", CO)]
    for k, (w_, s, c) in enumerate(steps):
        q = pop(lt, 0.2 + 0.5 * k)
        if q <= 0: continue
        y = 1360 - k * 150
        pill(ax, 540, y, 800 * min(q, 1.05), 96, CARDC, a, ec=c, lw=3, z=10)
        tx(ax, 190, y, w_, 24 * min(q, 1.05), c, a, ha="left", z=11)
        tx(ax, 890, y, s, 24 * min(q, 1.05), WHITE, a, w="semibold", ha="right", z=11)
        if k < 3: arrow(ax, 540, y - 52, 540, y - 96, MUTED, a * ease(seg(lt, 0.5 + 0.5 * k, 0.8 + 0.5 * k)), lw=3)

def V():
    sc = [(s0, 0, 0), (s1, 1, 1), (s2, 2, 2), (s3, 3, 3), (s4, 4, 4), (s5, 5, 6), (s7, 7, 7), (s8, 8, 8), (s9, 9, 9), (s10, 10, 10), (s11, 11, 11)]
    hd = [(0, 0, "DISEASE × BIOINFORMATICS", "The gene hunt of 1989"), (1, 1, "CYSTIC FIBROSIS", "Thick, sticky mucus"), (2, 2, "INHERITANCE", "Two mutant copies"),
          (3, 3, "STEP 1 · MAP", "Find the region"), (4, 4, "THE GENE", "CFTR: a chloride channel"), (5, 6, "STEP 2 · ALIGN", "Patient vs normal"),
          (7, 7, "STEP 3 · TRANSLATE", "One amino acid gone"), (8, 8, "THE 1989 RESULT", "One deletion, most cases"), (9, 9, "WHAT IT DOES", "A misfolded protein"),
          (10, 10, "TODAY", "A ClinVar record"), (11, 11, "THE TAKEAWAY", "Three letters")]
    return Video("v_cf", "DISEASE", CO, sc, hd, gap=0.2, start=0.4, outro=2.6)

if __name__ == "__main__":
    V().main(sys.argv, seed=1)

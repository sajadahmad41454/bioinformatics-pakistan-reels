import sys as _s, os as _o; _s.path.insert(0, _o.path.join(_o.path.dirname(_o.path.abspath(__file__)), ".."))
from eng import *
import eng

# ---------- own theme: deep ink-blue with Python yellow + blue accents ("code notebook") ----------
eng.BG = "#081226"; eng.BGCMAP = LSC.from_list("g", [eng.BG, "#163A6B"]); eng.TEAL = "#FFD43B"; eng.MUTED = "#A9B8D4"
BG = eng.BG; MUTED = eng.MUTED
YE = "#FFD43B"; YEL = "#FFF1B8"; BL = "#5BA3E6"; BLL = "#D6E9FA"; MI = "#5EEAD4"; MIL = "#CCFBF1"; RO = "#FB7185"; ROL = "#FFE4E6"
CARDC = "#0F1E3A"; LN = "#26406B"; TERM = "#050B18"
NT = {"A": "#5EEAD4", "T": "#7DD3FC", "G": "#86EFAC", "C": "#FDE68A"}

# ---- real toy data (Biopython 1.88, computed in this run) ----
G1 = "ATGGCCATTGTAATGGGCCGCTGAAAGGGTGCCCGATAG"
G2 = "GATCGATGGGCCTATATAGGATCGAAAATCGC"
RC1 = "CTATCGGGCACCCTTTCAGCGGCCCATTACAATGGCCAT"
PROT = "MAIVMGR*KGAR*"; PROT_STOP = "MAIVMGR"; PROT_T2 = "MAIVMGRWKGAR*"
assert len(G1) == 39 and len(G2) == 32 and sum(c in "GC" for c in G1) == 22

def lbl(ax, x, y, s, al, col=WHITE, size=24, z=14, ec=YE):
    if al <= 0.01: return
    w = wpx(s, size) * 1.08 + 64
    pill(ax, x, y, w, size * 2.4, CARDC, al, ec=ec, lw=2, z=z)
    tx(ax, x, y, s, size, col, al, z=z + 1)

def term(ax, x, y, w, h, al, title="python", z=8, ec=BL):
    if al <= 0.01: return
    card(ax, x, y, w, h, al, ec=ec, z=z, r=18, fc=TERM, lw=2.5)
    ax.add_patch(FancyBboxPatch((x, y + h - 56), w, 56, boxstyle="round,pad=0,rounding_size=18", fc=to_rgba("#13254A", al), ec="none", zorder=z + 0.1))
    for j, c in enumerate(["#F87171", "#FBBF24", "#4ADE80"]): ax.add_patch(Circle((x + 34 + j * 28, y + h - 28), 9, fc=to_rgba(c, al), zorder=z + 0.2))
    tx(ax, x + w / 2, y + h - 28, title, 17, MUTED, al, w="normal", z=z + 0.3, fam=MONO)

def typed(ax, x, y, lines, prog, al, size=24, col=BLL, z=12, lh=48):
    n = 0
    for i, ln in enumerate(lines):
        k = int(np.clip(prog - n, 0, len(ln))); n += len(ln)
        if k <= 0: break
        c = MUTED if ln.lstrip().startswith("#") else (YEL if ln.startswith(">>>") or ln.startswith("...") or ln.startswith("$") else col)
        tx(ax, x, y - i * lh, ln[:k], size, c, al, w="normal", ha="left", z=z, fam=MONO)

def letters(ax, s, x0, y, al, step=24, size=24, hl=None, dim=None, z=11, cols=None):
    for i, ch in enumerate(s):
        if al <= 0.01: break
        c = (cols[i] if cols else NT.get(ch, WHITE))
        a = al * (0.3 if (dim and dim(i)) else 1)
        if hl and hl(i):
            ax.add_patch(FancyBboxPatch((x0 + i * step - step / 2 + 1, y - 20), step - 2, 40, boxstyle="round,pad=0,rounding_size=5",
                                        fc=to_rgba(c, 0.25 * a), ec="none", zorder=z - 0.5))
        tx(ax, x0 + i * step, y, ch, size, c, a, z=z, fam=MONO)

def fileicon(ax, x, y, s, al, name, col, z=9):
    if al <= 0.01: return
    w, h = 150 * s, 190 * s
    P = [(x - w, y - h), (x + w, y - h), (x + w, y + h - 50 * s), (x + w - 50 * s, y + h), (x - w, y + h)]
    ax.add_patch(Polygon(P, closed=True, fc=to_rgba(CARDC, al), ec=to_rgba(col, al), lw=3, zorder=z))
    ax.add_patch(Polygon([(x + w - 50 * s, y + h), (x + w - 50 * s, y + h - 50 * s), (x + w, y + h - 50 * s)], closed=True, fc=to_rgba(col, 0.4 * al), ec=to_rgba(col, al), lw=2, zorder=z + 0.1))
    tx(ax, x, y + 20 * s, name, 34 * s, col, al, z=z + 1)
    for k in range(4):
        ax.plot([x - w + 30 * s, x + w - 30 * s - (k % 2) * 60 * s], [y - 50 * s - k * 30 * s] * 2, color=to_rgba(col, 0.45 * al), lw=4 * s, zorder=z + 1, solid_capstyle="round")

# ---------------- scenes ----------------
def s0(ax, t, lt, a, v):
    term(ax, 90, 1040, 900, 300, a * ease(seg(lt, 0.1, 0.5)), "python")
    typed(ax, 140, 1200, [">>> from Bio import SeqIO"], 26 * seg(lt, 0.4, 1.6), a, size=30)
    q = ease(seg(lt, 1.4, 2.0))
    helix(ax, t, 820, 160, 920, 46, a * q, turns=2.2, lw=6, rungs=22, c1=BL, c2=YE, z=6)
    b = pop(lt, 2.2)
    if b > 0: lbl(ax, 540, 660, "Biopython", a, YEL, 36 * min(b, 1.1), ec=YE)

def s1(ax, t, lt, a, v):
    for k, (nm, c) in enumerate([("FASTA", MI), ("GenBank", BL)]):
        q = pop(lt, 0.5 + 0.5 * k)
        if q > 0: fileicon(ax, 230, 1250 - k * 330, 0.62 * min(q, 1.1), a, nm, c)
    arrow(ax, 400, 1090, 560, 1090, MUTED, a * ease(seg(lt, 1.6, 2.1)), lw=4)
    q = pop(lt, 2.2)
    if q > 0:
        card(ax, 590, 900, 400, 380, a, ec=YE, fc=CARDC, z=9, lw=3)
        tx(ax, 790, 1220, "Python objects", 26 * min(q, 1.1), YE, a, z=10)
        for j, s in enumerate(["record.id", "record.seq", "len(record)"]):
            tx(ax, 630, 1140 - j * 70, s, 24, BLL, a * ease(seg(lt, 2.6 + 0.3 * j, 3.0 + 0.3 * j)), w="normal", ha="left", z=10, fam=MONO)
    tx(ax, 540, 730, "parsers already written for you", 24, WHITE, a * ease(seg(lt, 4.0, 4.5)), w="semibold")

def s2(ax, t, lt, a, v):
    term(ax, 70, 1060, 940, 300, a, "terminal", ec=YE)
    typed(ax, 110, 1220, ["$ pip install biopython"], 24 * seg(lt, 0.2, 1.4), a, size=30)
    q = ease(seg(lt, 0.9, 1.3))
    term(ax, 70, 700, 940, 300, a * q, "python")
    typed(ax, 110, 860, [">>> import Bio", ">>> Bio.__version__"], 34 * seg(lt, 1.0, 1.7), a * q, size=26, lh=50)
    tx(ax, 110, 760, "'1.88'", 26, MIL, a * ease(seg(lt, 1.7, 1.9)), w="normal", ha="left", z=12, fam=MONO)

CODE1 = [">>> from Bio import SeqIO", ">>> for rec in SeqIO.parse(\"genes.fasta\", \"fasta\"):", "...     print(rec.id, len(rec))"]
def s3(ax, t, lt, a, v):
    d = v.T[4] - v.T[3]
    # the file
    card(ax, 60, 1225, 960, 255, a * ease(seg(lt, 0.1, 0.5)), ec=MI, fc=CARDC, z=8, lw=2)
    tx(ax, 90, 1445, "genes.fasta", 19, MI, a * ease(seg(lt, 0.1, 0.5)), w="semibold", ha="left", z=10, fam=MONO)
    q = ease(seg(lt, 0.4, 1.0))
    tx(ax, 90, 1398, ">gene1", 21, YEL, a * q, w="normal", ha="left", z=10, fam=MONO)
    letters(ax, G1, 100, 1355, a * q, step=22, size=20)
    tx(ax, 90, 1312, ">gene2", 21, YEL, a * q, w="normal", ha="left", z=10, fam=MONO)
    letters(ax, G2, 100, 1269, a * q, step=22, size=20)
    # the code
    term(ax, 40, 830, 1000, 380, a * ease(seg(lt, 1.0, 1.4)), "python")
    typed(ax, 70, 1090, CODE1, 110 * seg(lt, 1.3, 4.2), a, size=21, lh=46)
    if lt > d - 0.2:
        for j, (s, n) in enumerate([("gene1", 39), ("gene2", 32)]):
            qq = ease(seg(lt, d + 0.2 + 0.6 * j, d + 0.5 + 0.6 * j))
            tx(ax, 70, 940 - j * 46, f"{s} {n}", 23, MIL, a * qq, w="normal", ha="left", z=12, fam=MONO)
        for j, (nm, c) in enumerate([("ID", YE), ("sequence", BL), ("length", MI)]):
            lbl(ax, 220 + j * 320, 740, nm, a * ease(seg(lt, 0.3 + 0.5 * j, 0.7 + 0.5 * j)), WHITE, 22, ec=c)

def s5(ax, t, lt, a, v):
    term(ax, 40, 1250, 1000, 200, a, "python")
    typed(ax, 70, 1330, [">>> rec.seq.reverse_complement()"], 32 * seg(lt, 0.2, 1.6), a, size=24)
    x0 = 85; st = 23.5
    q = ease(seg(lt, 0.6, 1.0))
    tx(ax, 540, 1150, "gene1 (5'→3')", 20, MUTED, a * q, w="semibold")
    letters(ax, G1, x0, 1100, a * q, step=st, size=22)
    u = ease(seg(lt, 1.8, 3.4))
    # letters fly from position i to position 38-i, changing to the complement
    comp = {"A": "T", "T": "A", "G": "C", "C": "G"}
    for i, ch in enumerate(G1):
        j = 38 - i
        x = x0 + i * st + (j - i) * st * u
        y = 1000 - 140 * u - 60 * np.sin(np.pi * u) * (1 if i % 2 else -1) * 0.5
        cc = comp[ch] if u > 0.5 else ch
        tx(ax, x, y, cc, 22, NT[cc], a * ease(seg(lt, 1.6, 1.9)), z=11, fam=MONO)
    if u >= 1: assert "".join(comp[c] for c in G1[::-1]) == RC1
    q2 = ease(seg(lt, 3.5, 4.0))
    tx(ax, 540, 800, "reverse complement (5'→3')", 20, MUTED, a * q2, w="semibold")
    lbl(ax, 540, 690, "the opposite strand", a * ease(seg(lt, 4.0, 4.4)), BLL, 24, ec=BL)

def s6(ax, t, lt, a, v):
    d = v.T[7] - v.T[6]
    term(ax, 40, 1180, 1000, 270, a, "python")
    typed(ax, 70, 1330, [">>> from Bio.SeqUtils import gc_fraction", ">>> gc_fraction(rec.seq)"], 64 * seg(lt, 0.2, 2.6), a, size=23, lh=48)
    if lt > d + 3.0: tx(ax, 70, 1225, "0.5641025641025641", 23, MIL, a * ease(seg(lt, d + 3.0, d + 3.3)), w="normal", ha="left", z=12, fam=MONO)
    q = ease(seg(lt, d - 0.1, d + 0.4))
    hg = ease(seg(lt, d + 0.4, d + 1.4))
    letters(ax, G1, 85, 1050, a * q, step=23.5, size=22, hl=lambda i: hg > 0.5 and G1[i] in "GC", dim=lambda i: hg > 0.5 and G1[i] not in "GC")
    # bar
    qb = ease(seg(lt, d + 1.2, d + 1.6)); fill = ease(seg(lt, d + 1.6, d + 3.0))
    if qb > 0:
        ax.add_patch(FancyBboxPatch((90, 880), 900, 56, boxstyle="round,pad=0,rounding_size=14", fc=to_rgba(CARDC, a * qb), ec=to_rgba(LN, a * qb), lw=2, zorder=9))
        ax.add_patch(FancyBboxPatch((90, 880), max(1, 900 * 22 / 39 * fill), 56, boxstyle="round,pad=0,rounding_size=14", fc=to_rgba(YE, 0.75 * a * qb), ec="none", zorder=9.5))
        tx(ax, 90, 840, "0", 18, MUTED, a * qb, w="normal", ha="left", fam=MONO); tx(ax, 990, 840, "1", 18, MUTED, a * qb, w="normal", ha="right", fam=MONO)
    if lt < d: lbl(ax, 540, 880, "a fraction from 0 to 1", a * ease(seg(lt, 2.8, 3.3)), YEL, 24)
    tx(ax, 540, 760, "22 G/C  ÷  39 bases  =  0.564", 30, YEL, a * ease(seg(lt, d + 2.6, d + 3.1)))

def codon_row(ax, lt, a, prot, y, start, hl_tga=False, cut=None):
    cods = [G1[k:k + 3] for k in range(0, 39, 3)]
    for k, cd in enumerate(cods):
        q = ease(seg(lt, start + 0.12 * k, start + 0.12 * k + 0.3))
        dim = (cut is not None and k >= cut)
        x = 100 + k * 73.5
        al = a * q * (0.25 if dim else 1)
        isT = hl_tga and cd == "TGA"
        card(ax, x - 33, y - 26, 66, 52, al, ec=(YE if isT else LN), fc=CARDC, z=9, r=10, lw=3 if isT else 1.5)
        tx(ax, x, y, cd, 17, YEL if isT else BLL, al, w="normal", z=10, fam=MONO)
        aa = prot[k]
        qa = ease(seg(lt, start + 0.6 + 0.12 * k, start + 0.9 + 0.12 * k))
        col = RO if aa == "*" else (YE if (hl_tga and k == 7) else MIL)
        tx(ax, x, y - 66, aa, 30, col, a * qa * (0.25 if dim else 1), z=10, fam=MONO)

def s8(ax, t, lt, a, v):
    i = 8 + sum(t >= v.T[k] - 0.2 for k in (9, 10))
    d9 = v.T[9] - v.T[8]; d10 = v.T[10] - v.T[8]
    term(ax, 40, 1180, 1000, 270, a, "python")
    if i < 10:
        typed(ax, 70, 1330, [">>> rec.seq.translate()"], 24 * seg(lt, 0.3, 1.4), a, size=25)
        if lt > 1.6: tx(ax, 70, 1270, "Seq('MAIVMGR*KGAR*')", 25, MIL, a * ease(seg(lt, 1.6, 1.9)), w="normal", ha="left", z=12, fam=MONO)
        lbl(ax, 540, 1060, "standard genetic code (table 1)", a * ease(seg(lt, 2.2, 2.7)) * (1 - ease(seg(lt, d9 - 0.3, d9))), BLL, 22, ec=BL)
        if lt > d9 - 0.3:
            codon_row(ax, lt, a, PROT, 1030, d9 - 0.3)
            if lt > d9 + 2.4:
                lbl(ax, 540, 820, "*  =  stop codon", a * ease(seg(lt, d9 + 2.4, d9 + 2.8)), ROL, 24, ec=RO)
    else:
        q = ease(seg(lt, d10 - 0.2, d10 + 0.2))
        typed(ax, 70, 1330, [">>> rec.seq.translate(to_stop=True)"], 36 * seg(lt, d10, d10 + 1.4), a, size=25)
        if lt > d10 + 1.6: tx(ax, 70, 1270, "Seq('MAIVMGR')", 25, MIL, a * ease(seg(lt, d10 + 1.6, d10 + 1.9)), w="normal", ha="left", z=12, fam=MONO)
        codon_row(ax, lt, a, PROT, 1030, -5, cut=7 if lt > d10 + 1.6 else None)
        lbl(ax, 540, 820, "stops at the first stop codon", a * ease(seg(lt, d10 + 2.0, d10 + 2.5)), MIL, 24, ec=MI)

def s11(ax, t, lt, a, v):
    term(ax, 40, 1180, 1000, 270, a, "python")
    typed(ax, 70, 1330, [">>> rec.seq.translate(table=2)"], 30 * seg(lt, 0.2, 1.4), a, size=25)
    if lt > 1.6: tx(ax, 70, 1270, "Seq('MAIVMGRWKGAR*')", 25, MIL, a * ease(seg(lt, 1.6, 1.9)), w="normal", ha="left", z=12, fam=MONO)
    codon_row(ax, lt, a, PROT_T2, 1030, 0.4, hl_tga=lt > 3.0)
    lbl(ax, 540, 1110, "vertebrate mitochondrial code", a * ease(seg(lt, 1.8, 2.3)), BLL, 22, ec=BL)
    lbl(ax, 540, 820, "TGA  →  W (tryptophan)", a * ease(seg(lt, 3.4, 3.9)), YEL, 26)

def s12(ax, t, lt, a, v):
    steps = [("SeqIO.parse()", "read", MI), (".reverse_complement()", "flip", BL), ("gc_fraction()", "measure", YE), (".translate()", "translate", RO)]
    for k, (s, w_, c) in enumerate(steps):
        q = pop(lt, 0.2 + 0.55 * k)
        if q <= 0: continue
        y = 1360 - k * 150
        pill(ax, 540, y, 700 * min(q, 1.05), 96, CARDC, a, ec=c, lw=3, z=10)
        tx(ax, 240, y, w_, 24 * min(q, 1.05), MUTED, a, w="semibold", ha="left", z=11)
        tx(ax, 840, y, s, 26 * min(q, 1.05), c, a, ha="right", z=11, fam=MONO)
        if k < 3: arrow(ax, 540, y - 52, 540, y - 96, MUTED, a * ease(seg(lt, 0.5 + 0.55 * k, 0.8 + 0.55 * k)), lw=3)

def V():
    sc = [(s0, 0, 0), (s1, 1, 1), (s2, 2, 2), (s3, 3, 4), (s5, 5, 5), (s6, 6, 7), (s8, 8, 10), (s11, 11, 11), (s12, 12, 12)]
    hd = [(0, 0, "TOOL / PIPELINE", "Biopython"), (1, 1, "WHAT IT IS", "Python for biology"), (2, 2, "SETUP", "One command"),
          (3, 4, "STEP 1", "Read a FASTA file"), (5, 5, "STEP 2", "Reverse complement"), (6, 7, "STEP 3", "GC content"),
          (8, 10, "STEP 4", "Translate"), (11, 11, "GENETIC CODES", "Pick the right table"), (12, 12, "THE ROUTINE", "Four steps")]
    return Video("v_bp", "TOOL / PIPELINE", YE, sc, hd, gap=0.2, start=0.4, outro=2.6)

if __name__ == "__main__":
    V().main(sys.argv, seed=2)

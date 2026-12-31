# Malaria + K13: how genome comparison found the artemisinin-resistance marker (DISEASE monthly Reel, 1 Jan 2027). Narration: tts_k13.py
# Facts: Ariey et al., Nature 505:50-55 (2014), doi 10.1038/nature12876 (PMC5007947); WHO malaria fact sheet + artemisinin
# partial resistance Q&A (9 Dec 2026); Khan et al. Malar J 2020 (doi 10.1186/s12936-020-03276-8); Ghanchi et al. Malar J 2021 20:176.
import sys as _s, os as _o; _s.path.insert(0, _o.path.join(_o.path.dirname(_o.path.abspath(__file__)), ".."))
from eng import *
import eng
from Bio.Seq import Seq

# ---------- own theme: "blood smear" (deep wine, ruby cells, amber suspects, mint wild type, lilac lab) ----------
eng.BG = "#16060C"; eng.BGCMAP = LSC.from_list("g", [eng.BG, "#4A1022"]); eng.TEAL = "#FDA4AF"; eng.MUTED = "#D8B4BE"; eng.GOLD = "#FCD34D"
BG = eng.BG; MUTED = eng.MUTED
RU = "#F43F5E"; RUL = "#FFE4E6"; AM = "#FBBF24"; AML = "#FEF3C7"; MI = "#34D399"; MIL = "#D1FAE5"; LI = "#C4B5FD"; LIL = "#EDE9FE"
CARDC = "#2A0C16"; LN = "#5B1A2E"; TERM = "#12040A"
eng.CARD = CARDC

# ---- checks of every number shown ----
assert str(Seq("ATG").translate()) == "M" and str(Seq("ATA").translate()) == "I"
assert 476 * 3 == 1428              # paper: atG -> atA at coding position 1428 = 3rd base of codon 476
WT_N, MUT_N = 16, 33; assert WT_N + MUT_N == 49
SURV_WT, SURV_MUT = 0.17, 18.8      # median RSA0-3h survival (%), Ariey et al. 2014

def lbl(ax, x, y, s, al, col=WHITE, size=24, z=14, ec=RU):
    if al <= 0.01: return
    w = wpx(s, size) * 1.08 + 64
    pill(ax, x, y, w, size * 2.4, CARDC, al, ec=ec, lw=2, z=z)
    tx(ax, x, y, s, size, col, al, z=z + 1)

def rbc(ax, x, y, r, al, para=False, t=0, z=9):
    """red blood cell (top view), optionally with a ring-stage parasite"""
    if al <= 0.01: return
    ax.add_patch(Circle((x, y), r, fc=to_rgba("#E11D48", 0.85 * al), ec=to_rgba("#FB7185", al), lw=2.5, zorder=z))
    ax.add_patch(Circle((x, y), r * 0.55, fc=to_rgba("#9F1239", 0.55 * al), ec="none", zorder=z + 0.1))
    if para:
        px, py = x + r * 0.35 * np.cos(t), y + r * 0.35 * np.sin(t)
        ring(ax, px, py, r * 0.28, LIL, al, lw=3, z=z + 0.2)
        ax.add_patch(Circle((px + r * 0.2, py + r * 0.12), r * 0.09, fc=to_rgba(LI, al), zorder=z + 0.3))

def mosquito(ax, x, y, s, al, t, z=12):
    if al <= 0.01: return
    c = to_rgba("#F5D0D8", al)
    ax.add_patch(Ellipse((x, y), 1.6 * s, 0.38 * s, angle=-12, fc=c, ec="none", zorder=z))           # abdomen
    ax.add_patch(Circle((x - 0.95 * s, y + 0.2 * s), 0.22 * s, fc=c, zorder=z))                        # head
    ax.plot([x - 1.1 * s, x - 1.75 * s], [y + 0.18 * s, y - 0.05 * s], color=c, lw=3, zorder=z)        # proboscis
    fl = 0.25 * np.sin(t * 40)
    for sg in (1, -1):
        ax.add_patch(Ellipse((x - 0.2 * s, y + 0.45 * s), 1.1 * s, 0.32 * s, angle=20 * sg + 25 + 25 * fl * sg,
                             fc=to_rgba("#FFFFFF", 0.25 * al), ec=to_rgba("#FFFFFF", 0.6 * al), lw=1.5, zorder=z - 0.1))
    for k in range(3):
        bx = x - 0.5 * s + k * 0.35 * s
        ax.plot([bx, bx - 0.25 * s, bx - 0.35 * s], [y - 0.1 * s, y - 0.6 * s, y - 1.0 * s], color=c, lw=2, zorder=z)

def flask(ax, x, y, al, col, drug, z=10):
    if al <= 0.01: return
    pts = [(x - 40, y + 150), (x - 40, y + 60), (x - 110, y - 80), (x + 110, y - 80), (x + 40, y + 60), (x + 40, y + 150)]
    ax.add_patch(Polygon(pts, closed=False, fc=to_rgba(col, 0.18 * al), ec=to_rgba(col, al), lw=4, zorder=z))
    ax.add_patch(Polygon([(x - 78, y - 15), (x - 104, y - 72), (x + 104, y - 72), (x + 78, y - 15)], fc=to_rgba(col, 0.45 * al), ec="none", zorder=z - 0.1))
    if drug:
        for k in range(6):
            ax.add_patch(Circle((x - 60 + k * 24, y - 45 + 12 * np.sin(k * 1.7)), 6, fc=to_rgba(AM, al), zorder=z + 0.2))

def suspect(ax, x, y, k, al, glow=0.0, name="?", z=12, fade=1.0):
    if al <= 0.01: return
    ec = mixc(AM, MI, glow) if glow > 0 else AM
    card(ax, x - 62, y - 80, 124, 160, al * fade, ec=ec, fc=CARDC, z=z, lw=3 + 3 * glow)
    if glow > 0: ax.add_patch(FancyBboxPatch((x - 74, y - 92), 148, 184, boxstyle="round,pad=0,rounding_size=28", fc=to_rgba(MI, 0.15 * glow * al), ec="none", zorder=z - 0.1))
    tx(ax, x, y + 40, f"#{k + 1}", 22, MUTED, al * fade, w="semibold", z=z + 1)
    tx(ax, x, y - 18, name, 46, WHITE, al * fade, z=z + 1)

SX = [130, 270, 410, 550, 690, 830, 970]     # 7 suspect slots (x); K13 is #4 by display choice only
K = 3

# ---------------- scenes ----------------
def s2(ax, t, lt, a, v):   # malaria: mosquito + infected red cells
    mx = 300 + 60 * np.sin(t * 0.9); my = 1280 + 30 * np.sin(t * 1.7)
    mosquito(ax, mx, my, 70, a * ease(seg(lt, 0.1, 0.5)), t)
    tx(ax, 300, 1140, "Anopheles mosquito", 22, MUTED, a * ease(seg(lt, 0.4, 0.8)), w="semibold")
    pos = [(690, 1310), (850, 1230), (760, 1120), (930, 1080), (640, 1000), (860, 940)]
    for k, (x, y) in enumerate(pos):
        rbc(ax, x, y, 58, a * ease(seg(lt, 0.6 + 0.15 * k, 1.0 + 0.15 * k)), para=k in (0, 2, 3, 5), t=t * 0.8 + k)
    lbl(ax, 780, 850, "Plasmodium in red blood cells", a * ease(seg(lt, 1.8, 2.2)), RUL, 22)
    q = pop(lt, 3.6)
    if q > 0: lbl(ax, 540, 740, "P. falciparum = deadliest", a, AML, 26 * min(q, 1.06), ec=AM)

def s3(ax, t, lt, a, v):   # 5-year selection experiment
    u = ease(seg(lt, 0.2, 0.6)); w2 = ease(seg(lt, 3.0, 3.5))
    flask(ax, 300, 1200, a * u, RU, True); flask(ax, 780, 1200, a * w2, MI, False)
    tx(ax, 300, 1410, "+ artemisinin", 26, AML, a * u); tx(ax, 780, 1410, "no drug", 26, MIL, a * w2)
    tx(ax, 300, 1050, "F32-ART5", 26, WHITE, a * u, fam=MONO); tx(ax, 780, 1050, "F32-TEM", 26, WHITE, a * w2, fam=MONO)
    tx(ax, 540, 1220, "vs", 34, MUTED, a * w2)
    pr = ease(seg(lt, 0.6, 5.5))
    card(ax, 90, 840, 900, 40, a, ec=LN, fc=TERM, r=20, lw=2)
    if pr > 0: ax.add_patch(FancyBboxPatch((94, 844), 892 * pr, 32, boxstyle="round,pad=0,rounding_size=16", fc=to_rgba(RU, 0.85 * a), ec="none", zorder=9))
    tx(ax, 90, 930, f"{int(round(125 * pr))} cycles", 26, WHITE, a, ha="left", fam=MONO)
    tx(ax, 990, 930, f"{5 * pr:.1f} years", 26, WHITE, a, ha="right", fam=MONO)
    tx(ax, 540, 780, "start: drug-sensitive parasite from a patient in Tanzania", 20, MUTED, a * ease(seg(lt, 1.0, 1.4)), w="semibold")

def s4(ax, t, lt, a, v):   # sequence both genomes and compare
    rng = np.random.default_rng(4); seq = "".join(rng.choice(list("ATGC"), 60))
    diffs = {5, 14}
    off = 0
    for row, (name, col, y) in enumerate((("ART5", RU, 1260), ("TEM", MI, 1120))):
        u = ease(seg(lt, 0.1 + 0.3 * row, 0.5 + 0.3 * row))
        tx(ax, 70, y, name, 24, col, a * u, ha="left", fam=MONO)
        for j in range(20):
            p = off + j; ch = seq[p]
            if row == 0 and p in diffs: ch = "ATGC"[("ATGC".index(seq[p]) + 1) % 4]
            x = 210 + j * 42
            hit = row == 0 and p in diffs
            tx(ax, x, y, ch, 28, AM if hit else NTC(ch), a * u, fam=MONO)
        if row == 0:
            for p in diffs:
                j = p - off
                if 0 <= j < 20:
                    x = 210 + j * 42
                    ax.add_patch(Rectangle((x - 19, 1085), 38, 210, fc=to_rgba(AM, 0.18 * a), ec=to_rgba(AM, 0.8 * a), lw=2, zorder=8))
    lbl(ax, 540, 940, "both genomes read ~460–500× over", a * ease(seg(lt, 1.2, 1.6)), LIL, 24, ec=LI)
    tx(ax, 540, 820, "toy letters · real comparison idea", 18, MUTED, a * ease(seg(lt, 1.5, 1.9)), w="normal")

def NTC(ch): return {"A": "#5EEAD4", "T": "#7DD3FC", "G": "#86EFAC", "C": "#FDE68A"}[ch]

def s5(ax, t, lt, a, v):   # 8 mutations in 7 genes
    q = pop(lt, 0.1)
    if q > 0: tx(ax, 540, 1360, "8 mutations · 7 genes", 52 * min(q, 1.06), WHITE, a)
    for k, x in enumerate(SX):
        u = pop(lt, 0.8 + 0.18 * k)
        if u > 0: suspect(ax, x, 1100, k, a * min(u, 1))
    lbl(ax, 540, 880, "7 suspects", a * ease(seg(lt, 2.4, 2.8)), AML, 28, ec=AM)

def grid49(ax, a, lt, cx, cy, color_on):
    k = 0
    for r in range(7):
        for c in range(7):
            mut = k < MUT_N
            x = cx - 3 * 70 + c * 70; y = cy + 3 * 70 - r * 70
            u = ease(seg(lt, 0.3 + 0.02 * k, 0.6 + 0.02 * k))
            col = mixc("#9CA3AF", RU if mut else MI, color_on)
            ax.add_patch(Circle((x, y), 24, fc=to_rgba(col, 0.9 * a * u), ec="none", zorder=10))
            k += 1

def s6(ax, t, lt, a, v):   # 49 Cambodian parasites
    grid49(ax, a, lt, 540, 1010, 0)
    lbl(ax, 540, 730, "49 parasites · Cambodia (2010–11)", a * ease(seg(lt, 1.6, 2.0)), RUL, 24)
    for k, x in enumerate(SX): suspect(ax, x, 1370, k, a * 0.8)

def s7(ax, t, lt, a, v):   # survival: mutant vs wild type in ONE gene
    for k, x in enumerate(SX):
        g = ease(seg(lt, 0.5, 1.0)) if k == K else 0
        suspect(ax, x, 1360, k, a, glow=g, fade=1.0 if k == K else 1 - 0.6 * ease(seg(lt, 0.5, 1.0)))
    base = 900; hmax = 250
    for j, (nm, val, col, n, x) in enumerate((("wild type", SURV_WT, MI, WT_N, 330), ("mutant", SURV_MUT, RU, MUT_N, 750))):
        u = ease(seg(lt, 1.6 + 0.8 * j, 2.6 + 0.8 * j))
        h = max(6, hmax * val / SURV_MUT) * u
        ax.add_patch(FancyBboxPatch((x - 90, base), 180, h, boxstyle="round,pad=0,rounding_size=10", fc=to_rgba(col, 0.75 * a), ec=to_rgba(col, a), lw=2.5, zorder=10))
        tx(ax, x, base + h + 45, f"{val * u:.2f}%" if val < 1 else f"{val * u:.1f}%", 40, WHITE, a * ease(seg(lt, 1.6 + 0.8 * j, 1.9 + 0.8 * j)))
        tx(ax, x, base - 40, f"{nm}  (n={n})", 22, col, a, w="semibold")
    ax.plot([180, 900], [base, base], color=to_rgba(MUTED, 0.6 * a), lw=2, zorder=9)
    tx(ax, 540, 760, "median ring-stage survival after a drug pulse", 20, MUTED, a * ease(seg(lt, 3.6, 4.0)), w="semibold")

def s8(ax, t, lt, a, v):   # codon 476
    for k, x in enumerate(SX):
        suspect(ax, x, 1380, k, a * (1 if k == K else 0.35), glow=1 if k == K else 0)
    tx(ax, 540, 1250, "codon 476", 30, AML, a * ease(seg(lt, 0.2, 0.6)))
    u = ease(seg(lt, 0.8, 1.2)); w2 = ease(seg(lt, 2.0, 2.4))
    for j, ch in enumerate("ATG"):
        tx(ax, 300 + j * 62, 1160, ch, 64, NTC(ch) if j < 2 else MI, a * u, fam=MONO)
    arrow(ax, 520, 1160, 600, 1160, MUTED, a * w2, lw=4)
    for j, ch in enumerate("ATA"):
        tx(ax, 660 + j * 62, 1160, ch, 64, NTC(ch) if j < 2 else RU, a * w2, fam=MONO)
    tx(ax, 362, 1070, "Met (M)", 28, MIL, a * ease(seg(lt, 3.0, 3.4)))
    tx(ax, 722, 1070, "Ile (I)", 28, RUL, a * ease(seg(lt, 4.0, 4.4)))
    c = ease(seg(lt, 4.6, 5.0))
    card(ax, 80, 730, 920, 230, a * c, ec=LN, fc=TERM, r=18, lw=2.5)
    tx(ax, 110, 910, ">>> Seq(\"ATG\").translate()", 24, LIL, a * c, w="normal", ha="left", fam=MONO, z=12)
    tx(ax, 110, 865, "Seq('M')", 24, MIL, a * c, w="normal", ha="left", fam=MONO, z=12)
    tx(ax, 110, 810, ">>> Seq(\"ATA\").translate()", 24, LIL, a * c, w="normal", ha="left", fam=MONO, z=12)
    tx(ax, 110, 765, "Seq('I')", 24, RUL, a * c, w="normal", ha="left", fam=MONO, z=12)
    tx(ax, 970, 765, "Biopython", 18, MUTED, a * c, w="semibold", ha="right", z=12)

def s9(ax, t, lt, a, v):   # Pakistan surveillance
    rows = [("Khan et al. 2020", "179 isolates · 10 sites · 2018–19"), ("Ghanchi et al. 2021", "249 isolates · Southern Pakistan")]
    for j, (h, s_) in enumerate(rows):
        u = ease(seg(lt, 0.2 + 0.6 * j, 0.6 + 0.6 * j))
        card(ax, 90, 1250 - j * 190, 900, 160, a * u, ec=LN, fc=CARDC, lw=2.5)
        tx(ax, 130, 1365 - j * 190, h, 28, WHITE, a * u, ha="left")
        tx(ax, 130, 1300 - j * 190, s_, 22, MUTED, a * u, w="semibold", ha="left")
        tx(ax, 950, 1330 - j * 190, "Malaria Journal", 18, MUTED, a * u, w="normal", ha="right")
    q = pop(lt, 2.4)
    if q > 0:
        tx(ax, 540, 940, "0", 96 * min(q, 1.06), MI, a)
        tx(ax, 540, 850, "WHO-validated resistance mutations found", 24, MIL, a, w="semibold")
    lbl(ax, 540, 740, "surveillance continues", a * ease(seg(lt, 4.4, 4.8)), AML, 24, ec=AM)

def setup(ax, t, lt, a, v):
    for k, x in enumerate(SX): suspect(ax, x, 1150, k, a * min(pop(lt, 0.1 + 0.08 * k), 1))
    tx(ax, 540, 900, "which gene?", 44, WHITE, a * ease(seg(lt, 0.8, 1.2)))

HOOK = dict(kicker="MALARIA × GENOMES", q="Lab parasites beat\na malaria drug.\nWhich of 7 genes?",
            cover_q="7 genes.\nWhich one beat\nartemisinin?",
            upto=1, reveal=11, pause=0.9, short="Which gene did it?  Answer coming",
            answer="K13 (kelch 13)\nits mutations tracked\nwith parasite survival")

def V():
    sc = [(s2, 2, 2), (s3, 3, 3), (s4, 4, 4), (s5, 5, 5), (s6, 6, 6), (s7, 7, 7), (s8, 8, 8), (s9, 9, 9), (setup, 10, 10)]
    hd = [(2, 2, "DISEASE · MALARIA", "The deadliest parasite"), (3, 3, "THE EXPERIMENT", "5 years of selection"),
          (4, 4, "STEP 1", "Compare two genomes"), (5, 5, "THE DIFF", "Seven suspects"), (6, 6, "STEP 2", "Check real patients"),
          (7, 7, "THE MATCH", "One gene stands out"), (8, 8, "ZOOM IN", "One letter, one amino acid"),
          (9, 9, "PAKISTAN", "Watching for it"), (10, 10, "SO...", "Back to the question")]
    return Video("v_k13", "DISEASE", RU, sc, hd, gap=0.15, outro=2.0, hook=HOOK)

if __name__ == "__main__":
    V().main(sys.argv, seed=2)

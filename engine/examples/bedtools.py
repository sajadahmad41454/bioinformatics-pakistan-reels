# bedtools intersect + BED coordinates (TOOL / PIPELINE Reel, 30 Dec 2026). Narration: tts_bedtools.py
# All outputs below are from a real run of bedtools v2.31.1 on the toy files (see GENES / VARS) in this run.
import sys as _s, os as _o; _s.path.insert(0, _o.path.join(_o.path.dirname(_o.path.abspath(__file__)), ".."))
from eng import *
import eng

# ---------- own theme: "genome browser" (deep pine green, sun-yellow genes, sky variants, green hits, rose misses) ----------
eng.BG = "#04140F"; eng.BGCMAP = LSC.from_list("g", [eng.BG, "#0F4532"]); eng.TEAL = "#6EE7B7"; eng.MUTED = "#A7C4B5"; eng.GOLD = "#FCD34D"
BG = eng.BG; MUTED = eng.MUTED
GE = "#FCD34D"; GEL = "#FEF3C7"; VA = "#38BDF8"; VAL = "#E0F2FE"; HI = "#4ADE80"; HIL = "#DCFCE7"; RO = "#FB7185"; ROL = "#FFE4E6"
CARDC = "#0A241B"; LN = "#1F5A44"; TERM = "#03100B"
eng.CARD = CARDC

# ---- toy files (BED: chrom, start, end, name; 0-based start, end excluded) ----
GENES = [("chr1", 100, 200, "geneA"), ("chr1", 300, 450, "geneB"), ("chr1", 600, 700, "geneC")]
VARS = [("chr1", 150, 151, "var1"), ("chr1", 200, 201, "var2"), ("chr1", 310, 311, "var3"), ("chr1", 449, 450, "var4"), ("chr1", 520, 521, "var5")]
# real bedtools v2.31.1 outputs (tabs shown as spaces)
OUT_DEF = ["chr1  150  151  var1", "chr1  310  311  var3", "chr1  449  450  var4"]
OUT_WAWB = ["chr1 150 151 var1  chr1 100 200 geneA", "chr1 310 311 var3  chr1 300 450 geneB", "chr1 449 450 var4  chr1 300 450 geneB"]
OUT_V = ["chr1  200  201  var2", "chr1  520  521  var5"]
OUT_C = ["chr1  100  200  geneA  1", "chr1  300  450  geneB  2", "chr1  600  700  geneC  0"]
# check the outputs against a half-open overlap rule
ov = lambda a, b: a[0] == b[0] and a[1] < b[2] and b[1] < a[2]
hits = [(v[3], g[3]) for v in VARS for g in GENES if ov(v, g)]
assert hits == [("var1", "geneA"), ("var3", "geneB"), ("var4", "geneB")]
assert [v[3] for v in VARS if not any(ov(v, g) for g in GENES)] == ["var2", "var5"]
assert [sum(ov(v, g) for v in VARS) for g in GENES] == [1, 2, 0]
assert not ov(VARS[1], GENES[0])

def lbl(ax, x, y, s, al, col=WHITE, size=24, z=14, ec=HI):
    if al <= 0.01: return
    w = wpx(s, size) * 1.08 + 64
    pill(ax, x, y, w, size * 2.4, CARDC, al, ec=ec, lw=2, z=z)
    tx(ax, x, y, s, size, col, al, z=z + 1)

def term(ax, x, y, w, h, al, title="bash", z=8):
    if al <= 0.01: return
    card(ax, x, y, w, h, al, ec=LN, z=z, r=18, fc=TERM, lw=2.5)
    ax.add_patch(FancyBboxPatch((x, y + h - 56), w, 56, boxstyle="round,pad=0,rounding_size=18", fc=to_rgba("#0D2E22", al), ec="none", zorder=z + 0.1))
    for j, c in enumerate([RO, GE, HI]): ax.add_patch(Circle((x + 34 + j * 28, y + h - 28), 9, fc=to_rgba(c, al), zorder=z + 0.2))
    tx(ax, x + w / 2, y + h - 28, title, 18, MUTED, al, w="normal", z=z + 0.3, fam=MONO)

def typed(ax, x, y, s, prog, al, size=22, col=HIL, z=12):
    k = int(np.clip(prog, 0, len(s)))
    if k > 0: tx(ax, x, y, s[:k], size, col, al, w="normal", ha="left", z=z, fam=MONO)

# genome track: positions 0..750 -> x 90..990
X0, X1, PMAX = 90, 990, 750
def gx(p): return X0 + (X1 - X0) * p / PMAX
def track(ax, y, al, z=9):
    if al <= 0.01: return
    ax.plot([X0, X1], [y, y], color=to_rgba(MUTED, 0.6 * al), lw=2, zorder=z)
    for p in range(0, PMAX + 1, 150):
        ax.plot([gx(p)] * 2, [y - 10, y + 10], color=to_rgba(MUTED, al), lw=2, zorder=z)
        tx(ax, gx(p), y - 50, str(p), 18, MUTED, al, w="normal", z=z, fam=MONO)
    tx(ax, X0, y + 36, "chr1", 20, MUTED, al, w="semibold", ha="left", z=z, fam=MONO)

def genebox(ax, g, y, al, col=GE, z=10, name=True, h=46):
    if al <= 0.01: return
    x0, x1 = gx(g[1]), gx(g[2])
    ax.add_patch(FancyBboxPatch((x0, y - h / 2), x1 - x0, h, boxstyle="round,pad=0,rounding_size=8", fc=to_rgba(col, 0.35 * al), ec=to_rgba(col, al), lw=2.5, zorder=z))
    if name: tx(ax, (x0 + x1) / 2, y - 90, g[3], 20, col, al, w="semibold", z=z + 1, fam=MONO)

def varmark(ax, v, y, al, col=VA, z=12, name=True, below=False):
    if al <= 0.01: return
    x = gx(v[1] + 0.5)
    ax.plot([x, x], [y - 34, y + 34], color=to_rgba(col, al), lw=4, zorder=z, solid_capstyle="round")
    ax.add_patch(Circle((x, y + 40), 9, fc=to_rgba(col, al), ec="none", zorder=z))
    if name: tx(ax, x, y + (72 if int(v[3][-1]) % 2 else 104), v[3], 18, col, al, w="semibold", z=z, fam=MONO)

# ---------------- scenes ----------------
def s2(ax, t, lt, a, v):   # what intersect does
    q = pop(lt, 0.1)
    if q > 0: tx(ax, 540, 1400, "bedtools intersect", 58 * min(q, 1.06), WHITE, a, fam=MONO)
    ya, yb = 1180, 1040
    u = ease(seg(lt, 0.8, 1.3)); w2 = ease(seg(lt, 1.3, 1.8))
    tx(ax, 120, ya + 50, "A", 26, VA, a * u, ha="left")
    tx(ax, 120, yb + 50, "B", 26, GE, a * w2, ha="left")
    for (s_, e_) in ((80, 230), (400, 560)):
        genebox(ax, ("", s_, e_, ""), ya, a * u, VA, name=False, h=40)
    for (s_, e_) in ((180, 330), (620, 720)):
        genebox(ax, ("", s_, e_, ""), yb, a * w2, GE, name=False, h=40)
    o = ease(seg(lt, 2.2, 2.7))
    if o > 0:
        ax.add_patch(Rectangle((gx(180), yb - 30), gx(230) - gx(180), ya - yb + 60, fc=to_rgba(HI, 0.25 * a * o), ec=to_rgba(HI, a * o), lw=2.5, ls="--", zorder=13))
        tx(ax, gx(205), yb - 70, "overlap", 22, HI, a * o, w="semibold")
    lbl(ax, 540, 790, "variants  ×  genes", a * ease(seg(lt, 3.0, 3.4)), WHITE, 26, ec=LN)

COLS = [("chr1", "chrom", MUTED), ("100", "start", HI), ("200", "end", RO), ("geneA", "name", GE)]
def s3(ax, t, lt, a, v):   # BED columns
    xs = [190, 420, 640, 880]
    for k, ((val, nm, c), x) in enumerate(zip(COLS, xs)):
        q = pop(lt, 0.2 + 0.45 * k)
        if q <= 0: continue
        card(ax, x - 105, 1180, 210, 120, a, ec=c, fc=CARDC, z=9, lw=3)
        tx(ax, x, 1240, val, 40 * min(q, 1.06), WHITE, a, fam=MONO, z=10)
        tx(ax, x, 1130, nm, 24, c, a, w="semibold", z=10)
    tx(ax, 540, 1000, "one line per feature  ·  tab-separated", 23, MUTED, a * ease(seg(lt, 2.4, 2.8)), w="semibold")
    lbl(ax, 540, 860, "file: genes.bed", a * ease(seg(lt, 3.0, 3.4)), GEL, 24, ec=GE)

def filecard(ax, x, y, w, title, rows, al, col, z=9):
    h = 70 + 50 * len(rows)
    card(ax, x, y - h, w, h, al, ec=col, fc=TERM, z=z, lw=2.5)
    tx(ax, x + 24, y - 34, title, 21, col, al, w="semibold", ha="left", z=z + 1, fam=MONO)
    for i, r in enumerate(rows):
        tx(ax, x + 24, y - 84 - 50 * i, r, 20, WHITE, al, w="normal", ha="left", z=z + 1, fam=MONO)

def s4(ax, t, lt, a, v):   # the two toy files + track
    q1 = ease(seg(lt, 0.1, 0.5)); q2 = ease(seg(lt, 1.6, 2.0))
    filecard(ax, 40, 1480, 490, "genes.bed", ["chr1 100 200 geneA", "chr1 300 450 geneB", "chr1 600 700 geneC"], a * q1, GE)
    filecard(ax, 550, 1480, 490, "variants.bed", ["chr1 150 151 var1", "chr1 200 201 var2", "chr1 310 311 var3", "chr1 449 450 var4", "chr1 520 521 var5"], a * q2, VA)
    track(ax, 880, a * ease(seg(lt, 0.3, 0.7)))
    for k, g in enumerate(GENES): genebox(ax, g, 880, a * ease(seg(lt, 0.6 + 0.25 * k, 1.0 + 0.25 * k)))
    for k, vv in enumerate(VARS): varmark(ax, vv, 880, a * ease(seg(lt, 2.0 + 0.2 * k, 2.4 + 0.2 * k)), below=False)

C1 = "$ bedtools intersect -a variants.bed -b genes.bed"
C2a = "$ bedtools intersect -a variants.bed \\"
C2b = "    -b genes.bed -wa -wb"
def s5(ax, t, lt, a, v):   # default output, then -wa -wb
    d = v.T[6] - v.T[5]
    term(ax, 30, 760, 1020, 720, a, "bedtools v2.31.1")
    typed(ax, 58, 1360, C1, len(C1) * seg(lt, 0.2, 1.6), a, size=21)
    for i, r in enumerate(OUT_DEF):
        tx(ax, 58, 1310 - 44 * i, r, 21, VAL, a * ease(seg(lt, 2.0 + 0.3 * i, 2.3 + 0.3 * i)), w="normal", ha="left", z=12, fam=MONO)
    lbl(ax, 780, 1180, "shared part only", a * ease(seg(lt, 3.4, 3.8)) * (1 - ease(seg(lt, d - 0.3, d))), HIL, 21)
    typed(ax, 58, 1100, C2a, len(C2a) * seg(lt, d + 1.0, d + 2.0), a, size=21)
    typed(ax, 58, 1056, C2b, len(C2b) * seg(lt, d + 2.0, d + 2.6), a, size=21)
    for i, r in enumerate(OUT_WAWB):
        u = ease(seg(lt, d + 3.0 + 0.3 * i, d + 3.3 + 0.3 * i))
        if u <= 0: continue
        A_, B_ = r.split("  ")
        tx(ax, 58, 1000 - 44 * i, A_, 21, VAL, a * u, w="normal", ha="left", z=12, fam=MONO)
        tx(ax, 58 + len(A_ + "  ") * 21 * 0.602 * 100 / 72, 1000 - 44 * i, B_, 21, GEL, a * u, w="normal", ha="left", z=12, fam=MONO)
    tx(ax, 1020, 820, "A entry   +   B entry", 20, MUTED, a * ease(seg(lt, d + 4.4, d + 4.8)), w="semibold", ha="right", z=12)

def s7(ax, t, lt, a, v):   # which gene each hit
    y = 1150
    track(ax, y, a)
    for g in GENES: genebox(ax, g, y, a)
    for k, vv in enumerate(VARS):
        hit = vv[3] in ("var1", "var3", "var4")
        u = ease(seg(lt, [0.3, 99, 1.5, 2.4, 99][k], [0.7, 100, 1.9, 2.8, 100][k]))
        col = mixc(VA, HI, u) if hit else VA
        varmark(ax, vv, y, a * (1 if hit else 0.35), col, name=True, below=False)
    for k, (vn, gn) in enumerate(hits):
        u = ease(seg(lt, [0.6, 1.8, 2.7][k], [1.0, 2.2, 3.1][k]))
        lbl(ax, 540, 960 - 90 * k, f"{vn}  →  {gn}", a * u, HIL, 26)
    z = ease(seg(lt, 3.6, 4.1))
    if z > 0:
        x = gx(449.5)
        ring(ax, x, y, 60, GE, a * z, lw=3, ls="--")
        lbl(ax, 540, 680, "449–450: geneB's last base", a * z, GEL, 22, ec=GE)

C3 = "$ bedtools intersect -a variants.bed -b genes.bed -v"
def s8(ax, t, lt, a, v):   # -v
    term(ax, 30, 1120, 1020, 330, a, "only A entries with NO overlap")
    typed(ax, 58, 1330, C3, len(C3) * seg(lt, 0.1, 1.3), a, size=20)
    for i, r in enumerate(OUT_V):
        tx(ax, 58, 1270 - 46 * i, r, 22, ROL, a * ease(seg(lt, 1.6 + 0.3 * i, 1.9 + 0.3 * i)), w="normal", ha="left", z=12, fam=MONO)
    y = 880; track(ax, y, a)
    for g in GENES: genebox(ax, g, y, a * 0.6)
    for vv in VARS:
        miss = vv[3] in ("var2", "var5")
        u = ease(seg(lt, 2.0, 2.5))
        varmark(ax, vv, y, a * (1 if miss else 0.3), mixc(VA, RO, u) if miss else VA)
    lbl(ax, 540, 700, "like grep -v, for genomes", a * ease(seg(lt, 3.0, 3.4)), ROL, 22, ec=RO)

C4 = "$ bedtools intersect -a genes.bed -b variants.bed -c"
def s9(ax, t, lt, a, v):   # -c counts
    term(ax, 30, 1080, 1020, 380, a, "count B hits per A entry")
    typed(ax, 58, 1340, C4, len(C4) * seg(lt, 0.1, 1.3), a, size=20)
    for i, r in enumerate(OUT_C):
        tx(ax, 58, 1280 - 46 * i, r, 22, GEL, a * ease(seg(lt, 1.6 + 0.3 * i, 1.9 + 0.3 * i)), w="normal", ha="left", z=12, fam=MONO)
    for k, (g, n) in enumerate(zip(GENES, [1, 2, 0])):
        u = ease(seg(lt, 2.4 + 0.4 * k, 2.9 + 0.4 * k))
        if u <= 0: continue
        y = 960 - 100 * k
        tx(ax, 120, y, g[3], 26, GE, a * u, ha="left", fam=MONO)
        if n: ax.add_patch(FancyBboxPatch((330, y - 22), 260 * n * u, 44, boxstyle="round,pad=0,rounding_size=10", fc=to_rgba(HI, 0.5 * a), ec=to_rgba(HI, a), lw=2, zorder=10))
        tx(ax, 350 + 260 * n * u + 20, y, str(n), 30, WHITE, a * u, ha="left")

def setup(ax, t, lt, a, v):   # zoom on geneA end vs var2
    q = ease(seg(lt, 0.2, 0.6))
    p0, p1 = 180, 210
    zx = lambda p: 120 + 840 * (p - p0) / (p1 - p0)
    ax.plot([zx(p0), zx(p1)], [1000, 1000], color=to_rgba(MUTED, 0.7 * a * q), lw=2, zorder=9)
    for p in (180, 190, 200, 210):
        ax.plot([zx(p)] * 2, [990, 1010], color=to_rgba(MUTED, a * q), lw=2, zorder=9)
        tx(ax, zx(p), 960, str(p), 22, MUTED, a * q, w="normal", fam=MONO)
    u = ease(seg(lt, 0.8, 1.3))
    if u > 0:
        ax.add_patch(FancyBboxPatch((zx(p0) - 10, 1150), zx(200) - zx(p0) + 10, 70, boxstyle="round,pad=0,rounding_size=10", fc=to_rgba(GE, 0.35 * a * u), ec=to_rgba(GE, a * u), lw=3, zorder=10))
        tx(ax, (zx(p0) + zx(200)) / 2, 1185, "geneA  100 → 200", 24, WHITE, a * u, fam=MONO, z=11)
    w2 = ease(seg(lt, 1.8, 2.3))
    if w2 > 0:
        ax.add_patch(FancyBboxPatch((zx(200), 1150), zx(201) - zx(200), 70, boxstyle="round,pad=0,rounding_size=4", fc=to_rgba(VA, 0.6 * a * w2), ec=to_rgba(VA, a * w2), lw=3, zorder=10))
        tx(ax, zx(201) + 20, 1260, "var2  200 → 201", 24, VAL, a * w2, fam=MONO, ha="left", z=11)
    tx(ax, 540, 820, "inside, or not?", 40, WHITE, a * ease(seg(lt, 3.0, 3.4)))

HOOK = dict(kicker="BED COORDINATES", q="Gene: 100–200\nVariant: 200–201\nInside the gene?",
            cover_q="Gene 100–200.\nVariant 200–201.\nInside?",
            upto=1, reveal=11, pause=0.9, short="Inside the gene, or not?  Answer coming",
            answer="Not inside.\nBED end is excluded:\ngene = bases 100–199")

def V():
    sc = [(s2, 2, 2), (s3, 3, 3), (s4, 4, 4), (s5, 5, 6), (s7, 7, 7), (s8, 8, 8), (s9, 9, 9), (setup, 10, 10)]
    hd = [(2, 2, "TOOL / PIPELINE", "Finding overlaps"), (3, 3, "THE FORMAT", "A BED line"), (4, 4, "OUR TOY FILES", "3 genes, 5 variants"),
          (5, 5, "COMMAND 1", "Default output"), (6, 6, "COMMAND 2", "-wa  -wb"), (7, 7, "READ THE RESULT", "Which gene?"),
          (8, 8, "COMMAND 3", "-v  (no overlap)"), (9, 9, "COMMAND 4", "-c  (count)"), (10, 10, "SO...", "Back to the question")]
    return Video("v_bt", "TOOL / PIPELINE", HI, sc, hd, gap=0.15, outro=2.0, hook=HOOK)

if __name__ == "__main__":
    V().main(sys.argv, seed=1)

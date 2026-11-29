import sys as _s, os as _o; _s.path.insert(0, _o.path.join(_o.path.dirname(_o.path.abspath(__file__)), ".."))
_s.path.insert(0, _o.path.dirname(_o.path.abspath(__file__)))
from eng import *
import eng
from collections import defaultdict

# ---------- own theme: deep teal-black "circuit board", cyan nodes, orange arrows, lime path ----------
eng.BG = "#04161A"; eng.BGCMAP = LSC.from_list("g", [eng.BG, "#0E3B3F"]); eng.TEAL = "#5EEAD4"; eng.MUTED = "#9CC2C0"
BG = eng.BG; MUTED = eng.MUTED
CY = "#67E8F9"; CYL = "#CFFAFE"; OR = "#FDBA74"; ORL = "#FFEDD5"; LI = "#BEF264"; LIL = "#ECFCCB"; PK = "#F9A8D4"; RD = "#FB7185"
CARDC = "#0A2A2F"; LN = "#1F5257"; TERM = "#061F23"
NB = {"A": "#5EEAD4", "C": "#FDBA74", "G": "#C4B5FD", "T": "#F9A8D4"}

# ---------------- toy example, computed and checked in code ----------------
def kmers(s, k): return [s[i:i + k] for i in range(len(s) - k + 1)]
def all_euler(edges):
    res = set(); nodes = set(e[:-1] for e in edges) | set(e[1:] for e in edges)
    def dfs(node, used, path):
        if len(path) == len(edges): res.add(path[0][:-1] + "".join(e[-1] for e in path)); return
        for i, e in enumerate(edges):
            if not used[i] and e[:-1] == node:
                used[i] = True; dfs(e[1:], used, path + [e]); used[i] = False
    for n in nodes: dfs(n, [False] * len(edges), [])
    return res

GENOME = "CCGTAATGCCT"; K = 3
READS = ["CCGTA", "TAATG", "TGCCT"]
assert all(r in GENOME for r in READS) and READS[0] + READS[1][2:] + READS[2][2:] == GENOME
KM = [km for r in READS for km in kmers(r, K)]
assert all(len(kmers(r, K)) == len(r) - K + 1 == 3 for r in READS)
assert len(KM) == 9 and len(set(KM)) == 9
assert all_euler(KM) == {GENOME}                      # unique Eulerian path spells the genome
PATHN = kmers(GENOME, 2)                                  # node sequence along the path
assert PATHN == ["CC", "CG", "GT", "TA", "AA", "AT", "TG", "GC", "CC", "CT"]
# going CC -> CT first leaves 8 arrows unused (stuck)
assert sum(1 for e in KM if e[:-1] == "CC") == 2

# repeats example (Rhodes CS342 slides / Compeau et al. 2011 genome ATGGCGTGCA)
RK = ["ATG", "TGG", "TGC", "GTG", "GGC", "GCA", "GCG", "CGT"]
assert all_euler(RK) == {"ATGGCGTGCA", "ATGCGTGGCA"}
R1 = kmers("ATGGCGTGCA", 2); R2 = kmers("ATGCGTGGCA", 2)

# ---------------- layout ----------------
GCX, GCY, RX, RY = 600, 1150, 290, 225
RING = ["CC", "CG", "GT", "TA", "AA", "AT", "TG", "GC"]
POS = {}
for k, n in enumerate(RING):
    ang = np.pi - k * 2 * np.pi / 8              # CC at left, then clockwise over the top
    POS[n] = (GCX + RX * np.cos(ang), GCY + RY * np.sin(ang))
POS["CT"] = (POS["CC"][0] - 20, POS["CC"][1] - 210)
NR = 46

def node(ax, x, y, lab, al, col=CY, s=NR, z=12, glow=0):
    if al <= 0.01: return
    if glow > 0: ax.add_patch(Circle((x, y), s * 1.45, fc=to_rgba(col, 0.18 * glow * al), ec="none", zorder=z - 0.2))
    ax.add_patch(Circle((x, y), s, fc=to_rgba(TERM, al), ec=to_rgba(col, al), lw=3.5, zorder=z))
    tx(ax, x, y, lab, s * 0.62, col, al, z=z + 1, fam=MONO)

def edge(ax, p, q, al, col=OR, u=1.0, lw=4, z=10, r0=NR, r1=NR, head=True, lab=None, labcol=None):
    if al <= 0.01 or u <= 0: return
    p = np.array(p, float); q = np.array(q, float); d = q - p; L = np.hypot(*d); e = d / L
    a = p + e * (r0 + 4); b = q - e * (r1 + 8); bb = a + (b - a) * u
    if head and u > 0.98: arrow(ax, *a, *b, col, al, lw=lw, z=z)
    else: ax.plot([a[0], bb[0]], [a[1], bb[1]], color=to_rgba(col, al), lw=lw, solid_capstyle="round", zorder=z)
    if lab and u > 0.98:
        m = (a + b) / 2; nrm = np.array([-e[1], e[0]])
        if nrm[1] < 0: nrm = -nrm
        tx(ax, *(m + nrm * 0), lab, 17, labcol or col, al, z=z + 2, fam=MONO)

def tile(ax, x, y, b, al, s=62, z=10, dim=1.0):
    if al <= 0.01: return
    c = NB[b]
    ax.add_patch(FancyBboxPatch((x - s / 2 + 3, y - s / 2 + 3), s - 6, s - 6, boxstyle="round,pad=0,rounding_size=10",
                                fc=to_rgba(c, 0.16 * al * dim), ec=to_rgba(c, al * dim), lw=2.5, zorder=z))
    tx(ax, x, y, b, s * 0.45, c, al * dim, z=z + 1, fam=MONO)

def word(ax, cx, y, s, al, sz=62, z=10, dim=1.0):
    x0 = cx - (len(s) - 1) * sz / 2
    for k, b in enumerate(s): tile(ax, x0 + k * sz, y, b, al, s=sz, z=z, dim=dim)

def lbl(ax, x, y, s, al, col=WHITE, size=22, z=14, ec=CY):
    if al <= 0.01: return
    w = wpx(s, size) * 1.08 + 56
    pill(ax, x, y, w, size * 2.3, CARDC, al, ec=ec, lw=2, z=z)
    tx(ax, x, y, s, size, col, al, z=z + 1)

# ---------------- scenes ----------------
def s0(ax, t, lt, a, v):
    # a long DNA strip shatters into three overlapping reads
    q = ease(seg(lt, 0.1, 0.7)); br = ease(seg(lt, 1.6, 3.0)); sz = 72
    x0 = 540 - (len(GENOME) - 1) * sz / 2
    for k, b in enumerate(GENOME):
        tile(ax, x0 + k * sz, 1300, b, a * q * (1 - br), s=sz)
    tx(ax, 540, 1400, "genome", 22, MUTED, a * q * (1 - br), w="semibold")
    offs = [(-250, 1230, -7), (180, 1060, 6), (-120, 900, -4)]
    for r, (dx, y, rot) in zip(READS, offs):
        st = GENOME.index(r)
        for k, b in enumerate(r):
            xs = x0 + (st + k) * sz; ys = 1300
            xe = 540 + dx + (k - 2) * 66 + 18 * np.sin(lt * 1.3 + st); ye = y + rot * (k - 2) + 10 * np.sin(lt * 1.1 + st)
            tile(ax, xs + (xe - xs) * br, ys + (ye - ys) * br, b, a * br, s=sz - 6 * br)
    e = ease(seg(lt, 4.2, 4.8))
    lbl(ax, 540, 770, "millions of short reads  →  one genome?", a * e, ORL, 22, ec=OR)

def s1(ax, t, lt, a, v):
    q = ease(seg(lt, 0.1, 0.6))
    for k, (nm, t0) in enumerate([("Velvet", 0.6), ("ABySS", 1.1)]):
        e = ease(seg(lt, t0, t0 + 0.4)); x = 360 + k * 360
        card(ax, x - 150, 1210, 300, 120, a * e, ec=CY, fc=CARDC, z=8, lw=2.5)
        tx(ax, x, 1270, nm, 36, CYL, a * e, z=9)
        tx(ax, x, 1360, "assembler", 18, MUTED, a * e, w="semibold")
    # little de Bruijn icon
    e = ease(seg(lt, 2.0, 2.6))
    pts = [(380, 1020), (540, 1080), (700, 1020), (540, 960)]
    for i in range(4): edge(ax, pts[i], pts[(i + 1) % 4], a * e, OR, lw=3, r0=24, r1=24)
    for p in pts: node(ax, *p, "", a * e, s=24)
    tx(ax, 540, 870, "de Bruijn graph", 34, WHITE, a * e)
    lbl(ax, 540, 780, "Compeau, Pevzner & Tesler · Nat. Biotechnol. 2011", a * ease(seg(lt, 2.6, 3.1)), CYL, 19, ec=LN)

def s_kmer(ax, t, lt, a, v):
    T = v.T; at = lambda i: t - T[i]
    sz = 66
    # read 1 with sliding window
    q = ease(seg(at(2), 0.0, 0.5))
    word(ax, 540, 1400, READS[0], a * q, sz)
    tx(ax, 300, 1400, "read 1", 20, MUTED, a * q, w="semibold", ha="right")
    sl = seg(at(2), 1.6, 5.4) * 3
    j = int(min(2, np.floor(sl))); fr = sl - np.floor(sl)
    if at(2) > 1.4 and at(2) < 6.4:
        x0 = 540 - 2 * sz + j * sz - sz / 2 - 6
        ax.add_patch(FancyBboxPatch((x0, 1400 - sz / 2 - 8), 3 * sz + 12, sz + 16, boxstyle="round,pad=0,rounding_size=14", fc="none", ec=to_rgba(LI, a), lw=4, zorder=13))
        tx(ax, x0 + 1.5 * sz + 6, 1470, "k = 3", 22, LI, a, z=14)
    # k-mers of all reads
    for ri, r in enumerate(READS):
        for kk, km in enumerate(kmers(r, K)):
            idx = ri * 3 + kk
            if ri == 0: e = ease(seg(at(2), 1.9 + kk * 1.25, 2.4 + kk * 1.25))
            else: e = ease(seg(at(3), 0.2 + (ri - 1) * 0.7 + kk * 0.18, 0.6 + (ri - 1) * 0.7 + kk * 0.18))
            x = 210 + kk * 330; y = 1230 - ri * 120
            word(ax, x, y, km, a * e, 44)
        e = ease(seg(at(3) if ri else at(2), 0.2 + (ri - 1) * 0.7 if ri else 1.9, 0.6 + (ri - 1) * 0.7 if ri else 2.3))
        tx(ax, 60, 1230 - ri * 120, f"r{ri + 1}", 20, MUTED, a * e, w="semibold", ha="left")
    e = ease(seg(at(3), 0.4, 0.9))
    lbl(ax, 540, 850, "5 − 3 + 1 = 3 k-mers per read", a * e, LIL, 23, ec=LI)

def graph(ax, t, lt, a, v):
    T = v.T; at = lambda i: t - T[i]
    # ---- line 4-5: one k-mer becomes an arrow ----
    p45 = win(t, T[4] - 0.3, T[6] + 0.4, 0.35)
    if p45 > 0:
        e = ease(seg(at(4), 0.2, 0.7)); sp = ease(seg(at(4), 1.2, 2.6))
        word(ax, 540, 1350, "CCG", a * p45 * e * (1 - 0.6 * sp), 70)
        # prefix / suffix brackets
        hb = ease(seg(at(4), 0.9, 1.4))
        ax.plot([540 - 70 - 30, 540 + 30], [1300, 1300], color=to_rgba(CY, a * p45 * hb), lw=4, zorder=12)
        ax.plot([540 - 30, 540 + 70 + 30], [1405, 1405], color=to_rgba(CY, a * p45 * hb), lw=4, zorder=12)
        tx(ax, 505, 1270, "prefix", 18, CY, a * p45 * hb, w="semibold"); tx(ax, 575, 1435, "suffix", 18, CY, a * p45 * hb, w="semibold")
        A_ = (300, 1130); B_ = (780, 1130)
        node(ax, *A_, "CC", a * p45 * sp, s=60); node(ax, *B_, "CG", a * p45 * sp, s=60)
        edge(ax, A_, B_, a * p45, OR, u=sp, lw=6, r0=60, r1=60)
        tx(ax, 540, 1180, "CCG", 30, OR, a * p45 * ease(seg(at(4), 2.4, 2.9)), fam=MONO)
        e5 = ease(seg(at(5), 0.2, 0.7))
        lbl(ax, 540, 960, "k-mer = arrow · (k−1)-mers = nodes", a * p45 * e5, ORL, 22, ec=OR)
    # ---- line 6 onward: the full graph ----
    g = ease(seg(at(6), 0.0, 0.6)) if t >= T[6] - 0.5 else 0
    if g <= 0: return
    a2 = a * g
    order = list(range(9))
    walked = 0; walkfrac = 0
    if t >= T[9]:
        wp = seg(at(9), 0.3, 4.3) * 9; walked = int(min(9, np.floor(wp))); walkfrac = wp - np.floor(wp) if walked < 9 else 0
    # edges
    for i in range(9):
        p, q = POS[PATHN[i]], POS[PATHN[i + 1]]
        ei = ease(seg(at(6), 0.3 + 0.12 * i, 0.7 + 0.12 * i))
        col = OR
        if i < walked: col = LI
        pulse = 0
        if T[7] <= t < T[8]: pulse = 0.5 + 0.5 * np.sin(at(7) * 5 + i * 0.7)
        edge(ax, p, q, a2 * ei, col, lw=4 + 2 * pulse, lab=KM[GENOME.index(PATHN[i] + PATHN[i + 1][-1])] if False else None)
        if i == walked and t >= T[9] and walked < 9:
            edge(ax, p, q, a2, LI, u=ease(walkfrac), lw=7, head=False, z=11)
    # nodes
    for n, (x, y) in POS.items():
        k = (RING + ["CT"]).index(n); e = ease(seg(at(6), 0.05 * k, 0.05 * k + 0.4))
        visited = t >= T[9] and n in PATHN[:walked + 1]
        node(ax, x, y, n, a2 * e, LI if visited else CY, glow=1 if visited else 0)
    # line 7: counter
    if t >= T[7]:
        c7 = win(t, T[7], T[10] - 0.1, 0.35)
        used = walked if t >= T[9] else 0
        lbl(ax, 540, 715, f"arrows used: {used} / 9" + ("  ·  original sequence" if used == 9 else ""), a * c7, LIL if used == 9 else WHITE, 24, ec=LI if used == 9 else LN)
    # line 8: the fork at CC
    f8 = win(t, T[8] - 0.1, T[9] - 0.05, 0.3)
    if f8 > 0:
        cx_, cy_ = POS["CC"]
        ring(ax, cx_, cy_, NR + 16, OR, a * f8, lw=4, z=13)
        e = ease(seg(at(8), 0.6, 1.4))
        edge(ax, POS["CC"], POS["CT"], a * f8, RD, u=e, lw=8, head=False, z=11)
        e2 = ease(seg(at(8), 1.4, 1.8))
        x, y = POS["CT"]
        lbl(ax, x + 20, y - 80, "stuck! 8 unused", a * f8 * e2, RD, 20, ec=RD)
        e3 = ease(seg(at(8), 1.9, 2.4))
        lbl(ax, GCX, GCY, "loop first ↻", a * f8 * e3, LIL, 22, ec=LI)
    # line 9: spelled sequence
    if t >= T[9]:
        e = win(t, T[9], T[10] - 0.1, 0.35)
        spelled = GENOME[:2 + walked]
        sz = 66; x0 = 540 - (len(GENOME) - 1) * sz / 2
        for k, b in enumerate(spelled): tile(ax, x0 + k * sz, 800, b, a * e * ease(seg(at(9), 0.2, 0.6)), s=sz, z=14)

def s_compare(ax, t, lt, a, v):
    T = v.T; at = lambda i: t - T[i]
    rows = [(1300, "Overlap graph", "visit every read once", "Hamiltonian path", "no efficient algorithm known", RD, 0.2),
            (1020, "de Bruijn graph", "use every arrow once", "Eulerian path", "efficient", LI, 2.6)]
    for k, (y, h, s1_, p, c, col, t0) in enumerate(rows):
        e = ease(seg(at(10), t0, t0 + 0.5))
        card(ax, 90, y - 120, 900, 240, a * e, ec=col, fc=CARDC, z=8, lw=2.5)
        tx(ax, 130, y + 70, h, 30, WHITE, a * e, ha="left", z=10)
        tx(ax, 130, y + 20, s1_, 21, MUTED, a * e, w="semibold", ha="left", z=10)
        tx(ax, 130, y - 40, p, 26, col, a * e, ha="left", z=10)
        tx(ax, 130, y - 85, c, 20, col, a * e, w="semibold", ha="left", z=10)
        # mini icon
        ix = 860; iy = y
        pts = [(ix - 50, iy + 30), (ix + 40, iy + 50), (ix + 50, iy - 30), (ix - 40, iy - 50)]
        for i in range(4): edge(ax, pts[i], pts[(i + 1) % 4], a * e, col, lw=2.5, r0=12, r1=12)
        for pp in pts: ax.add_patch(Circle(pp, 12, fc=to_rgba(col, a * e), zorder=10))
    if t >= T[11]:
        e = ease(seg(at(11), 0.3, 0.8))
        ring(ax, 540, 1020, 0, LI, 0)
        lbl(ax, 540, 790, "fast, even with billions of nodes", a * e, LIL, 24, ec=LI)

RPOS = {"AT": (170, 1150), "TG": (360, 1150), "GG": (560, 1300), "GC": (720, 1150), "CG": (560, 1000), "GT": (440, 1000), "CA": (910, 1150)}
RPOS["GT"] = (400, 980); RPOS["CG"] = (620, 980); RPOS["GG"] = (540, 1320)
def s_repeat(ax, t, lt, a, v):
    q = ease(seg(lt, 0.1, 0.6))
    es = set(RK)
    for km in RK:
        edge(ax, RPOS[km[:2]], RPOS[km[1:]], a * q, OR, lw=3.5, r0=40, r1=40)
    # alternate two walks
    cyc = (lt - 2.0) % 6.0 if lt > 2.0 else -1
    which = 0 if cyc < 3.0 else 1
    path = R1 if which == 0 else R2; col = LI if which == 0 else PK
    if lt > 2.0:
        u = seg(cyc - 3.0 * which, 0.1, 2.6) * 8
        for i in range(8):
            w = np.clip(u - i, 0, 1)
            if w <= 0: break
            edge(ax, RPOS[path[i]], RPOS[path[i + 1]], a, col, u=w, lw=7, head=w > 0.98, r0=40, r1=40, z=11)
    for n, p in RPOS.items(): node(ax, *p, n, a * q, s=40)
    e1 = ease(seg(lt, 2.0, 2.5)); e2 = ease(seg(lt, 5.0, 5.5))
    tx(ax, 540, 860, "ATGGCGTGCA", 38, LI, a * e1, fam=MONO)
    tx(ax, 540, 790, "ATGCGTGGCA", 38, PK, a * e2, fam=MONO)
    lbl(ax, 540, 1430, "same 8 k-mers, two answers", a * ease(seg(lt, 0.6, 1.1)), ORL, 22, ec=OR)

def s_bulge(ax, t, lt, a, v):
    q = ease(seg(lt, 0.1, 0.6)); fade = ease(seg(lt, 2.6, 3.6))
    xs = [140, 340, 540, 740, 940]; y = 1150
    for i in range(4): edge(ax, (xs[i], y), (xs[i + 1], y), a * q, OR, lw=4, r0=36, r1=36)
    bt = (440, 1340)
    e = ease(seg(lt, 0.6, 1.2)) * (1 - fade)
    edge(ax, (xs[1], y), bt, a * e, RD, lw=4, r0=36, r1=36); edge(ax, bt, (xs[3], y), a * e, RD, lw=4, r0=36, r1=36)
    bt2 = (640, 1340); edge(ax, bt, bt2, a * e, RD, lw=4, r0=36, r1=36)
    ax.add_patch(Circle(bt, 36, fc=to_rgba(TERM, a * e), ec=to_rgba(RD, a * e), lw=3, zorder=12))
    ax.add_patch(Circle(bt2, 36, fc=to_rgba(TERM, a * e), ec=to_rgba(RD, a * e), lw=3, zorder=12))
    for x in xs: ax.add_patch(Circle((x, y), 36, fc=to_rgba(TERM, a * q), ec=to_rgba(CY, a * q), lw=3, zorder=12))
    lbl(ax, 540, 1460, "sequencing error → bulge", a * e, RD, 22, ec=RD)
    lbl(ax, 540, 960, "clean graph", a * fade, LIL, 24, ec=LI)

def V():
    sc = [(s0, 0, 0), (s1, 1, 1), (s_kmer, 2, 3), (graph, 4, 9), (s_compare, 10, 11), (s_repeat, 12, 12), (s_bulge, 13, 13)]
    hd = [(0, 0, "ALGORITHM", "Genome assembly"), (1, 1, "THE IDEA", "de Bruijn graphs"), (2, 3, "STEP 1", "Break reads into k-mers"),
          (4, 6, "STEP 2", "k-mers become arrows"), (7, 9, "STEP 3", "Walk every arrow once"),
          (10, 11, "WHY IT WORKS", "Euler beats Hamilton"), (12, 12, "REAL DATA", "Repeats"), (13, 13, "REAL DATA", "Errors")]
    return Video("v_dbg", "ALGORITHM", CY, sc, hd, gap=0.25, start=0.4, outro=2.6)

if __name__ == "__main__":
    V().main(sys.argv, seed=2)

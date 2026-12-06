import sys as _s, os as _o; _s.path.insert(0, _o.path.join(_o.path.dirname(_o.path.abspath(__file__)), ".."))
from eng import *
import eng

# ---------- own theme: warm charcoal, amber / cyan / rose / lime ----------
eng.BG = "#120D09"; eng.BGCMAP = LSC.from_list("g", [eng.BG, "#3A2510"]); eng.TEAL = "#FDBA74"; eng.MUTED = "#C9B8A6"; eng.GOLD = "#FBBF24"
BG = eng.BG; MUTED = eng.MUTED
AMB = "#F59E0B"; AML = "#FEF3C7"; CY = "#22D3EE"; RO = "#F472B6"; LI = "#A3E635"; CARDC = "#22180F"; LN = "#4A3520"
NB = {"A": CY, "C": AMB, "T": RO, "G": LI, "$": "#E7E5E4"}

# ---------------- toy example, computed and checked in code ----------------
TEXT = "ACATACA"; S = TEXT + "$"; N = len(S)
ROT = [S[i:] + S[:i] for i in range(N)]                       # rotation i (unsorted order)
SRT = sorted(ROT, key=lambda r: [("$" if c == "$" else "~" + c) for c in r])   # '$' smallest
assert SRT == sorted(ROT)                                      # '$' < 'A' in ASCII anyway
POS = [SRT.index(r) for r in ROT]                              # sorted row of rotation i
L = "".join(r[-1] for r in SRT); Fc = "".join(r[0] for r in SRT)
assert L == "ACT$CAAA" and Fc == "$AAAACCT"
def occ(c, r): return L[:r].count(c)                           # occurrences of c in L[0:r]
CNT = {c: sum(1 for x in S if x < c) for c in set(S)}          # C(c)
def LF(r): c = L[r]; return CNT[c] + occ(c, r)
# 2nd A in L is the 2nd A in F
A_L = [r for r in range(N) if L[r] == "A"]; A_F = [r for r in range(N) if Fc[r] == "A"]
assert A_L == [0, 5, 6, 7] and A_F == [1, 2, 3, 4] and LF(A_L[1]) == A_F[1] == 2
# inversion: start at the row starting with '$' (row 0); collect L, hop with LF
HOPS = [0]; rec = ""
r = 0
while L[r] != "$":
    rec = L[r] + rec; r = LF(r); HOPS.append(r)
assert rec == TEXT and len(HOPS) == 8
# backward search for P = "ACA"
P = "ACA"
def bsearch(p):
    lo, hi = CNT[p[-1]], CNT[p[-1]] + S.count(p[-1])          # half-open [lo, hi)
    rng = [(lo, hi)]
    for c in reversed(p[:-1]):
        lo, hi = CNT[c] + occ(c, lo), CNT[c] + occ(c, hi); rng.append((lo, hi))
    return rng
RNG = bsearch(P)
assert RNG == [(1, 5), (5, 7), (2, 4)]
assert [SRT[r][:3] for r in range(*RNG[-1])] == ["ACA", "ACA"]
assert sum(1 for i in range(len(TEXT) - 2) if TEXT[i:i + 3] == P) == 2
C_ROWS = [r for r in range(*RNG[0]) if L[r] == "C"]; assert C_ROWS == [1, 4]
A_ROWS2 = [r for r in range(*RNG[1]) if L[r] == "A"]; assert A_ROWS2 == [5, 6]

CS = 74; RH = 80; X0 = 540 - N * CS / 2; Y0 = 1420
def cx(j): return X0 + j * CS + CS / 2
def ry(r): return Y0 - r * RH

def tile(ax, x, y, b, al, s=64, z=10, hl=0.0, dim=0.0):
    if al <= 0.01: return
    c = NB[b]; k = 1 - 0.65 * dim
    ax.add_patch(FancyBboxPatch((x - s / 2 + 3, y - s / 2 + 3), s - 6, s - 6, boxstyle="round,pad=0,rounding_size=11",
                                fc=to_rgba(c, (0.16 + 0.5 * hl) * al * k), ec=to_rgba(c if hl < 0.5 else WHITE, al * k), lw=2.2 + 2 * hl, zorder=z))
    tx(ax, x, y, b, s * 0.46, WHITE if hl > 0.5 else c, al * k, z=z + 1, fam=MONO)

def lbl(ax, x, y, s, al, col=WHITE, size=22, z=14, ec=AMB):
    if al <= 0.01: return
    w = wpx(s, size) * 1.08 + 56
    pill(ax, x, y, w, size * 2.3, CARDC, al, ec=ec, lw=2, z=z); tx(ax, x, y, s, size, col, al, z=z + 1)

def strip(ax, x, y, s, al, s_=62, hl=None, z=12):
    for k, b in enumerate(s):
        tile(ax, x + (k - (len(s) - 1) / 2) * s_, y, b, al, s=s_ - 4, z=z, hl=(hl[k] if hl else 0))

# ---------------- scenes ----------------
def s0(ax, t, lt, a, v):
    q = ease(seg(lt, 0.1, 0.7))
    rr = np.random.default_rng(4); cols = [NB[c] for c in "ACGT"]
    x0, x1, y = 90, 990, 1150
    for k in range(60):
        xa = x0 + (x1 - x0) * k / 60
        ax.add_patch(Rectangle((xa, y - 16), (x1 - x0) / 60 - 2, 32, fc=to_rgba(cols[k * 7 % 4], 0.55 * a * q), ec="none", zorder=8))
    tx(ax, 540, y - 60, "reference genome", 22, MUTED, a * q, w="semibold")
    for k in range(14):
        t0 = 0.8 + 0.28 * k; u = eout(seg(lt, t0, t0 + 0.9))
        if u <= 0: continue
        tx_ = rr.uniform(x0 + 40, x1 - 120); sx = rr.uniform(100, 980); sy = rr.uniform(1300, 1380)
        xx_ = sx + (tx_ - sx) * u; yy_ = sy + (y + 40 + (k % 3) * 22 - sy) * u
        ax.add_patch(FancyBboxPatch((xx_, yy_ - 7), 80, 14, boxstyle="round,pad=0,rounding_size=7", fc=to_rgba(AML, 0.9 * a), ec="none", zorder=10))
    tx(ax, 540, 1430, "millions of short reads", 24, AML, a * ease(seg(lt, 0.6, 1.1)), w="semibold")
    e = ease(seg(lt, 2.8, 3.3))
    lbl(ax, 400, 960, "BWA", a * e, CY, 30, ec=CY); lbl(ax, 680, 960, "Bowtie", a * e, RO, 30, ec=RO)
    qm = pop(lt, 4.6)
    if qm > 0: tx(ax, 540, 830, "where does each read go?", 30 * qm, WHITE, a, z=12)

def s1(ax, t, lt, a, v):
    b = pop(lt, 0.15, 0.5)
    if b > 0: tx(ax, 540, 1250, "BWT", 150 * b, AMB, a, fam=MONO)
    e = ease(seg(lt, 0.8, 1.3))
    tx(ax, 540, 1085, "Burrows–Wheeler transform", 34, WHITE, a * e)
    lbl(ax, 540, 970, "also used in bzip2 compression", a * ease(seg(lt, 1.5, 2.0)), AML, 21, ec=LN)

def mat(ax, t, lt, a, v):
    T = v.T
    def at(i): return t - T[i]
    def ph(i): return t >= T[i]
    # ---- row positions ----
    show_all = ph(3)
    rows = []
    for i in range(N):
        if not show_all:
            al = 1.0 if i == 0 else 0.0
        else:
            al = 1.0 if i == 0 else ease(seg(at(3), 0.3 + 0.35 * (i - 1), 0.7 + 0.35 * (i - 1)))
        u = ease(seg(at(4), 0.4, 2.6)) if ph(4) else 0.0
        y = ry(i) + (ry(POS[i]) - ry(i)) * u
        rows.append((i, POS[i], y, al))
    sorted_done = ph(4) and at(4) > 2.6
    # ---- highlights ----
    lastcol = win(t, T[5] + 0.1, T[6] + 0.1, 0.3)
    rng_box = None; rng_al = 0
    if ph(8):
        k = 0 if not ph(9) else (1 if not ph(10) else 2)
        tl = at(8 + k)
        if k == 0: rng_box = RNG[0]; rng_al = ease(seg(tl, 3.3, 3.8))
        else:
            sw = ease(seg(tl, 2.3, 3.1)) if k == 1 else ease(seg(tl, 1.0, 1.8))
            a0, a1 = RNG[k - 1], RNG[k]
            rng_box = (a0[0] + (a1[0] - a0[0]) * sw, a0[1] + (a1[1] - a0[1]) * sw); rng_al = 1
    hop_r = None
    if ph(7) and not ph(8):
        hp = seg(at(7), 0.3, 3.3) * 7
        hop_r = HOPS[min(7, int(hp))]
    # ---- draw rows ----
    for (i, r, y, al) in rows:
        if al <= 0.01: continue
        s = ROT[i]
        for j, b in enumerate(s):
            hl = 0.0; dim = 0.0
            if j == N - 1 and sorted_done: hl = max(hl, lastcol)
            if ph(6) and not ph(7) and sorted_done:
                e = ease(seg(at(6), 2.6, 3.1))
                if (j == N - 1 and r == A_L[1]) or (j == 0 and r == A_F[1]): hl = max(hl, e)
            if hop_r is not None and r == hop_r and j in (0, N - 1): hl = 1.0
            if ph(8) and not ph(11):
                if rng_box is not None and not (rng_box[0] - 0.01 <= r < rng_box[1] - 0.01 + 0.02): dim = 0.7 * rng_al
                if ph(9) and not ph(10) and j == N - 1 and r in C_ROWS: hl = ease(seg(at(9), 0.5, 1.0)) * (1 - ease(seg(at(9), 3.0, 3.4)))
                if ph(10) and j == N - 1 and r in A_ROWS2: hl = ease(seg(at(10), 0.1, 0.5)) * (1 - ease(seg(at(10), 1.6, 2.0)))
                if ph(10) and j < 3 and r in range(*RNG[2]): hl = max(hl, ease(seg(at(10), 2.2, 2.7)))
            tile(ax, cx(j), y, b, a * al, s=CS - 4, hl=hl, dim=dim)
        # row number when sorted
    if sorted_done:
        for r in range(N): tx(ax, X0 - 26, ry(r), str(r), 18, MUTED, a * 0.7, fam=MONO, w="normal")
    # $ pop on line 2
    if ph(2) and not ph(3):
        pass
    # column labels
    if sorted_done and ph(5):
        e = ease(seg(at(5), 0.2, 0.6))
        tx(ax, cx(0), Y0 + 62, "first", 19, MUTED, a * e, w="semibold"); tx(ax, cx(N - 1), Y0 + 62, "last", 19, AMB, a * e, w="semibold")
    # ---- bottom panel ----
    BY = 765
    if ph(2) and not ph(3):
        pass
    if ph(4) and not ph(5):
        e = ease(seg(at(4), 0.2, 0.6)); lbl(ax, 540, BY, "$  <  A  <  C  <  G  <  T", a * e, AML, 26)
    if ph(5) and not ph(6):
        e = ease(seg(at(5), 1.0, 1.5)); tx(ax, 255, BY, "BWT =", 30, AMB, a * e, ha="left")
        strip(ax, 640, BY, L, a * e, s_=56)
    if ph(6) and not ph(7):
        e = ease(seg(at(6), 0.3, 0.8))
        # occurrence numbers of A in first and last column
        for k, r in enumerate(A_F): tx(ax, cx(0) - 44, ry(r) - 22, str(k + 1), 17, CY, a * e, fam=MONO)
        for k, r in enumerate(A_L): tx(ax, cx(N - 1) + 46, ry(r) - 22, str(k + 1), 17, CY, a * e, fam=MONO)
        e2 = ease(seg(at(6), 2.6, 3.1))
        arrow(ax, cx(N - 1) - 30, ry(A_L[1]) + 18, cx(0) + 32, ry(A_F[1]) - 18, WHITE, a * e2, lw=3.5, z=30)
        lbl(ax, 540, BY, "2nd A in last column  =  2nd A in first column", a * ease(seg(at(6), 3.0, 3.5)), AML, 21, ec=CY)
    if ph(7) and not ph(8):
        hp = seg(at(7), 0.3, 3.3) * 7; n = min(7, int(hp))
        s_ = rec[len(rec) - n:] if n > 0 else ""
        tx(ax, 200, BY, "text:", 26, MUTED, a, ha="left")
        for k, b in enumerate(s_):
            tile(ax, 880 - (len(s_) - 1 - k) * 66, BY, b, a, s=60, hl=1.0 if k == 0 and n < 7 else 0.0)
        if n >= 7: lbl(ax, 540, BY - 85, "ACATACA is back", a * ease(seg(at(7), 3.4, 3.8)), AML, 22, ec=LI)
    if ph(8) and not ph(11):
        k = 0 if not ph(9) else (1 if not ph(10) else 2)
        e = ease(seg(at(8), 1.0, 1.5))
        tx(ax, 200, BY, "find", 26, MUTED, a * e, ha="left")
        idx = 2 - k
        for m, b in enumerate(P):
            done = m > idx; cur = m == idx
            tile(ax, 400 + m * 70, BY, b, a * e, s=62, hl=1.0 if cur else 0.0, dim=0.0 if (cur or done) else 0.5)
        cnt = RNG[k][1] - RNG[k][0]
        if rng_box is not None and rng_al > 0:
            pre = ease(seg(at(8 + k), 3.3 if k == 0 else 3.0 if k == 1 else 1.8, 3.8 if k == 0 else 3.4 if k == 1 else 2.2))
            lbl(ax, 790, BY, f"{cnt} rows", a * pre, AML, 26, ec=AMB if k < 2 else LI)
            yb0 = ry(rng_box[0]) + RH / 2; yb1 = ry(rng_box[1] - 1) - RH / 2
            ax.add_patch(FancyBboxPatch((X0 - 10, yb1 + 2), N * CS + 20, yb0 - yb1 - 4, boxstyle="round,pad=0,rounding_size=14",
                                        fc="none", ec=to_rgba(AMB if k < 2 else LI, a * rng_al), lw=3.5, zorder=25))
        if k == 2:
            lbl(ax, 540, BY - 90, "ACA occurs 2 times", a * ease(seg(at(10), 2.7, 3.2)), WHITE, 26, ec=LI)
    # text strip on line 2
    if ph(2) and not ph(3):
        pass

def s2pre(ax, t, lt, a, v):
    # line 2 only: the toy genome and the $
    q = ease(seg(lt, 0.2, 0.8)); d = pop(lt, 3.0)
    for k, b in enumerate(TEXT): tile(ax, cx(k), ry(0), b, a * q, s=CS - 4)
    if d > 0: tile(ax, cx(7), ry(0), "$", a, s=(CS - 4) * d, hl=1 - ease(seg(lt, 3.4, 4.4)))
    lbl(ax, 540, 1180, "toy genome  +  end marker $", a * ease(seg(lt, 3.4, 3.9)), AML, 23)

def s11(ax, t, lt, a, v):
    q = ease(seg(lt, 0.1, 0.6))
    card(ax, 120, 1060, 840, 360, a * q, ec=RO, fc=CARDC, lw=2.5)
    tx(ax, 540, 1365, "Bowtie", 40, RO, a * q)
    rows = [("index of", "human genome", 0.8), ("memory", "≈ 1.3 GB", 2.6), ("speed", "> 25 million reads / CPU hour", 3.8)]
    for k, (n, s, t0) in enumerate(rows):
        e = ease(seg(lt, t0, t0 + 0.4)); y = 1280 - k * 72
        tx(ax, 170, y, n, 22, MUTED, a * e, w="semibold", ha="left"); tx(ax, 910, y, s, 26, WHITE, a * e, ha="right")
    tx(ax, 540, 1005, "Langmead et al., Genome Biology, 2009", 19, MUTED, a * q, w="normal")
    lbl(ax, 540, 900, "BWT + counts = FM index", a * ease(seg(lt, 0.4, 0.9)), AML, 24)

def s12(ax, t, lt, a, v):
    q = ease(seg(lt, 0.1, 0.6))
    card(ax, 120, 1080, 840, 330, a * q, ec=CY, fc=CARDC, lw=2.5)
    tx(ax, 540, 1355, "BWA", 44, CY, a * q, fam=MONO)
    tx(ax, 540, 1270, "backward search on the BWT", 26, WHITE, a * ease(seg(lt, 0.6, 1.0)))
    tx(ax, 540, 1210, "aligns reads with mismatches and gaps", 22, MUTED, a * ease(seg(lt, 1.0, 1.4)), w="semibold")
    tx(ax, 540, 1130, "Li & Durbin, Bioinformatics, 2009", 19, MUTED, a * q, w="normal")
    b = pop(lt, 2.6)
    if b > 0:
        pill(ax, 540, 930, 380 * b, 84 * b, AMB, a, z=12); tx(ax, 540, 930, "Save for later", 28 * b, BG, a, z=13)

def V():
    sc = [(s0, 0, 0), (s1, 1, 1), (s2pre, 2, 2), (mat, 3, 10), (s11, 11, 11), (s12, 12, 12)]
    hd = [(0, 0, "THE PROBLEM", "Reads → genome, fast"), (1, 1, "ALGORITHM", "Burrows–Wheeler transform"),
          (2, 3, "STEP 1", "All rotations"), (4, 5, "STEP 2", "Sort, read last column"), (6, 7, "STEP 3", "It is reversible"),
          (8, 10, "STEP 4", "Backward search"), (11, 11, "IN PRACTICE", "The FM index"), (12, 12, "IN PRACTICE", "Read aligners")]
    return Video("v_bwt", "ALGORITHM", AMB, sc, hd, gap=0.25, start=0.4, outro=2.6)

if __name__ == "__main__":
    V().main(sys.argv, seed=2)

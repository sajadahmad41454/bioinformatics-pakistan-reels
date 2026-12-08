import sys as _s, os as _o; _s.path.insert(0, _o.path.join(_o.path.dirname(_o.path.abspath(__file__)), ".."))
from eng import *
import eng

# ---------- own theme: midnight indigo, mint + magenta + amber ("variant lab") ----------
eng.BG = "#0A0A1F"; eng.BGCMAP = LSC.from_list("g", [eng.BG, "#22184A"]); eng.TEAL = "#6EE7B7"; eng.MUTED = "#B4B0D6"
BG = eng.BG; MUTED = eng.MUTED
MI = "#34D399"; MIL = "#D1FAE5"; MG = "#E879F9"; MGL = "#FAE8FF"; AM = "#FCD34D"; AML = "#FEF3C7"; SK = "#93C5FD"
CARDC = "#16143A"; LN = "#3B3470"; TERM = "#07061A"
BASEC = {"A": "#F472B6", "C": AM, "G": MI, "T": SK}

# ---- real toy run (bcftools 1.19, bwa mem, computed in this run) ----
CMD = ["$ bcftools mpileup -a AD,DP -f ref.fa aln.bam \\", "  | bcftools call -mv -Ov -o calls.vcf"]
QCMD = ["$ bcftools query -f '%CHROM\\t%POS\\t%REF", "  \\t%ALT[\\t%GT\\t%AD]\\n' calls.vcf"]
QOUT = [("chr1", "300", "T", "C", "0/1", "26,20"), ("chr1", "650", "G", "A", "1/1", "0,44")]

def lbl(ax, x, y, s, al, col=WHITE, size=24, z=14, ec=MI):
    if al <= 0.01: return
    w = wpx(s, size) * 1.08 + 64
    pill(ax, x, y, w, size * 2.4, CARDC, al, ec=ec, lw=2, z=z)
    tx(ax, x, y, s, size, col, al, z=z + 1)

def term(ax, x, y, w, h, al, title="bash", z=8):
    if al <= 0.01: return
    card(ax, x, y, w, h, al, ec=MG, z=z, r=18, fc=TERM, lw=2.5)
    ax.add_patch(FancyBboxPatch((x, y + h - 56), w, 56, boxstyle="round,pad=0,rounding_size=18", fc=to_rgba("#1C1745", al), ec="none", zorder=z + 0.1))
    for j, c in enumerate(["#F87171", AM, MI]): ax.add_patch(Circle((x + 34 + j * 28, y + h - 28), 9, fc=to_rgba(c, al), zorder=z + 0.2))
    tx(ax, x + w / 2, y + h - 28, title, 17, MUTED, al, w="normal", z=z + 0.3, fam=MONO)

def typed(ax, x, y, lines, prog, al, size=24, col=MGL, z=12, lh=48):
    n = 0
    for i, ln in enumerate(lines):
        k = int(np.clip(prog - n, 0, len(ln))); n += len(ln)
        if k <= 0: break
        tx(ax, x, y - i * lh, ln[:k], size, col, al, w="normal", ha="left", z=z, fam=MONO)

def tile(ax, x, y, b, al, s=34, z=10, dim=1.0):
    if al <= 0.01: return
    c = BASEC[b]
    ax.add_patch(FancyBboxPatch((x - s / 2, y - s / 2), s, s, boxstyle="round,pad=0,rounding_size=7", fc=to_rgba(c, 0.28 * al * dim), ec=to_rgba(c, al * dim), lw=1.6, zorder=z))
    tx(ax, x, y, b, s * 0.55, c, al * dim, z=z + 0.5, fam=MONO)

RX0, RX1 = 90, 990
def gx(p): return RX0 + (RX1 - RX0) * (p - 1) / 999

# ---------------- scenes ----------------
REF = "ACGTTAGCTTGACG"; SMP = "ACGTTAGCCTGACG"
def s0(ax, t, lt, a, v):
    q = ease(seg(lt, 0.2, 0.7)); q2 = ease(seg(lt, 0.9, 1.4))
    tx(ax, 90, 1330, "reference", 22, MUTED, a * q, w="semibold", ha="left")
    tx(ax, 90, 1150, "your sample", 22, MUTED, a * q2, w="semibold", ha="left")
    for k, (r, s) in enumerate(zip(REF, SMP)):
        x = 135 + k * 63
        tile(ax, x, 1270, r, a * ease(seg(lt, 0.3 + 0.03 * k, 0.6 + 0.03 * k)), s=52)
        tile(ax, x, 1090, s, a * ease(seg(lt, 1.0 + 0.03 * k, 1.3 + 0.03 * k)), s=52)
    d = 8; x = 135 + d * 63
    h = ease(seg(lt, 2.2, 2.6))
    if h > 0:
        ax.add_patch(FancyBboxPatch((x - 40, 1040), 80, 290, boxstyle="round,pad=0,rounding_size=14", fc="none", ec=to_rgba(MG, a * h), lw=4, zorder=12))
        qm = pop(lt, 2.6)
        if qm > 0: tx(ax, x, 950, "?", 90 * qm, MG, a, z=12)
    b = pop(lt, 3.6)
    if b > 0: lbl(ax, 540, 820, "variant calling", a, MGL, 32 * min(b, 1.1), ec=MG)

def s_cmd(ax, t, lt, a, v):
    d1 = v.T[2] - v.T[1]; d2 = v.T[3] - v.T[1]
    term(ax, 40, 1200, 1000, 260, a, "one pipe")
    typed(ax, 70, 1340, [CMD[0]], 48 * seg(lt, 2.0, 3.6), a, size=21)
    typed(ax, 70, 1290, [CMD[1]], 40 * seg(lt, d2 + 0.3, d2 + 1.8), a, size=21)
    # mpileup: a stack of reads over one column -> three likelihood bars
    m = win(lt, d1 - 0.3, d2 + 0.2, 0.4)
    if m > 0:
        rng = np.random.default_rng(3)
        for r in range(7):
            off = rng.integers(-5, 3); y = 1080 - r * 40
            for c in range(8):
                xc = 110 + (off + c + 5) * 46
                if 90 < xc < 560:
                    b = "C" if (c + off + 5 == 6 and r % 2 == 0) else "ACGTTAGCTTGA"[(c + off + 5) % 12]
                    tile(ax, xc, y, b, a * m * ease(seg(lt, d1 + 0.1 * r, d1 + 0.4 + 0.1 * r)), s=34, dim=1.0 if c + off + 5 == 6 else 0.45)
        cx = 110 + 6 * 46
        ax.add_patch(FancyBboxPatch((cx - 24, 780), 48, 330, boxstyle="round,pad=0,rounding_size=10", fc="none", ec=to_rgba(AM, a * m), lw=3, zorder=12))
        tx(ax, cx, 745, "one position", 18, AM, a * m, w="semibold")
        arrow(ax, 580, 950, 660, 950, MUTED, a * m * ease(seg(lt, d1 + 1.4, d1 + 1.8)), lw=3)
        for j, (g, hgt) in enumerate([("0/0", 0.25), ("0/1", 0.95), ("1/1", 0.2)]):
            q = ease(seg(lt, d1 + 1.8 + 0.25 * j, d1 + 2.3 + 0.25 * j))
            x = 730 + j * 100
            if q > 0.03: ax.add_patch(FancyBboxPatch((x - 30, 820), 60, 240 * hgt * q + 1, boxstyle="round,pad=0,rounding_size=8", fc=to_rgba(MI, 0.5 * a * m), ec=to_rgba(MI, a * m), lw=2, zorder=10))
            tx(ax, x, 790, g, 20, MIL, a * m * q, fam=MONO, z=11)
        tx(ax, 830, 1110, "genotype likelihoods", 20, MIL, a * m * ease(seg(lt, d1 + 2.6, d1 + 3.0)), w="semibold")
    c = ease(seg(lt, d2 + 0.2, d2 + 0.6))
    if c > 0:
        lbl(ax, 300, 1000, "-m  default caller", a * ease(seg(lt, d2 + 3.0, d2 + 3.4)), AML, 25, ec=AM)
        lbl(ax, 780, 1000, "-v  variants only", a * ease(seg(lt, d2 + 5.0, d2 + 5.4)), AML, 25, ec=AM)
        tx(ax, 540, 860, "-Ov = plain-text VCF output", 21, MUTED, a * ease(seg(lt, d2 + 6.0, d2 + 6.4)), w="semibold")

def s_toy(ax, t, lt, a, v):
    d = v.T[5] - v.T[4]
    q = ease(seg(lt, 0.2, 0.7))
    ax.add_patch(FancyBboxPatch((RX0, 1240), (RX1 - RX0) * q, 22, boxstyle="round,pad=0,rounding_size=11", fc=to_rgba(SK, 0.3 * a), ec=to_rgba(SK, a), lw=2, zorder=9))
    for p in (1, 250, 500, 750, 1000):
        tx(ax, gx(p), 1205, str(p), 17, MUTED, a * q, w="normal", fam=MONO)
    tx(ax, RX1, 1300, "chr1 · 1,000 bp", 20, SK, a * q, w="semibold", ha="right")
    rng = np.random.default_rng(11)
    st = np.sort(rng.integers(1, 901, 60))
    for k, s in enumerate(st):
        qk = ease(seg(lt, 0.8 + 0.02 * k, 1.1 + 0.02 * k))
        y = 1150 - (k % 10) * 24
        ax.add_patch(Rectangle((gx(s), y - 7), gx(s + 99) - gx(s), 14, fc=to_rgba(MG, 0.45 * a * qk), ec="none", zorder=8))
    tx(ax, 540, 880, "400 simulated 100-bp reads  (60 drawn)", 20, MUTED, a * ease(seg(lt, 2.0, 2.4)), w="semibold")
    if lt > d - 0.3:
        u = ease(seg(lt, d, d + 1.6))
        lbl(ax, 300, 760, f"mpileup: {int(round(993 * u))} sites", a * ease(seg(lt, d - 0.2, d + 0.2)), MIL, 26, ec=MI)
        lbl(ax, 780, 760, "call -v: 2 variants", a * ease(seg(lt, d + 2.4, d + 2.8)), AML, 26, ec=AM)
        for p, nm in ((300, "300"), (650, "650")):
            b = pop(lt, d + 2.8)
            if b > 0:
                ax.plot([gx(p)] * 2, [960, 1270], color=to_rgba(AM, a), lw=3, zorder=12)
                ax.add_patch(Circle((gx(p), 1300), 16 * b, fc=to_rgba(AM, a), zorder=12))
                tx(ax, gx(p), 1345, nm, 22, AM, a, fam=MONO, z=12)

def column(ax, lt, a, bases, x0=90, y0=1330, per=10, s=46, t0=0.3, step=0.025):
    for k, b in enumerate(bases):
        r, c = divmod(k, per)
        tile(ax, x0 + c * (s + 6) + s / 2, y0 - r * (s + 6), b, a * ease(seg(lt, t0 + step * k, t0 + 0.3 + step * k)), s=s)

def s_p300(ax, t, lt, a, v):
    d = v.T[7] - v.T[6]
    tx(ax, 90, 1400, "chr1:300   REF = T", 24, MUTED, a, w="semibold", ha="left", fam=MONO)
    column(ax, lt, a, ["T"] * 26 + ["C"] * 20)
    q = ease(seg(lt, 2.6, 3.0))
    tx(ax, 700, 1260, "T  × 26", 40, SK, a * q, ha="left", fam=MONO)
    tx(ax, 700, 1180, "C  × 20", 40, AM, a * ease(seg(lt, 3.6, 4.0)), ha="left", fam=MONO)
    tx(ax, 700, 1110, "AD = 26,20", 24, MUTED, a * ease(seg(lt, 4.2, 4.6)), w="semibold", ha="left", fam=MONO)
    u = ease(seg(lt, d + 0.2, d + 0.9))
    if u > 0:
        x0, w = 90, 900
        ax.add_patch(Rectangle((x0, 930), w * 26 / 46 * u, 50, fc=to_rgba(SK, 0.6 * a), zorder=9))
        ax.add_patch(Rectangle((x0 + w * 26 / 46, 930), w * 20 / 46 * u, 50, fc=to_rgba(AM, 0.6 * a), zorder=9))
        tx(ax, x0 + w * 13 / 46, 955, "57% T", 20, WHITE, a * u, z=10)
        tx(ax, x0 + w * 36 / 46, 955, "43% C", 20, BG, a * u, z=10)
        b = pop(lt, d + 1.4)
        if b > 0:
            lbl(ax, 540, 800, "GT = 0/1   heterozygous", a, MIL, 30 * min(b, 1.08), ec=MI)

def s_p650(ax, t, lt, a, v):
    d = v.T[9] - v.T[8]
    tx(ax, 90, 1400, "chr1:650   REF = G", 24, MUTED, a, w="semibold", ha="left", fam=MONO)
    dim = 1 - 0.55 * ease(seg(lt, d - 0.2, d + 0.3))
    column(ax, lt, a * dim, ["A"] * 44, step=0.02)
    q = ease(seg(lt, 2.4, 2.8))
    tx(ax, 700, 1260, "G  × 0", 40, MI, a * q * dim, ha="left", fam=MONO)
    tx(ax, 700, 1180, "A  × 44", 40, BASEC["A"], a * q * dim, ha="left", fam=MONO)
    b = pop(lt, 4.2)
    if b > 0: lbl(ax, 540, 1000, "GT = 1/1   homozygous ALT", a, MGL, 30 * min(b, 1.08), ec=MG)
    if lt > d - 0.2:
        q = ease(seg(lt, d, d + 0.4))
        card(ax, 90, 760, 900, 170, a * q, ec=AM, fc=CARDC, z=13, lw=2.5)
        tx(ax, 300, 845, "0", 64, AML, a * ease(seg(lt, d + 0.3, d + 0.7)), z=14, fam=MONO)
        tx(ax, 300, 785, "REF allele", 20, MUTED, a * ease(seg(lt, d + 0.3, d + 0.7)), w="semibold", z=14)
        tx(ax, 760, 845, "1", 64, AML, a * ease(seg(lt, d + 2.2, d + 2.6)), z=14, fam=MONO)
        tx(ax, 760, 785, "first ALT allele", 20, MUTED, a * ease(seg(lt, d + 2.2, d + 2.6)), w="semibold", z=14)

VHEAD = ["#CHROM", "POS", "REF", "ALT", "QUAL", "FORMAT", "SAMPLE"]
VROW = ["chr1", "300", "T", "C", "222.3", "GT:PL:DP:AD", "0/1:255,0,255:46:26,20"]
def s_pl(ax, t, lt, a, v):
    q = ease(seg(lt, 0.1, 0.5))
    card(ax, 40, 1150, 1000, 280, a * q, ec=MG, fc=TERM, z=8, lw=2)
    tx(ax, 70, 1390, "calls.vcf  (one line, some columns)", 18, MUTED, a * q, w="normal", ha="left", fam=MONO, z=9)
    xs = [70, 190, 290, 360, 430, 560, 760]
    for k in range(5):
        tx(ax, xs[k] if k < 5 else xs[k], 1330, VHEAD[k], 20, MUTED, a * q, w="semibold", ha="left", fam=MONO, z=9)
        tx(ax, xs[k], 1285, VROW[k], 22, WHITE, a * q, w="normal", ha="left", fam=MONO, z=9)
    tx(ax, 70, 1230, "FORMAT  GT:PL:DP:AD", 21, MUTED, a * q, w="normal", ha="left", fam=MONO, z=9)
    tx(ax, 70, 1185, "sample  0/1:", 21, WHITE, a * q, w="normal", ha="left", fam=MONO, z=9)
    hl = ease(seg(lt, 0.8, 1.2))
    cw = 21 * 100 / 72 * 0.602
    tx(ax, 70 + 12 * cw, 1185, "255,0,255", 21, AM if hl > 0.5 else WHITE, a * q, w="normal", ha="left", fam=MONO, z=9)
    tx(ax, 70 + 21 * cw, 1185, ":46:26,20", 21, WHITE, a * q, w="normal", ha="left", fam=MONO, z=9)
    for j, (g, pl) in enumerate([("0/0", 255), ("0/1", 0), ("1/1", 255)]):
        qj = ease(seg(lt, 1.3 + 0.4 * j, 1.7 + 0.4 * j))
        x = 240 + j * 300
        win_ = j == 1 and lt > 3.3
        card(ax, x - 120, 760, 240, 300, a * qj, ec=MI if win_ else LN, fc=CARDC, z=9, lw=4 if win_ else 2)
        tx(ax, x, 980, "PL", 18, MUTED, a * qj, w="semibold", z=10)
        tx(ax, x, 915, str(pl), 50, AML if win_ else WHITE, a * qj, z=10, fam=MONO)
        tx(ax, x, 820, g, 30, MIL if win_ else MUTED, a * qj, z=10, fam=MONO)
    tx(ax, 540, 700, "smallest PL = most likely genotype", 22, MIL, a * ease(seg(lt, 3.3, 3.7)), w="semibold")

def s_query(ax, t, lt, a, v):
    term(ax, 40, 830, 1000, 620, a, "extract columns")
    typed(ax, 70, 1340, QCMD, 80 * seg(lt, 0.2, 1.9), a, size=21)
    for r, row in enumerate(QOUT):
        q = ease(seg(lt, 2.1 + 0.35 * r, 2.5 + 0.35 * r))
        for c, val in enumerate(row):
            x = 70 + [0, 120, 230, 300, 370, 480][c]
            col = MIL if c == 4 else (AML if c == 5 else WHITE)
            tx(ax, x, 1180 - r * 70, val, 28, col, a * q, w="bold" if c >= 4 else "normal", ha="left", fam=MONO, z=12)
    tx(ax, 540, 920, "CHROM  POS  REF  ALT  GT  AD", 19, MUTED, a * ease(seg(lt, 3.0, 3.4)), w="semibold", fam=MONO, z=12)

def s_end(ax, t, lt, a, v):
    steps = [("mpileup", "likelihoods", MI), ("call -mv", "genotypes", AM), ("calls.vcf", "variants", MG), ("query", "your table", SK)]
    for k, (s, sub, c) in enumerate(steps):
        q = pop(lt, 0.2 + 0.5 * k)
        if q <= 0: continue
        y = 1380 - k * 160
        pill(ax, 540, y, 600 * min(q, 1.05), 100, CARDC, a, ec=c, lw=3, z=10)
        tx(ax, 540, y + 14, s, 32 * min(q, 1.05), c, a, z=11, fam=MONO)
        tx(ax, 540, y - 26, sub, 18, MUTED, a, w="semibold", z=11)
        if k < 3: arrow(ax, 540, y - 54, 540, y - 104, MUTED, a * ease(seg(lt, 0.5 + 0.5 * k, 0.8 + 0.5 * k)), lw=3)

def V():
    sc = [(s0, 0, 0), (s_cmd, 1, 3), (s_toy, 4, 5), (s_p300, 6, 7), (s_p650, 8, 9), (s_pl, 10, 10), (s_query, 11, 11), (s_end, 12, 12)]
    hd = [(0, 0, "TOOL / PIPELINE", "Variant calling\nwith bcftools"), (1, 3, "THE COMMAND", "mpileup | call"), (4, 5, "TOY RUN", "1,000 bp, 400 reads"),
          (6, 7, "POSITION 300", "Half and half"), (8, 9, "POSITION 650", "All reads differ"), (10, 10, "READ THE VCF", "PL: genotype likelihoods"),
          (11, 11, "EXTRACT", "bcftools query"), (12, 12, "THE ROUTINE", "From reads to genotypes")]
    return Video("v_bcf", "TOOL / PIPELINE", MG, sc, hd, gap=0.2, start=0.4, outro=2.6)

if __name__ == "__main__":
    V().main(sys.argv, seed=2)

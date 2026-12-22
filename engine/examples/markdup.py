import sys as _s, os as _o; _s.path.insert(0, _o.path.join(_o.path.dirname(_o.path.abspath(__file__)), ".."))
from eng import *
import eng

# ---------- own theme: deep indigo "photocopier", mint (kept) + pink (duplicate) + amber accents ----------
eng.BG = "#0B0820"; eng.BGCMAP = LSC.from_list("g", [eng.BG, "#2A1B5C"]); eng.TEAL = "#A5B4FC"; eng.MUTED = "#B4AED6"
BG = eng.BG; MUTED = eng.MUTED
MI = "#5EEAD4"; MIL = "#CCFBF1"; PK = "#F472B6"; PKL = "#FBCFE8"; AM = "#FCD34D"; AML = "#FEF3C7"; IN = "#818CF8"; INL = "#E0E7FF"
CARDC = "#16113A"; LN = "#3B3370"; TERM = "#07051A"

# ---- real toy data: bwa mem + samtools 1.19.2, computed in this run ----
# (name, read1 POS, mate POS)  from positionsort.bam
PAIRS = [("pair01", 105, 305), ("pair02", 289, 489), ("pair03", 354, 554), ("pair04", 417, 617), ("pair05", 419, 619),
         ("pair06", 422, 622), ("pair13", 422, 622), ("pair14", 422, 622), ("pair07", 475, 675), ("pair08", 482, 682),
         ("pair09", 498, 698), ("pair10", 579, 779), ("pair11", 615, 815), ("pair12", 639, 839)]
DUPGRP = {"pair06": ("Q40", 4000, True), "pair13": ("Q30", 3000, False), "pair14": ("Q20", 2000, False)}
MISMATCH = 472   # pair14 read 1: NM:i:1, MD:Z:50G49 -> 422 + 50

def lbl(ax, x, y, s, al, col=WHITE, size=24, z=14, ec=IN):
    if al <= 0.01: return
    w = wpx(s, size) * 1.08 + 64
    pill(ax, x, y, w, size * 2.4, CARDC, al, ec=ec, lw=2, z=z)
    tx(ax, x, y, s, size, col, al, z=z + 1)

def term(ax, x, y, w, h, al, title="bash", z=8):
    if al <= 0.01: return
    card(ax, x, y, w, h, al, ec=IN, z=z, r=18, fc=TERM, lw=2.5)
    ax.add_patch(FancyBboxPatch((x, y + h - 56), w, 56, boxstyle="round,pad=0,rounding_size=18", fc=to_rgba("#1E1748", al), ec="none", zorder=z + 0.1))
    for j, c in enumerate([PK, AM, MI]): ax.add_patch(Circle((x + 34 + j * 28, y + h - 28), 9, fc=to_rgba(c, al), zorder=z + 0.2))
    tx(ax, x + w / 2, y + h - 28, title, 17, MUTED, al, w="normal", z=z + 0.3, fam=MONO)

def typed(ax, x, y, lines, prog, al, size=24, col=INL, z=12, lh=48):
    n = 0
    for i, ln in enumerate(lines):
        k = int(np.clip(prog - n, 0, len(ln))); n += len(ln)
        if k <= 0: break
        tx(ax, x, y - i * lh, ln[:k], size, col, al, w="normal", ha="left", z=z, fam=MONO)

# genome ruler: positions 1..1000 -> x 90..990
RX0, RX1 = 90, 990
def gx(p): return RX0 + (RX1 - RX0) * (p - 1) / 1000
def ruler(ax, y, al, z=9, ticks=(1, 200, 400, 600, 800, 1000)):
    if al <= 0.01: return
    ax.add_patch(FancyBboxPatch((RX0, y - 9), RX1 - RX0, 18, boxstyle="round,pad=0,rounding_size=9", fc=to_rgba(IN, 0.25 * al), ec=to_rgba(IN, al), lw=2, zorder=z))
    for p in ticks:
        ax.plot([gx(p)] * 2, [y - 22, y - 12], color=to_rgba(MUTED, al), lw=2, zorder=z)
        tx(ax, gx(p), y - 44, str(p), 17, MUTED, al, w="normal", z=z, fam=MONO)
    tx(ax, RX1, y + 36, "chr1 (1,000 bp reference)", 19, IN, al, w="semibold", ha="right", z=z)

def readbar(ax, pos, y, al, col, h=18, z=10, rev=False):
    if al <= 0.01: return
    x0, x1 = gx(pos), gx(pos + 99)
    ax.add_patch(FancyBboxPatch((x0, y - h / 2), x1 - x0, h, boxstyle="round,pad=0,rounding_size=5",
                                fc=to_rgba(col, 0.55 * al), ec=to_rgba(col, al), lw=1.5, zorder=z))
    # orientation arrowhead
    tip = (x0 - 9, y) if rev else (x1 + 9, y)
    base = x0 if rev else x1
    ax.add_patch(Polygon([(base, y - h / 2), (base, y + h / 2), tip], closed=True, fc=to_rgba(col, al), ec="none", zorder=z))

def pairbar(ax, p1, p2, y, al, col, h=18, z=10):
    if al <= 0.01: return
    ax.plot([gx(p1 + 99), gx(p2)], [y, y], color=to_rgba(col, 0.5 * al), lw=1.5, ls=(0, (3, 3)), zorder=z - 0.5)
    readbar(ax, p1, y, al, col, h, z)
    readbar(ax, p2, y, al, col, h, z, rev=True)

# ---------------- scenes ----------------
def s0(ax, t, lt, a, v):
    # one fragment -> PCR -> copies
    f = pop(lt, 0.2)
    if f > 0:
        ax.add_patch(FancyBboxPatch((340, 1290), 400 * min(f, 1.05), 44, boxstyle="round,pad=0,rounding_size=14", fc=to_rgba(MI, 0.6 * a), ec=to_rgba(MI, a), lw=2.5, zorder=10))
        tx(ax, 540, 1370, "one DNA fragment", 22, MIL, a, w="semibold")
    q = ease(seg(lt, 1.2, 1.7))
    lbl(ax, 540, 1200, "PCR", a * q, AML, 26, ec=AM)
    for k in range(4):
        u = ease(seg(lt, 1.8 + 0.45 * k, 2.4 + 0.45 * k))
        if u <= 0: continue
        y = 1080 - k * 80
        ax.add_patch(FancyBboxPatch((340, y), 400, 44, boxstyle="round,pad=0,rounding_size=14", fc=to_rgba(PK if k else MI, 0.5 * a * u), ec=to_rgba(PK if k else MI, a * u), lw=2, zorder=10))
        tx(ax, 770, y + 22, "read" if k == 0 else "copy", 19, PKL if k else MIL, a * u, w="semibold", ha="left", z=11)
    tx(ax, 540, 740, "same molecule, sequenced again and again", 23, WHITE, a * ease(seg(lt, 3.8, 4.3)), w="semibold")

def s1(ax, t, lt, a, v):
    q = pop(lt, 0.2)
    if q > 0:
        tx(ax, 540, 1250, "duplicates", 78 * min(q, 1.08), PK, a)
    lbl(ax, 540, 1080, "samtools markdup", a * ease(seg(lt, 2.6, 3.1)), INL, 34, ec=IN)
    tx(ax, 540, 960, "one step of a DNA-seq workflow", 22, MUTED, a * ease(seg(lt, 3.4, 3.9)), w="semibold")

def s2(ax, t, lt, a, v):
    for k, (nm, sub, c) in enumerate([("PCR", "over-amplification", AM), ("optical", "flow-cell clusters", IN)]):
        q = pop(lt, 0.2 + 0.5 * k)
        if q <= 0: continue
        x = 300 + k * 480
        card(ax, x - 200, 1140, 400, 220, a, ec=c, fc=CARDC, z=9, lw=3)
        tx(ax, x, 1280, nm, 40 * min(q, 1.08), c, a, z=10)
        tx(ax, x, 1200, sub, 21, MUTED, a, w="semibold", z=10)
    # 1 molecule counted 3x
    q = ease(seg(lt, 1.8, 2.3))
    if q > 0:
        tx(ax, 540, 1040, "1 molecule", 26, MIL, a * q)
        for k in range(3):
            u = ease(seg(lt, 2.4 + 0.3 * k, 2.8 + 0.3 * k))
            pill(ax, 300 + k * 240, 930, 190, 64, CARDC, a * u, ec=PK, lw=2.5, z=10)
            tx(ax, 300 + k * 240, 930, "evidence", 21, PKL, a * u, z=11)
        tx(ax, 540, 820, "counted 3 times", 26, PKL, a * ease(seg(lt, 3.4, 3.8)))
    lbl(ax, 540, 700, "can bias results", a * ease(seg(lt, 4.0, 4.4)), AML, 26, ec=AM)

def s3(ax, t, lt, a, v):
    ruler(ax, 880, a * ease(seg(lt, 0.2, 0.6)), ticks=(1, 400, 600, 1000))
    cols = [MI, PK, PK]
    for k in range(3):
        q = ease(seg(lt, 0.6 + 0.35 * k, 1.0 + 0.35 * k))
        pairbar(ax, 422, 622, 1250 - k * 70, a * q, cols[k], h=26)
    u = ease(seg(lt, 2.4, 2.9))
    if u > 0:
        for x, s_ in ((gx(422), "same start"), (gx(721), "same mate end")):
            ax.plot([x, x], [1060, 1320], color=to_rgba(AM, a * u), lw=2.5, ls=(0, (6, 4)), zorder=12)
        tx(ax, gx(422), 1360, "read start", 20, AML, a * u, w="semibold")
        tx(ax, gx(721), 1360, "mate start (5′)", 20, AML, a * u, w="semibold")
    tx(ax, 540, 1000, "→ forward     ← reverse", 22, WHITE, a * ease(seg(lt, 3.6, 4.0)), w="semibold", fam=MONO)
    lbl(ax, 540, 730, "position + orientation, read and mate", a * ease(seg(lt, 4.4, 4.9)), INL, 23)

CMDS = [("$ samtools collate -o namecollate.bam example.bam", "read next to its mate"),
        ("$ samtools fixmate -m namecollate.bam fixmate.bam", "adds ms (mate score) tags"),
        ("$ samtools sort -o positionsort.bam fixmate.bam", "by position"),
        ("$ samtools markdup positionsort.bam markdup.bam", "flags duplicates")]
def s4(ax, t, lt, a, v):
    d = v.T[5] - v.T[4]
    term(ax, 30, 830, 1020, 620, a, "official workflow (samtools manual)")
    starts = [0.3, 3.4, d + 0.1, d + 1.1]
    for k, (cmd, note) in enumerate(CMDS):
        y = 1330 - k * 135
        typed(ax, 60, y, [cmd], len(cmd) * seg(lt, starts[k], starts[k] + 1.2), a, size=19, z=12)
        tx(ax, 1000, y - 50, note, 19, [MI, AM, IN, PK][k], a * ease(seg(lt, starts[k] + 1.2, starts[k] + 1.6)), w="semibold", ha="right", z=12)
    q = ease(seg(lt, 5.4, 5.9)) * (1 - ease(seg(lt, d - 0.2, d + 0.2)))
    lbl(ax, 540, 720, "ms:i:4000   (mate's base-quality score)", a * q, AML, 22, ec=AM)
    lbl(ax, 540, 720, "input: coordinate-sorted, fixmate -m", a * ease(seg(lt, d + 1.6, d + 2.0)), INL, 22)

def s6(ax, t, lt, a, v):
    d7 = v.T[7] - v.T[6]; d8 = v.T[8] - v.T[6]
    ruler(ax, 1440, a * ease(seg(lt, 0.2, 0.6)))
    tx(ax, 300, 1476, "14 read pairs = 28 reads", 21, WHITE, a * ease(seg(lt, 0.4, 0.8)), w="semibold")
    hi = ease(seg(lt, 3.0, 3.5))
    for k, (nm, p1, p2) in enumerate(PAIRS):
        q = ease(seg(lt, 0.5 + 0.08 * k, 0.8 + 0.08 * k))
        y = 1350 - k * 30
        if nm in DUPGRP:
            keep = DUPGRP[nm][2]
            dec = ease(seg(lt, d7 + 1.4, d7 + 2.0))
            col = mixc(AM, MI if keep else PK, dec) if hi > 0 else MUTED
            col = col if hi > 0 else IN
            alpha = 1
        else:
            col = IN; alpha = 1 - 0.65 * hi
        pairbar(ax, p1, p2, y, a * q * alpha, col, h=16)
        if nm in DUPGRP and hi > 0:
            tx(ax, 80, y, nm, 16, WHITE, a * hi, w="semibold", ha="left", z=12, fam=MONO)
    if hi > 0:
        ax.add_patch(Rectangle((gx(422) - 16, 1350 - 7 * 30 - 18), gx(721) - gx(422) + 34, 2 * 30 + 36, fc="none", ec=to_rgba(AM, a * hi), lw=2.5, ls=(0, (6, 4)), zorder=11))
        tx(ax, 540, 860, "chr1:422 · sequenced 3 times", 24, AML, a * hi * (1 - ease(seg(lt, d7 - 0.2, d7 + 0.2))))
    # quality cards (line 7)
    if lt > d7 - 0.2:
        for j, nm in enumerate(["pair06", "pair13", "pair14"]):
            qv, ms, keep = DUPGRP[nm]
            u = ease(seg(lt, d7 + 0.1 + 0.3 * j, d7 + 0.5 + 0.3 * j))
            x = 200 + j * 340
            c = MI if keep else PK
            dec = ease(seg(lt, d7 + 1.4, d7 + 2.0))
            card(ax, x - 150, 700, 300, 230, a * u, ec=mixc(AM, c, dec), fc=CARDC, z=12, lw=3)
            tx(ax, x, 890, nm, 22, WHITE, a * u, z=13, fam=MONO)
            tx(ax, x, 835, f"bases {qv}", 21, MUTED, a * u, w="semibold", z=13)
            tx(ax, x, 785, f"ms:i:{ms}", 21, AML, a * u, w="normal", z=13, fam=MONO)
            tx(ax, x, 730, "KEPT" if keep else "DUPLICATE", 22, MIL if keep else PKL, a * u * dec, z=13)
    # mismatch (line 8)
    if lt > d8 - 0.2:
        m = ease(seg(lt, d8 + 0.2, d8 + 0.6))
        y14 = 1350 - 7 * 30
        x = gx(MISMATCH)
        ax.plot([x, x], [y14 - 14, y14 + 14], color=to_rgba(AM, a * m), lw=4, zorder=13)
        ring(ax, x, y14, 22, AM, a * m * (0.6 + 0.4 * np.sin(lt * 6)), lw=3, z=13)
        tx(ax, gx(721) + 40, y14, "1 mismatch (NM:i:1)", 18, AML, a * m, w="semibold", ha="left", z=13)

def s9(ax, t, lt, a, v):
    rows = [("99", "", MI), ("+ 1024", "DUP bit (0x400)", PK), ("= 1123", "", AM)]
    for k, (n, note, c) in enumerate(rows):
        q = pop(lt, 0.3 + 0.9 * k)
        if q <= 0: continue
        y = 1340 - k * 130
        tx(ax, 620, y, n, 64 * min(q, 1.06), c, a, ha="right", fam=MONO)
        if note: tx(ax, 660, y, note, 22, PKL, a, w="semibold", ha="left")
    ax.plot([300, 780], [1150, 1150], color=to_rgba(MUTED, a * ease(seg(lt, 2.0, 2.3))), lw=2, zorder=10)
    term(ax, 50, 700, 980, 230, a * ease(seg(lt, 3.6, 4.0)), "check")
    typed(ax, 90, 840, ["$ samtools flags 1123"], 21 * seg(lt, 3.9, 5.0), a, size=22)
    tx(ax, 90, 770, "0x463  1123  PAIRED,PROPER_PAIR,MREVERSE,READ1,DUP", 18, PKL, a * ease(seg(lt, 5.2, 5.6)), w="normal", ha="left", z=12, fam=MONO)

def s10(ax, t, lt, a, v):
    term(ax, 30, 1010, 1020, 440, a, "results")
    typed(ax, 60, 1340, ["$ samtools flagstat markdup.bam"], 31 * seg(lt, 0.2, 1.0), a, size=21)
    for k, (ln, hl) in enumerate([("28 + 0 in total (QC-passed reads + ...)", False), ("4 + 0 duplicates", True)]):
        tx(ax, 60, 1280 - k * 50, ln, 21, PKL if hl else MUTED, a * ease(seg(lt, 1.2 + 0.3 * k, 1.5 + 0.3 * k)), w="bold" if hl else "normal", ha="left", z=12, fam=MONO)
    typed(ax, 60, 1150, ["$ samtools markdup -r positionsort.bam dedup.bam", "$ samtools view -c dedup.bam"], 78 * seg(lt, 3.0, 4.6), a, size=19, lh=44)
    tx(ax, 60, 1060, "24", 22, MIL, a * ease(seg(lt, 4.7, 5.0)), ha="left", z=12, fam=MONO)
    # counter 28 -> 24
    u = ease(seg(lt, 4.8, 6.0))
    for j in range(28):
        r_, c_ = divmod(j, 14)
        dup = j in (12, 13, 26, 27)
        al = a * ease(seg(lt, 0.8, 1.4)) * (1 - u if dup else 1)
        x = 120 + c_ * 64; y = 870 - r_ * 80 - (u * 60 if dup else 0)
        ax.add_patch(FancyBboxPatch((x - 24, y - 26), 48, 52, boxstyle="round,pad=0,rounding_size=8", fc=to_rgba(PK if dup else MI, 0.55 * al), ec=to_rgba(PK if dup else MI, al), lw=1.5, zorder=10))
    n = int(round(28 - 4 * u))
    tx(ax, 540, 640, f"{n} reads", 40, WHITE, a * ease(seg(lt, 1.0, 1.4)))

def s11(ax, t, lt, a, v):
    steps = [("collate", MI), ("fixmate -m", AM), ("sort", IN), ("markdup", PK)]
    for k, (s, c) in enumerate(steps):
        q = pop(lt, 0.2 + 0.4 * k)
        if q <= 0: continue
        y = 1380 - k * 140
        pill(ax, 540, y, 520 * min(q, 1.05), 92, CARDC, a, ec=c, lw=3, z=10)
        tx(ax, 540, y, s, 32 * min(q, 1.05), c, a, z=11, fam=MONO)
        if k < 3: arrow(ax, 540, y - 50, 540, y - 90, MUTED, a * ease(seg(lt, 0.4 + 0.4 * k, 0.7 + 0.4 * k)), lw=3)
    lbl(ax, 540, 760, "marked, not deleted (unless -r)", a * ease(seg(lt, 2.0, 2.5)), MIL, 26, ec=MI)

def V():
    sc = [(s0, 0, 0), (s1, 1, 1), (s2, 2, 2), (s3, 3, 3), (s4, 4, 5), (s6, 6, 8), (s9, 9, 9), (s10, 10, 10), (s11, 11, 11)]
    hd = [(0, 0, "TOOL / PIPELINE", "Why reads get copied"), (1, 1, "ONE PIPELINE STEP", "Duplicate marking"), (2, 2, "WHY IT MATTERS", "One molecule, many reads"),
          (3, 3, "HOW IT FINDS THEM", "Same place, same direction"), (4, 5, "THE COMMANDS", "Four steps"), (6, 8, "TOY RUN", "Three copies, one kept"),
          (9, 9, "THE FLAG", "Bit 1024 = duplicate"), (10, 10, "RESULT", "Count or remove"), (11, 11, "RECAP", "samtools markdup")]
    return Video("v_md", "TOOL / PIPELINE", PK, sc, hd, gap=0.2, start=0.4, outro=2.4)

if __name__ == "__main__":
    V().main(sys.argv, seed=2)

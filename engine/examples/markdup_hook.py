# Suspense-format re-cut of the 23 Dec samtools markdup Reel (demo of Video(hook=...)).
# Reuses the scenes from markdup.py; narration from tts_markdup_hook.py.
import sys as _s, os as _o; _s.path.insert(0, _o.path.dirname(_o.path.abspath(__file__)))
from markdup import *

class _Shift:
    """Lets a scene written for narration line k run on line k + off."""
    def __init__(self, v, off): self.v, self.off = v, off
    def __getattr__(self, n): return getattr(self.v, n)
    @property
    def T(self): return self.v.T[self.off:]

def shifted(fn, off):
    return lambda ax, t, lt, a, v: fn(ax, t, lt, a, _Shift(v, off))

def setup(ax, t, lt, a, v):   # line 11: recap the question before the reveal
    for k in range(3):
        q = pop(lt, 0.3 + 0.35 * k)
        if q <= 0: continue
        ax.add_patch(FancyBboxPatch((240, 1250 - k * 90), 600, 50, boxstyle="round,pad=0,rounding_size=14",
                                    fc=to_rgba(MI if k == 0 else PK, 0.5 * a), ec=to_rgba(MI if k == 0 else PK, a), lw=2, zorder=10))
    tx(ax, 540, 900, "3 reads  ·  1 molecule", 34, WHITE, a * ease(seg(lt, 1.4, 1.8)))
    tx(ax, 540, 800, "3 pieces of evidence, or 1?", 30, AML, a * ease(seg(lt, 2.4, 2.8)))

HOOK = dict(kicker="HOW MUCH EVIDENCE?", q="Is that 3 pieces\nof evidence,\nor just 1?",
            cover_q="3 reads,\n1 molecule.\n3 or 1?",
            upto=1, reveal=12, pause=0.9, short="3 pieces of evidence, or 1?  Answer coming",
            answer="Just 1.\nOnly the best copy\nshould count.")

def V():
    sc = [(s0, 2, 2), (s1, 3, 3), (shifted(s3, 0), 4, 4), (shifted(s4, 1), 5, 6), (shifted(s6, 1), 7, 8),
          (s9, 9, 9), (s10, 10, 10), (setup, 11, 11)]
    hd = [(2, 2, "TOOL / PIPELINE", "Why reads get copied"), (3, 3, "ONE PIPELINE STEP", "Duplicate marking"),
          (4, 4, "HOW IT FINDS THEM", "Same place, same direction"), (5, 6, "THE COMMANDS", "Four steps"),
          (7, 8, "TOY RUN", "Three copies, one kept"), (9, 9, "THE FLAG", "Bit 1024 = duplicate"),
          (10, 10, "RESULT", "Count or remove"), (11, 11, "SO...", "Back to the question")]
    return Video("v_mdh", "TOOL / PIPELINE", PK, sc, hd, gap=0.15, outro=2.0, hook=HOOK)

if __name__ == "__main__":
    V().main(sys.argv, seed=2)

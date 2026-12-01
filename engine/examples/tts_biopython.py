import soundfile as sf, json, os
from kokoro_onnx import Kokoro
M=os.environ.get("KOKORO_DIR","./")
k=Kokoro(M+"kokoro-v1.0.onnx",M+"voices-v1.0.bin")
lines=[
"Want to work with DNA in code? Meet Bio python.",
"Bio python is a set of Python libraries for biological data. No need to write your own file parsers.",
"Install it with pip install bio python.",
"Step one: read a FASTA file. Seq I O dot parse loops over every record in it.",
"Each record gives you an ID, a sequence and a length. Here: 39 and 32 bases.",
"Step two: reverse complement. One method gives you the opposite strand of your sequence.",
"Step three: GC content. GC fraction returns a number between zero and one.",
"Gene one has 22 G or C bases out of 39. That is 0.564.",
"Step four: translate. By default, Bio python uses the standard genetic code.",
"Every three-letter codon becomes one amino acid. A star marks a stop codon.",
"Add to stop equals True, and translation ends at the first stop codon.",
"Vertebrate mitochondrial gene? Use table two. Now T G A reads as tryptophan, W, not a stop.",
"Read, flip, measure, translate. Four steps you will use again and again.",
]
os.makedirs("v_bp",exist_ok=True); durs=[]
for i,l in enumerate(lines):
    a,sr=k.create(l,voice="af_heart",speed=0.95,lang="en-us")
    sf.write(f"v_bp/l{i}.wav",a,sr); durs.append(round(len(a)/sr,2))
rep=[("Bio python","Biopython"),("Seq I O dot parse","SeqIO.parse"),("pip install bio python","pip install biopython"),("GC fraction","gc_fraction"),("to stop equals True","to_stop=True"),("table two","table=2"),("T G A","TGA")]
disp=[]
for l in lines:
    for a_,b_ in rep: l=l.replace(a_,b_)
    disp.append(l)
json.dump({"v_bp":{"lines":disp,"durs":durs,"sr":sr}},open("tts.json","w"),indent=1)
print(durs,round(sum(durs),1), round(sum(durs)+0.2*12+0.4+2.6,1)); print(disp)

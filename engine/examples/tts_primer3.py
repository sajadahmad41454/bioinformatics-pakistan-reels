import soundfile as sf, json, os
from kokoro_onnx import Kokoro
M="/home/claude/models/"
k=Kokoro(M+"kokoro-v1.0.onnx",M+"voices-v1.0.bin")
lines=[
"Before a P C R, you need two primers that flank the region you want to copy. Primer 3 picks them for you.",
"In Python: pip install primer 3 dash pie, then call design primers on your template.",
"Ask for 20 base primers, a melting temperature near 60 degrees, and a 100 to 200 base product.",
"On our 300 base toy template, Primer 3 checked 2,010 candidates per side. Most failed on melting temperature.",
"The best pair. The left primer starts at position 33.",
"The right primer, on the other strand, ends at 178. Product: 146 bases.",
"Both are 20 bases and 55 percent G C, and both melt at about 60 degrees.",
"Pairs are ranked by penalty. Lower is better. Ours: 0.28.",
"Check it: no hairpin in the left primer, and the primer dimer melts at minus 29.5 degrees, far below 60.",
"Positions are zero based. Set primer first base index to 1, and you get 34 and 179.",
"Set your rules, read the positions, check for dimers. That is primer design with Primer 3.",
]
os.makedirs("v_p3",exist_ok=True); durs=[]
for i,l in enumerate(lines):
    a,sr=k.create(l,voice="af_heart",speed=0.98,lang="en-us")
    sf.write(f"v_p3/l{i}.wav",a,sr); durs.append(round(len(a)/sr,2))
rep=[("P C R","PCR"),("Primer 3","Primer3"),("pip install primer 3 dash pie","pip install primer3-py"),("call design primers","call design_primers"),("20 base primers","20-base primers"),("300 base","300-base"),("100 to 200 base","100–200-base"),("primer dimer","primer-dimer"),("G C","GC"),("calc hairpin","calc_hairpin"),("calc heterodimer","calc_heterodimer"),("minus 29.5","−29.5"),("zero based","zero-based"),("primer first base index","PRIMER_FIRST_BASE_INDEX"),("degrees","°C")]
disp=[]
for l in lines:
    for a,b in rep: l=l.replace(a,b)
    disp.append(l)
json.dump({"v_p3":{"lines":disp,"durs":durs,"sr":sr}},open("tts.json","w"),indent=1)
print(durs,round(sum(durs),1), round(sum(durs)+0.2*10+0.4+2.6,1))
for d in disp: print(d)

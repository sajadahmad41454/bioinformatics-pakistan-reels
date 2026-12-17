import soundfile as sf, json, os
from kokoro_onnx import Kokoro
M="/home/claude/models/"
k=Kokoro(M+"kokoro-v1.0.onnx",M+"voices-v1.0.bin")
lines=[
"Your genome lists proteins a cell could make. Proteomics finds the ones really there, by weighing them.",
"Step one: cut. Trypsin cuts after K or R, but usually not before a proline, P.",
"In Python: pip install pyteomics, then parser dot cleave, with the rule trypsin.",
"Three peptides. In the first, K and P stay joined, because of the proline.",
"Step two: weigh. V F D L T K has a mass of 721.40. With two protons, m over z is 361.71.",
"Step three: break. Pieces with the start are b ions. Pieces with the end are y ions.",
"Neighbouring b ions differ by one amino acid. This gap, 147.07, is phenylalanine.",
"Step four: search. Software predicts these peaks for every peptide in a database.",
"L D F V T K has the same mass, but only 4 of its 10 peaks match. V F D L T K matches all 10.",
"Cut, weigh, break, search. That is how proteomics turns spectra into proteins.",
]
os.makedirs("v_prot",exist_ok=True); durs=[]
for i,l in enumerate(lines):
    a,sr=k.create(l,voice="af_heart",speed=1.02,lang="en-us")
    sf.write(f"v_prot/l{i}.wav",a,sr); durs.append(round(len(a)/sr,2))
rep=[("V F D L T K","VFDLTK"),("L D F V T K","LDFVTK"),("parser dot cleave","parser.cleave"),("Calculate mass","calculate_mass"),("m over z","m/z"),("10 of 10","10 of 10")]
disp=[]
for l in lines:
    for a,b in rep: l=l.replace(a,b)
    disp.append(l)
json.dump({"v_prot":{"lines":disp,"durs":durs,"sr":sr}},open("tts.json","w"),indent=1)
print(durs,round(sum(durs),1), round(sum(durs)+0.2*9+0.4+2.6,1))

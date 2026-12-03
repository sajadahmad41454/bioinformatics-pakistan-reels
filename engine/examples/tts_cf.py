import soundfile as sf, json, os
from kokoro_onnx import Kokoro
M=os.environ.get("KOKORO_DIR","./")
k=Kokoro(M+"kokoro-v1.0.onnx",M+"voices-v1.0.bin")
lines=[
"1989. A disease gene found with no protein to guide the search.",
"Cystic fibrosis. Thick, sticky mucus builds up, mostly in the lungs and digestive system.",
"It appears when both copies of the gene carry mutations. Carrier parents usually show no signs.",
"The gene had been mapped to chromosome seven. Teams walked and jumped along the D N A until they hit it: C F T R.",
"It makes a channel that moves chloride ions and helps keep mucus thin.",
"Now, line up patient D N A against normal D N A.",
"Three bases are missing: C, T, T. One whole codon, so the reading frame stays intact.",
"Translate both. Normal: I, I, F, G, V. Patient: I, I, G, V. Phenylalanine 508 is gone.",
"In the 1989 study, about 70 percent of C F mutations were this one deletion: F 508 del.",
"The protein folds poorly and breaks down, so it never reaches the cell surface.",
"Today it is a ClinVar record, one of over a thousand known C F T R mutations.",
"Three missing letters, found by mapping and comparing sequences. That is bioinformatics.",
]
os.makedirs("v_cf",exist_ok=True); durs=[]
for i,l in enumerate(lines):
    a,sr=k.create(l,voice="af_heart",speed=1.05,lang="en-us")
    sf.write(f"v_cf/l{i}.wav",a,sr); durs.append(round(len(a)/sr,2))
rep=[("C F T R","CFTR"),("D N A","DNA"),("A T C to A T T","ATC to ATT"),("F 508 del","F508del"),("C F mutations","CF mutations"),("c dot 1521 to 1523 del","c.1521_1523del"),("chromosome seven","chromosome 7")]
disp=[]
for l in lines:
    for a_,b_ in rep: l=l.replace(a_,b_)
    disp.append(l)
json.dump({"v_cf":{"lines":disp,"durs":durs,"sr":sr}},open("tts.json","w"),indent=1)
print(durs,round(sum(durs),1), round(sum(durs)+0.2*11+0.4+2.6,1)); print(disp)

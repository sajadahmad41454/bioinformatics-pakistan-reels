import soundfile as sf, json, os
from kokoro_onnx import Kokoro
k=Kokoro("/home/claude/kokoro/kokoro-v1.0.onnx","/home/claude/kokoro/voices-v1.0.bin")
lines=[
"An RNA seq study tests twenty thousand genes at once. Call every p value under 0.05 a hit, and you have a problem.",
"Even if no gene truly changed, about one thousand would pass by chance.",
"The standard fix: the Benjamini Hochberg procedure, from 1995. It controls the false discovery rate: the expected share of false hits among your hits.",
"Toy example: ten genes, and a target F D R of five percent.",
"Step one: sort the p values, and rank them.",
"Step two: each rank gets its own threshold: rank over ten, times 0.05.",
"Step three: find the largest rank under its line. Rank five: 0.024 is below 0.025.",
"Rank four missed its line, but it still counts. Ranks one to five are discoveries.",
"Plain p under 0.05 calls six genes. Bonferroni keeps one. Benjamini Hochberg keeps five.",
"DESeq2 uses this method for its p adj column. Save this for your next analysis.",
]
os.makedirs("v_bh",exist_ok=True); durs=[]
for i,l in enumerate(lines):
    a,sr=k.create(l,voice="af_heart",speed=1.0,lang="en-us")
    sf.write(f"v_bh/l{i}.wav",a,sr); durs.append(round(len(a)/sr,2))
rep=[("RNA seq","RNA-seq"),("p value","p-value"),("Benjamini Hochberg","Benjamini–Hochberg"),("F D R","FDR"),("p adj","padj"),("twenty thousand","20,000"),("one thousand","1,000")]
disp=[]
for l in lines:
    for a_,b_ in rep: l=l.replace(a_,b_)
    disp.append(l)
json.dump({"v_bh":{"lines":disp,"durs":durs,"sr":sr}},open("tts.json","w"),indent=1)
print(durs,round(sum(durs),1), round(sum(durs)+0.25*9+0.4+2.6,1))

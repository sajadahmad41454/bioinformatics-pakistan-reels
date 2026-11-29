import soundfile as sf, json, os
from kokoro_onnx import Kokoro
M=os.environ.get("KOKORO_DIR","./")
k=Kokoro(M+"kokoro-v1.0.onnx",M+"voices-v1.0.bin")
lines=[
"Sequencers give us millions of short, overlapping pieces of DNA called reads. How do we put them back together?",
"Many assemblers, like Velvet and Abyss, use a de Broin graph.",
"Step one: chop each read into overlapping words of length k, called kay-mers. Here, k is three.",
"So each five-letter read gives three kay-mers.",
"Step two: each kay-mer becomes an arrow, from its first two letters to its last two.",
"So, C C G is an arrow from C C to C G.",
"Nodes with the same label merge into one graph.",
"Step three: find a path that uses every arrow exactly once. This is an Eulerian path.",
"At this fork, go around the loop first, or you get stuck.",
"Follow the arrows, adding one letter at each step, and the full sequence appears.",
"Overlapping whole reads needs a Hamiltonian path instead, and no efficient algorithm is known for that.",
"Euler's method is fast, even for graphs with billions of nodes.",
"Real data is messier. Repeats can allow more than one path: these kay-mers spell two different sequences.",
"And sequencing errors create bulges, which assemblers must clean up.",
]
os.makedirs("v_dbg",exist_ok=True); durs=[]
for i,l in enumerate(lines):
    a,sr=k.create(l,voice="af_heart",speed=0.93,lang="en-us")
    sf.write(f"v_dbg/l{i}.wav",a,sr); durs.append(round(len(a)/sr,2))
rep=[("kay-mers","k-mers"),("kay-mer","k-mer"),("de Broin","de Bruijn"),("Abyss","ABySS"),("Soap de novo","SOAPdenovo"),("C C G","CCG"),("C C","CC"),("C G","CG"),("L minus k plus one","L − k + 1")]
disp=[]
for l in lines:
    for a,b in rep: l=l.replace(a,b)
    disp.append(l)
json.dump({"v_dbg":{"lines":disp,"durs":durs,"sr":sr}},open("tts.json","w"),indent=1)
print(durs,round(sum(durs),1), round(sum(durs)+0.25*14+0.4+2.6,1))
for d in disp: print(d)

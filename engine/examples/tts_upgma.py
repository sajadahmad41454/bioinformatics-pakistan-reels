import soundfile as sf, json, os
from kokoro_onnx import Kokoro
k=Kokoro("/home/claude/kokoro/kokoro-v1.0.onnx","/home/claude/kokoro/voices-v1.0.bin")
lines=[
"Five DNA sequences. How do you turn them into a family tree? One simple answer: U P G M A.",
"Unweighted pair group method with arithmetic mean, from Sokal and Michener, 1958.",
"Step one: count the differences between every pair. That's your distance matrix.",
"Step two: join the closest pair. A and B differ at one position, so their node sits at half that: zero point five.",
"Step three: update. The new group's distance is the average over its members. A B to C is three point five.",
"Repeat. C and D join at two, so at height one.",
"A B to C D averages four pairs: four point five. That beats C D to E at five, so they merge at two point two five.",
"E joins last, at seven. The root sits at three point five, the same distance from every tip.",
"That's the big assumption: a molecular clock, every lineage changing at the same rate. When rates differ, U P G M A can build the wrong tree. Neighbour joining does not assume a clock.",
"In SciPy, linkage with method average is U P G M A. Save this for your next phylogenetics class.",
]
os.makedirs("v_upgma",exist_ok=True); durs=[]
for i,l in enumerate(lines):
    a,sr=k.create(l,voice="af_heart",speed=1.0,lang="en-us")
    sf.write(f"v_upgma/l{i}.wav",a,sr); durs.append(round(len(a)/sr,2))
rep=[("U P G M A","UPGMA"),("zero point five","0.5"),("three point five","3.5"),("four point five","4.5"),("two point two five","2.25"),
     ("A B to C D","AB to CD"),("A B to C","AB to C"),("C D to E","CD to E"),("pair group method with arithmetic mean","Pair Group Method with Arithmetic mean"),
     ("join at two,","join at 2,"),("at five,","at 5,"),("height one","height 1"),("at seven","at 7"),("four pairs","4 pairs"),("Five DNA","5 DNA"),("one position","1 position"),("unweighted pair","Unweighted Pair")]
disp=[]
for l in lines:
    for a_,b_ in rep: l=l.replace(a_,b_)
    disp.append(l)
json.dump({"v_upgma":{"lines":disp,"durs":durs,"sr":sr}},open("tts.json","w"),indent=1)
print(durs,round(sum(durs),1), round(sum(durs)+0.25*9+0.4+2.6,1))
for d in disp: print(d)

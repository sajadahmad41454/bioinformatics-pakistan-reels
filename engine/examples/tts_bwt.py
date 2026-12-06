import soundfile as sf, json, os
from kokoro_onnx import Kokoro
M=os.environ.get("KOKORO_DIR","./")
k=Kokoro(M+"kokoro-v1.0.onnx",M+"voices-v1.0.bin")
lines=[
"How do aligners like B W A and Bowtie place millions of short reads on a huge genome so fast?",
"One key trick: the Burrows Wheeler transform.",
"Take a toy genome: A, C, A, T, A, C, A. Add a dollar sign to mark the end.",
"Now write every rotation. Move the first letter to the end, again and again.",
"Sort the rows alphabetically. The dollar sign counts as the smallest letter.",
"Read the last column, top to bottom. That is the transform.",
"Same letters, reshuffled, and it can be undone: the second A in the last column is the second A in the first column.",
"Hop row to row with that rule, and the text comes back, from the end.",
"It also lets us search. To find A, C, A, go backwards. Start with the rows beginning with A: four rows.",
"Next, C. Keep rows ending in C, and jump to their C rows. Two left.",
"Then A. Both still match. So A, C, A occurs twice, found by counting letters, not scanning the text.",
"This is the F M index. Bowtie used it to fit the human genome in about 1.3 gigabytes.",
"B W A uses the same backward search. Save this for your next alignment class.",
]
os.makedirs("v_bwt",exist_ok=True); durs=[]
for i,l in enumerate(lines):
    a,sr=k.create(l,voice="af_heart",speed=1.0,lang="en-us")
    sf.write(f"v_bwt/l{i}.wav",a,sr); durs.append(round(len(a)/sr,2))
rep=[("B W A","BWA"),("Burrows Wheeler","Burrows–Wheeler"),("F M index","FM index"),("A, C, A, T, A, C, A","ACATACA"),("A, C, A","ACA")]
disp=[]
for l in lines:
    for a_,b_ in rep: l=l.replace(a_,b_)
    disp.append(l)
json.dump({"v_bwt":{"lines":disp,"durs":durs,"sr":sr}},open("tts.json","w"),indent=1)
print(durs,round(sum(durs),1), round(sum(durs)+0.25*12+0.4+2.6,1))
for d in disp: print(d)

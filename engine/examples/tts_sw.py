import soundfile as sf, json, os
from kokoro_onnx import Kokoro
M=os.environ.get("KOKORO_DIR","./")
k=Kokoro(M+"kokoro-v1.0.onnx",M+"voices-v1.0.bin")
lines=[
"Needleman Wunsch aligns whole sequences. One tiny change makes it find just the best matching piece. What is it?",
"Stay till the end for the answer.",
"Often, two sequences match in just one region.",
"Smith and Waterman's fix, from 1981, finds the best local alignment.",
"Match plus one, mismatch minus one, gap minus one.",
"One sequence across the top, one down the side. The first row and column are all zeros.",
"Each cell takes the best of three moves.",
"C against G: every move gives minus one, yet this cell gets zero. Remember that.",
"Fill every cell, row by row.",
"The best score can sit anywhere. Here, it's four.",
"Trace back from it, and stop as soon as you reach a zero.",
"The result: G A T C over G A T C, score four. End to end, the global score is just zero.",
"For huge databases this is slow, so BLAST approximates it for speed.",
"So, what is the one tiny change?",
"A floor of zero. No cell drops below zero, so a bad stretch can't drag the score down, and the best piece can start fresh anywhere.",
]
os.makedirs("v_sw",exist_ok=True); durs=[]
for i,l in enumerate(lines):
    a,sr=k.create(l,voice="af_heart",speed=0.96,lang="en-us")
    sf.write(f"v_sw/l{i}.wav",a,sr); durs.append(round(len(a)/sr,2))
disp=[l.replace("Needleman Wunsch","Needleman–Wunsch").replace("G A T C over G A T C","GATC over GATC").replace("m times n","m × n") for l in lines]
json.dump({"v_sw":{"lines":disp,"durs":durs,"sr":sr}},open("tts.json","w"),indent=1)
print(durs,round(sum(durs),1), round(sum(durs)+0.15*14+0.15+0.9+2.0,1))

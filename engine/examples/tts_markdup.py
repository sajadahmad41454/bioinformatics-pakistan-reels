import soundfile as sf, json, os
from kokoro_onnx import Kokoro
M=os.environ.get("KOKORO_DIR","./")
k=Kokoro(M+"kokoro-v1.0.onnx",M+"voices-v1.0.bin")
lines=[
"PCR copies some DNA fragments, so the same molecule can be sequenced more than once.",
"Those copies are called duplicates. Today: marking them with SAM tools markdup.",
"Duplicates reuse evidence from one original molecule, and that can bias your results.",
"Copies align to the same place, so markdup compares positions and orientation of each read and its mate.",
"The official workflow: collate puts each read next to its mate. Fix mate, minus m, adds an m s tag, the mate score.",
"Then sort by position, and run markdup.",
"Our toy run: 14 read pairs. One fragment, at position 422, was sequenced three times.",
"Markdup keeps the copy with the highest base qualities, and flags the other two pairs.",
"Pair 14 even has a mismatch. Same positions, so it is still a duplicate.",
"Flagged reads get the duplicate bit, 1024: flag 99 becomes 1123.",
"Flag stat reports 4 duplicate reads. Add minus r to remove them: 28 reads become 24.",
"By default, duplicates are marked, not deleted. That is duplicate marking.",
]
os.makedirs("v_md",exist_ok=True); durs=[]
for i,l in enumerate(lines):
    a,sr=k.create(l,voice="af_heart",speed=0.96,lang="en-us")
    sf.write(f"v_md/l{i}.wav",a,sr); durs.append(round(len(a)/sr,2))
disp=[l.replace("SAM tools","SAMtools").replace("Fix mate, minus m,","fixmate -m").replace("m s tag","ms tag").replace("Flag stat","flagstat").replace("minus r","-r") for l in lines]
json.dump({"v_md":{"lines":disp,"durs":durs,"sr":sr}},open("tts.json","w"),indent=1)
print(durs,round(sum(durs),1), round(sum(durs)+0.2*11+0.4+2.6,1))

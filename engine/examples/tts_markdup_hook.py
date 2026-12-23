import soundfile as sf, json, os
from kokoro_onnx import Kokoro
M=os.environ.get("KOKORO_DIR","./")
k=Kokoro(M+"kokoro-v1.0.onnx",M+"voices-v1.0.bin")
lines=[
"One DNA molecule gets read three times. Is that three pieces of evidence, or just one?",
"Stay till the end for the answer.",
"PCR copies some fragments, so one molecule can be sequenced more than once.",
"Those copies are duplicates. Let's see how SAM tools markdup finds them.",
"Copies align to the same place, so markdup compares positions and orientation of each read and its mate.",
"The official workflow: collate pairs each read with its mate. Fix mate, minus m, adds an m s mate score tag.",
"Then sort by position, and run markdup.",
"Our toy run: 14 read pairs. One fragment, at position 422, was sequenced three times.",
"Markdup keeps the copy with the highest base qualities, and flags the other two pairs.",
"Flagged reads get bit 1024, so flag 99 becomes 1123.",
"Flag stat reports 4 duplicates. Minus r removes them: 28 reads become 24.",
"So, three reads from one molecule. Three pieces of evidence, or one?",
"Just one. They come from the same molecule, so only the best copy should count. That's what markdup does.",
]
os.makedirs("v_mdh",exist_ok=True); durs=[]
for i,l in enumerate(lines):
    a,sr=k.create(l,voice="af_heart",speed=0.96,lang="en-us")
    sf.write(f"v_mdh/l{i}.wav",a,sr); durs.append(round(len(a)/sr,2))
disp=[l.replace("SAM tools","SAMtools").replace("Fix mate, minus m,","fixmate -m").replace("m s mate","ms mate").replace("Flag stat","flagstat").replace("minus r","-r").replace("Minus r","-r") for l in lines]
json.dump({"v_mdh":{"lines":disp,"durs":durs,"sr":sr}},open("tts.json","w"),indent=1)
print(durs,round(sum(durs),1), round(sum(durs)+0.15*12+0.15+0.9+2.0,1))

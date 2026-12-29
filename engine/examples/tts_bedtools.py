import soundfile as sf, json, os
from kokoro_onnx import Kokoro
M=os.environ.get("KOKORO_DIR","./")
k=Kokoro(M+"kokoro-v1.0.onnx",M+"voices-v1.0.bin")
lines=['A gene runs from 100 to 200. A variant, from 200 to 201. Is the variant inside the gene?', 'Stay till the end for the answer.', 'Bed tools intersect finds overlaps between two sets of genomic features.', 'Both files are BED: chromosome, start, end, and a name.', 'Three genes in one file. Five one-base variants in the other.', 'Intersect, minus a variants, minus b genes, prints the shared part of each overlap.', 'Three hits. Add minus w a and minus w b to see which gene each one hits.', 'Var one is in gene A. Var three and var four are in gene B, var four on its very last base.', 'Minus v: only variants with no overlap. Var two and var five.', 'Swap the files and add minus c: variants per gene. One, two, zero.', 'So: gene 100 to 200, variant 200 to 201. Inside, or not?', 'Not inside. BED counts from zero and leaves the end base out. So the gene covers bases 100 to 199, and the variant is base 200.']
disp=['A gene runs from 100 to 200. A variant, from 200 to 201. Is the variant inside the gene?', 'Stay till the end for the answer.', 'bedtools intersect finds overlaps between two sets of genomic features.', 'Both files are BED: chromosome, start, end, and a name.', 'Three genes in one file. Five one-base variants in the other.', 'intersect -a variants -b genes prints the shared part of each overlap.', 'Three hits. Add -wa and -wb to see which gene each one hits.', 'var1 is in geneA. var3 and var4 are in geneB, var4 on its very last base.', '-v: only variants with no overlap. var2 and var5.', 'Swap the files and add -c: variants per gene. One, two, zero.', 'So: gene 100 to 200, variant 200 to 201. Inside, or not?', 'Not inside. BED counts from zero and leaves the end base out. So the gene covers bases 100 to 199, and the variant is base 200.']
os.makedirs("v_bt",exist_ok=True); durs=[]
for i,l in enumerate(lines):
    a,sr=k.create(l,voice="af_heart",speed=0.96,lang="en-us")
    sf.write(f"v_bt/l{i}.wav",a,sr); durs.append(round(len(a)/sr,2))
json.dump({"v_bt":{"lines":disp,"durs":durs,"sr":sr}},open("tts.json","w"),indent=1)
print(durs,round(sum(durs),1), round(sum(durs)+0.15*12+0.15+0.9+2.0,1))

import soundfile as sf, json, os
from kokoro_onnx import Kokoro
M="/home/claude/models/"
k=Kokoro(M+"kokoro-v1.0.onnx",M+"voices-v1.0.bin")
lines=[
"Your reads are aligned. Where does this sample differ from the reference? That is variant calling.",
"With B C F tools, it is one pipe. First, B C F tools m pileup.",
"It looks at the reads at every covered position, and computes genotype likelihoods.",
"Then B C F tools call makes the calls. Minus m: the default caller. Minus v: variant sites only.",
"Our toy run: a 1,000 base chromosome and 400 simulated reads.",
"m pileup scored 993 covered positions. Call kept just two.",
"At position 300, 26 reads show T, the reference base, and 20 show C.",
"About half and half. So the genotype is zero slash one: heterozygous.",
"At position 650, all 44 reads show A instead of G. Genotype: one slash one.",
"In G T, zero is the reference allele. One is the first alternate allele.",
"P L holds phred-scaled genotype likelihoods. The smallest value is the most likely.",
"B C F tools query then pulls out just the columns you need.",
"Pile up, call, read the genotypes. That is the core of variant calling.",
]
os.makedirs("v_bcf",exist_ok=True); durs=[]
for i,l in enumerate(lines):
    a,sr=k.create(l,voice="af_heart",speed=0.95,lang="en-us")
    sf.write(f"v_bcf/l{i}.wav",a,sr); durs.append(round(len(a)/sr,2))
disp=[l.replace("B C F tools m pileup","bcftools mpileup").replace("B C F tools","bcftools").replace("m pileup","mpileup").replace("Minus m:","-m:").replace("Minus v:","-v:").replace("zero slash one","0/1").replace("one slash one","1/1").replace("In G T,","In GT,").replace("1,000 base","1,000-base").replace("P L ","PL ").replace("Pile up","Pile up") for l in lines]
json.dump({"v_bcf":{"lines":disp,"durs":durs,"sr":sr}},open("tts.json","w"),indent=1)
print(durs,round(sum(durs),1), round(sum(durs)+0.2*12+0.4+2.6,1))
for d in disp: print(d)

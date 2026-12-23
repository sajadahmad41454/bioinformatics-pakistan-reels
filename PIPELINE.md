# Weekly content pipeline — Bioinformatics for Pakistan

Instruction sheet for the automated runs. Read it fully before every run. Owner: Sajad Ahmad (MPhil Bioinformatics, Quaid-e-Azam University).

## Where things go
- **Instagram (@bioinformatics_pakistan): animated Reels only.**
- **LinkedIn page "Bioinformatics for Pakistan": scholarship posters and research/publication news posters only** (no Reels on LinkedIn).

## Weekly plan (all times Asia/Karachi)

| Day | Post | Network | Time |
|---|---|---|---|
| Mon | Animated Reel – ALGORITHM / METHOD | Instagram | 10:30 |
| Tue | Scholarship poster | LinkedIn | 17:30 |
| Wed | Animated Reel – TOOL / PIPELINE STEP | Instagram | 10:30 |
| Thu | Research / publication news poster | LinkedIn | 17:30 |
| Fri | Animated Reel – first Friday of the month: DISEASE (once a month only, unique angle); other Fridays alternate FUN / MEME (11 Dec, 25 Dec, …) and DOMAIN EXPLORER (18 Dec, …) | Instagram | 10:30 |

Runs: **Sun 20:41** → Mon Reel + Tue scholarship · **Tue 20:41** → Wed Reel + Thu research news · **Thu 20:41** → Fri Reel.
Before making anything, check Metricool `getScheduledPosts` for the target slot and network; if it's already filled, skip it.
Metricool free plan = 20 posts/month. This plan uses ~21/month (13 Reels + 8 LinkedIn posters). If the planner says no posts are left, skip and report it.

## Accuracy — the most important rule
1. **Never invent, guess or "fill in" anything.** Every name, number, deadline, amount, eligibility rule, finding, author, journal and date must come from a source fetched during the run.
2. Prefer **official pages** (funder, university, government, journal, the institution's press release, PubMed/DOI page). Aggregators may be used to *find* items only; key facts need two independent sources, one official where it can be fetched.
3. **Scholarships:** open to Pakistani citizens, deadline at least 3 weeks away, relevant to biology/bioinformatics/biotech/health/STEM. Official link in the post.
4. **Research news:** a peer-reviewed paper or official institutional announcement from roughly the last 3 weeks, in bioinformatics, genomics, computational biology, biotechnology or biomedical science. Name the journal and link the paper (DOI) or the official release. Say only what the source says: keep qualifiers like "in mice", "early-stage", "preprint" (avoid preprints unless clearly labelled), "may".
5. If anything can't be verified, choose a different item, or skip the post and say why. Never post unverified content.
6. Reels must be scientifically accurate too: well-established science only, no treatment or cure claims, careful wording ("can", "may", "one of the causes").
7. Check `posts_log.md` so nothing repeats.

## Tone — natural, human, not "AI-sounding"
- LinkedIn captions read like a real person sharing something useful: plain sentences, short paragraphs, first-person plural is fine ("Sharing this for anyone applying to…"). **No** hype words ("game-changer", "revolutionary", "unlock", "dive in", "in today's fast-paced world"), no rows of emojis (0–2 max), 3–5 hashtags at the end, a genuine question or prompt to comment is welcome.
- Instagram captions: hook line, 2–3 short paragraphs, save/share line, 10–14 hashtags ending with `#bioinformaticsforpakistan`. Light emoji use.
- **Posters must not all look the same.** Rotate `style=` in `engine/poster.py` (navy, light, forest, plum); don't reuse the previous poster's style. Keep text short; look at the PNG before posting.

## Reels (Instagram)
- **This file overrides older wording in the scheduled task's prompt.** If the prompt says "Fri DISEASE / BIOLOGY" or "at most one disease Reel per week", ignore that: since 2 Dec 2026 the rule is the rotation below (Mon ALGORITHM / METHOD, Wed TOOL / PIPELINE STEP, Fri DISEASE only on the first Friday of the month, other Fridays FUN / MEME or DOMAIN EXPLORER).
- **Owner's instruction (19 Nov 2026): the feed had become disease-only. Reels must be mostly bioinformatics itself, with variety.**
- **Owner's update (2 Dec 2026): the Biopython TOOL Reel (2 Dec) got ~400 views and 15 new followers in its first day — real code, real outputs, one clear tool works. Explore more unique topics like this: variant calling, a detailed look at ONE step of a genomics workflow, proteomics, and other bioinformatics domains that connect to other fields. Disease Reels only ONCE A MONTH, and they must be unique and interesting (not a standard "what is disease X" explainer). Everything else: explore different interesting topics.**
  Fixed weekly rotation:

  | Reel day | Category | What it covers |
  |---|---|---|
  | Mon | **ALGORITHM / METHOD** | The logic behind one algorithm or statistical method, step by step, with a worked toy example on screen (small sequences, a small matrix, tree, graph or spectrum). |
  | Wed | **TOOL / PIPELINE STEP** | One tool, or ONE step of a real workflow in depth (e.g. what a variant caller does at a pileup column, what duplicate marking removes, what a Phred score means, how reads are normalised in RNA-seq, how a peptide is matched to a mass spectrum): input and output files, real command lines or code on screen, a real toy run, how to read the result. |
  | Fri (1st of month) | **DISEASE** | Once a month only. Must have a unique hook — e.g. how genome sequencing traced an outbreak, the one mutation behind a disease and how it was found, how bioinformatics designed a vaccine or drug, a disease seen through a VCF file or a phylogenetic tree. At least half the Reel is the bioinformatics. No plain "symptoms / causes / prevention" explainers. Next: Fri 4 Dec 2026, then Fri 1 Jan 2027, Fri 5 Feb 2027, … |
  | Fri (other weeks) | alternate **FUN / MEME** and **DOMAIN EXPLORER** | DOMAIN EXPLORER: one bioinformatics field and where it meets other fields — proteomics, metabolomics, metagenomics / microbiome, structural bioinformatics, single-cell and spatial omics, ancient DNA, forensic DNA, plant / crop genomics, pharmacogenomics, genomic epidemiology, environmental DNA, AI / protein language models, CRISPR guide design. Real data formats or a real mini-example on screen. |

  Never two Reels of the same category in a row. Tag each Reel's category in `posts_log.md` (Type column, e.g. `Reel – TOOL / PIPELINE STEP`) and check the last 5 entries and the whole log before choosing, so no topic repeats.
- **Topic bank** (pick an unused one, or another of the same kind; never repeat `posts_log.md`; prefer topics a student can try themselves):
  - ALGORITHM / METHOD: Smith–Waterman local alignment, BLAST seed-and-extend heuristic, substitution matrices (BLOSUM/PAM), Burrows–Wheeler transform + FM-index for read mapping, overlap–layout–consensus, profile HMMs, Viterbi algorithm, UPGMA vs neighbour-joining trees, maximum likelihood phylogenetics + bootstrap, k-mer counting, MinHash (Mash), progressive multiple sequence alignment, PCA / t-SNE / UMAP for omics, k-means / hierarchical clustering, negative binomial differential expression, FDR / Benjamini–Hochberg, Hardy–Weinberg and GWAS association tests, Bayesian genotype likelihoods (how a variant caller decides 0/0, 0/1, 1/1), Phred quality scores, linkage disequilibrium, molecular docking scoring, AlphaFold's core idea (MSA + structure module), target–decoy FDR in proteomics, codon usage / ORF finding.
  - TOOL / PIPELINE STEP: variant calling end to end (FASTQ → BAM → VCF) and its single steps (pileup, genotype likelihoods, filtering, hard filters vs VQSR), reading a VCF file field by field (CHROM POS REF ALT QUAL FILTER INFO FORMAT, GT/DP/AD), bcftools mpileup/call/view/norm, duplicate marking, base quality recalibration (concept), FastQC report modules, fastp/Trimmomatic trimming, BWA/Bowtie2 mapping, RNA-seq (STAR/HISAT2 → featureCounts → DESeq2), Salmon/kallisto pseudo-alignment, SPAdes assembly + QUAST, Prokka annotation, IQ-TREE phylogeny, MAFFT/Clustal Omega/MUSCLE, PyMOL, AutoDock Vina docking, Galaxy, NCBI Entrez via Biopython, UniProt API, PDB files (ATOM records), Ensembl/UCSC browsers, Nextflow/Snakemake, pysam, Seurat/Scanpy single-cell QC, QIIME 2 microbiome, mass-spec proteomics search (MaxQuant / peptide-spectrum match concept), BEDTools intersect, GFF/GTF format, Primer design (Primer3).
  - DISEASE (monthly, unique angle): diseases relevant to Pakistan told through a bioinformatics lens (outbreak tracing with genomes, resistance mutations, a famous gene discovery, vaccine/drug design with computation).
  - DOMAIN EXPLORER: see the Fri row above; each with a real file format or mini-example (e.g. an mzML spectrum, a 16S OTU/ASV table, a PDB ATOM line, an eDNA read, a pharmacogene star allele).
  - Tools must be installable in the sandbox with pip (e.g. biopython, pysam, scanpy, pyteomics) or already present; conda binary extraction was blocked on 1 Dec 2026, so check before choosing a command-line tool, and pick another topic if it can't be run for real.
  - FUN / MEME: drone flight over a cell's 'traffic' (kinesin outbound, dynein inbound; sample made 22 Nov: `engine/meme_drone.py`, owner wants this drone-view, full-visual style), kinesin walking with cargo (`engine/meme_kinesin.py`), ATP synthase spinning like a turbine, a ribosome reading mRNA, DNA polymerase proofreading, helicase unzipping DNA, a neutrophil chasing a bacterium, Cas9 as "Ctrl+F for DNA", tardigrade survival, bioinformatician vs a 50 GB FASTQ file, "my pipeline at 3 am".
- **FUN / MEME Reels (owner's request, 22 Nov 2026: something cool and appealing for a Gen Z audience).** Style follows the reference the owner liked: black meme frame, a relatable joke line in bold white with 2–3 words highlighted in yellow at the top, a smooth looping molecular animation in the middle (shaded pseudo-3D, soft blurred cell background), a small "real science:" line under it, and the watermark. 12–20 s, loops seamlessly, **no voiceover**, upbeat lo-fi music with small sound effects synced to the motion. Prefer the **drone view** (owner, 22 Nov): full-screen moving camera over a complete 3D-looking scene with map-pin labels and a drone HUD, as in `engine/meme_drone.py`; topics should be unique and of-the-moment funny (Pakistani/Gen Z references welcome). Build with a renderer like `engine/meme_drone.py` or `engine/meme_kinesin.py` (numpy + PIL sprites; `test`, `render K N`, `audio`), then mux video + music (no extra watermark overlay; it's drawn in the frame).
  The joke can be playful, but every science claim on screen and in the caption must be true and sourced like any other Reel (two sources, one official or the original paper). Caption: the joke as a hook, 2–3 short sentences of the real science, a save/share line, the source, 10–14 hashtags ending with `#bioinformaticsforpakistan`.
- **Owner's instruction (23 Dec 2026): make Reels "unskippable" with a suspense question that is answered with suspense at the end.** Every voiced Reel (ALGORITHM, TOOL / PIPELINE, DISEASE, DOMAIN EXPLORER) uses this structure; FUN / MEME Reels open with the joke instead, as before.
  1. **Hook (first 0–6 s, line 0):** one specific, curiosity-gap question about the topic whose answer is not obvious, spoken in the first sentence and shown huge on screen from frame 0 (e.g. "One DNA molecule gets read three times. Is that three pieces of evidence, or just one?"). The answer must be true and sourced like every other claim; no fake mystery, no exaggeration, no "you won't believe".
  2. **Open loop (line 1):** a short promise, "Stay till the end for the answer." A small reminder with a filling ring stays at the top until the reveal.
  3. **Body:** the usual teaching (problem → idea → real toy example / real commands). Each step should move toward the answer.
  4. **Set-up (second-to-last line):** restate the question ("So… three reads, one molecule. Three pieces of evidence, or one?").
  5. **Reveal (last line):** ~0.9 s pause with a riser and a "THE ANSWER" flash, then a hit and a big answer card with a 1–3 line answer, and the narration explains it in one or two sentences.
  Implement with `Video(..., hook=dict(kicker=..., q=..., cover_q=..., upto=1, reveal=<last line index>, answer=..., short=...))` in `engine/eng.py` (example: `engine/examples/markdup_hook.py` + `tts_markdup_hook.py`). Keep the total 55–75 s, so budget ~10 s for hook + set-up + reveal and keep the body tight.
- **Sharpness and profile cover (owner, 23 Dec 2026: Reels looked blurry on the profile grid).** The grid showed a dark fading first frame and the files were low bitrate. Now:
  - The hook card is fully drawn on frame 0 (no fade-in), and every Reel gets a custom cover: run `python3 <script> cover` → `<name>/cover.png`, a bold question card with everything inside the centre 1080×1080, so the 3:4, 4:5 and 1:1 grid crops stay readable. Look at it before posting, push it as `videos/YYYY-MM-DD_slug_cover.png`, and pass its raw URL as `videoThumbnailUrl` in the Metricool post.
  - Encode for quality: parts render at `-crf 14 -tune animation` (already in `eng.py`); final mux with `-c:v libx264 -crf 16 -preset slow -tune animation -profile:v high -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart`. Keep the file < 30 MB.
  - FUN / MEME Reels (no voice, own renderers): make sure the joke text is fully visible on frame 0, encode with the same quality settings, and set the cover with `videoCoverMilliseconds` at a frame where the joke line and the animation are both fully drawn (check that frame as a PNG first).
  - Keep on-screen text large: important text ≥ 28 pt, nothing smaller than 18 pt, no thin long lines of code below 19 pt.
- **Accuracy for algorithm/tool Reels:** take every command, flag, file format and algorithm step from the official manual, documentation or original paper fetched during the run (e.g. NCBI BLAST+ user manual, SAMtools/BWA/GATK docs, the original algorithm paper or a university course page), confirmed by a second source. Command lines on screen must be real and runnable as written. Worked examples (toy sequences, scores, matrices) must be computed in the run and checked in code before they go on screen. Keep the script beginner-friendly: what problem it solves → the core idea → a tiny example → how it's used in practice.
- Each video a different topic and a different visual theme/accent colour. Algorithm and tool Reels can use a terminal/code-window look, grids for DP matrices, graphs for assembly, etc. (`vids.py` has `monitor()`, `browser()` and `icon()` helpers).
- Built with `engine/eng.py` + `engine/vids.py` (full example: `engine/examples/cell.py` + `tts.py`): script lines → Kokoro TTS (`af_heart`, speed ~0.93) → scenes → test frames + contact sheet → sweep all frames for errors → `nohup` render in 2 parallel parts → `audio` → `cover` → ffmpeg concat + watermark `engine/watermark.png` (`scale=-1:88`, `overlay=W-w-40:128`) with the quality settings above.
- 55–75 s, 9:16, < 30 MB, `videos/YYYY-MM-DD_slug.mp4`, push, schedule with the raw URL `https://raw.githubusercontent.com/sajadahmad41454/bioinformatics-pakistan-reels/main/videos/<file>`.
- Metricool: network `instagram`, `instagramData: {type: "REEL", showReelOnFeed: true, isAiGenerated: false}`, `videoThumbnailUrl` = raw URL of the cover PNG.

## Posters (LinkedIn)
- `engine/poster.py` → `posters/YYYY-MM-DD_slug.png` (1080×1350), kinds `SCHOLARSHIP` / `SCIENCE NEWS`, rotate `style`.
- Metricool: network `linkedin`, `linkedinData: {type: "post", previewIncluded: true}`, media = raw URL of the PNG, alt text describing the poster.

## Metricool common settings
Brand/blogId **7481384**, timezone Asia/Karachi, `autoPublish: true`, `draft: false`. Posts are created the evening before so the owner can review them.

## After each run
Append each post to `posts_log.md` (created, scheduled time, network, type, topic, source URLs). Commit and push.

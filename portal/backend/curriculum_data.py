"""Complete 10-Course, 80-Chapter, 240-Lesson Scientific Curriculum for Q-Cancer Intelligence."""

from typing import Any, Dict, List, Tuple


def _build_course(
    cid: str,
    title: str,
    category: str,
    level: str,
    duration: str,
    instructor: str,
    description: str,
    diagram_type: str,
    sim_id: int,
    chapters: List[Tuple[str, List[Tuple[str, str, str, str, str]]]],
) -> Dict[str, Any]:
    lessons = []
    for ch_idx, (ch_title, ch_lessons) in enumerate(chapters, start=1):
        for l_idx, (l_title, content, check_q, check_a, reading) in enumerate(ch_lessons, start=1):
            lessons.append({
                "id": f"L-{cid.split('-')[1]}-{(ch_idx - 1) * 3 + l_idx}",
                "module": ch_idx,
                "module_title": f"Chapter {ch_idx}: {ch_title}",
                "title": f"{ch_idx}.{l_idx} {l_title}",
                "duration_min": 20,
                "objectives": [
                    f"Understand {l_title.lower()} in {title}",
                    f"Apply {ch_title.lower()} concepts to cancer & computational research",
                ],
                "content": content,
                "diagram_type": diagram_type,
                "diagram_caption": f"{ch_title} — {l_title} (Educational Diagram)",
                "sim_id": sim_id,
                "examples": f"Applied in Q-Cancer Intelligence ({cid}) research workflows.",
                "check_q": check_q,
                "check_options": [check_a, "Unrelated cellular process", "Not applicable in this context"],
                "check_a": check_a,
                "check_explanation": f"Correct: {check_a}.",
                "further_reading": reading,
            })
    return {
        "id": cid,
        "title": title,
        "category": category,
        "level": level,
        "duration": duration,
        "instructor": instructor,
        "description": description,
        "lessons": lessons,
    }


STUDENT_CURRICULUM: List[Dict[str, Any]] = [
    _build_course(
        "CRS-01",
        "Molecular Biology and DNA Fundamentals",
        "SCIENTIFIC FOUNDATIONS",
        "Beginner",
        "8 weeks",
        "Q-Cancer Curriculum Team",
        "Biological foundations of DNA, genes, chromosomes, RNA, proteins, and genetic variation.",
        "helix",
        2,
        [
            ("Introduction to Molecular Biology", [
                ("What is Molecular Biology?", "Molecular biology investigates how biological macromolecules—DNA, RNA, and proteins—store, transmit, and execute genetic information inside cells.", "What does molecular biology primarily study?", "Macromolecules (DNA, RNA, proteins)", "Alberts et al., Molecular Biology of the Cell"),
                ("Cell Structure and Organization", "Eukaryotic cells compartmentalize functions into membrane-bound organelles, including the nucleus, mitochondria, and ribosomes.", "Which organelle synthesizes proteins?", "Ribosome", "NCBI Bookshelf: The Cell"),
                ("Relationship Between Cells, Nucleus and Genetic Material", "The nucleus houses chromosomal DNA, protecting it while regulating transcription through nuclear pores.", "Where is primary genomic DNA housed in eukaryotes?", "Nucleus", "Lodish et al., Molecular Cell Biology"),
            ]),
            ("DNA Structure and Chemistry", [
                ("Introduction to DNA", "Deoxyribonucleic acid (DNA) is a double-stranded polymer that stores heritable genetic instructions.", "What is the full name of DNA?", "Deoxyribonucleic acid", "Watson & Crick (1953)"),
                ("Nucleotides and Nitrogenous Bases", "Each DNA nucleotide contains a deoxyribose sugar, a 5' phosphate group, and a nitrogenous base (A, T, G, or C).", "Which are the two purine bases?", "Adenine and Guanine", "Chargaff's Rules"),
                ("Double Helix and Complementary Base Pairing", "Adenine pairs with Thymine via 2 hydrogen bonds; Guanine pairs with Cytosine via 3 hydrogen bonds.", "How many hydrogen bonds form between G and C?", "3", "NHGRI DNA Fact Sheet"),
            ]),
            ("Chromosomes, Genes and Genome", [
                ("Chromosome Structure and Organization", "DNA wraps around histone octamers to form nucleosomes and condenses into chromosomes with p-arms, q-arms, centromeres, and telomeres.", "What structure joins sister chromatids?", "Centromere", "NHGRI Chromosome Glossary"),
                ("Genes and Genetic Information", "Genes are functional DNA segments with promoters, exons, and introns encoding RNA or protein products.", "Which regions remain in mature mRNA?", "Exons", "ENCODE Project"),
                ("Genome and Human Genetic Variation", "The haploid human genome spans ~3.1 billion base pairs and ~20,000 protein-coding genes.", "Approximately how many base pairs are in the haploid human genome?", "3.1 billion", "Human Genome Project"),
            ]),
            ("DNA Replication", [
                ("Introduction to DNA Replication", "DNA replication is semiconservative: each daughter helix retains one parental strand and one newly synthesized strand.", "What is the mode of DNA replication?", "Semiconservative", "Meselson & Stahl (1958)"),
                ("Helicase, Primase and DNA Polymerase", "Helicase unwinds DNA, primase lays RNA primers, and DNA polymerase synthesizes new DNA 5' to 3'.", "Which enzyme unwinds the DNA double helix?", "Helicase", "Kunkel (2004)"),
                ("Leading and Lagging Strands", "The leading strand is synthesized continuously; the lagging strand is synthesized discontinuously as Okazaki fragments.", "Why does the lagging strand form Okazaki fragments?", "DNA polymerase only synthesizes 5' to 3'", "Okazaki et al. (1968)"),
            ]),
            ("RNA and Transcription", [
                ("Structure and Types of RNA", "RNA is single-stranded, contains ribose sugar, and uses Uracil (U) instead of Thymine (T).", "Which base replaces Thymine in RNA?", "Uracil", "NCBI RNA Overview"),
                ("Transcription and RNA Polymerase", "RNA polymerase binds promoters and synthesizes mRNA 5' to 3' complementary to the DNA template.", "Which enzyme synthesizes mRNA?", "RNA Polymerase", "Cramer (2019)"),
                ("RNA Processing and mRNA", "Eukaryotic pre-mRNA undergoes 5' capping, 3' polyadenylation, and intron splicing by the spliceosome.", "Which complex removes introns?", "Spliceosome", "Will & Luhrmann (2011)"),
            ]),
            ("Translation and Protein Synthesis", [
                ("Ribosomes and the Genetic Code", "The genetic code is read in 3-nucleotide codons; AUG is the start codon and UAA/UAG/UGA are stop codons.", "Which codon is the universal start codon?", "AUG", "Nirenberg & Matthaei (1961)"),
                ("Codons, Anticodons and tRNA", "Transfer RNA (tRNA) carries amino acids and pairs its anticodon with mRNA codons inside the ribosome.", "Which molecule carries amino acids to the ribosome?", "tRNA", "Ramakrishnan (2002)"),
                ("Translation and Protein Formation", "Ribosomes catalyze peptide bonds to form polypeptides that fold into functional 3D proteins.", "What bond links amino acids in a polypeptide?", "Peptide bond", "Anfinsen (1973)"),
            ]),
            ("Mutations and Genetic Variation", [
                ("Introduction to Genetic Mutations", "Mutations are heritable or somatic changes in DNA sequence arising from replication errors or environmental damage.", "Can somatic mutations arise during a lifetime?", "Yes", "Stratton et al. (2009)"),
                ("Substitution, Insertion and Deletion", "Substitutions replace a single base; insertions and deletions add or remove nucleotides, potentially shifting the reading frame.", "Which indel preserves the reading frame?", "Multiples of 3 nucleotides", "COSMIC Database"),
                ("Mutation Effects on Proteins", "Point mutations can be silent, missense, or nonsense (premature stop codon).", "Which mutation introduces a premature stop codon?", "Nonsense mutation", "COSMIC Glossary"),
            ]),
            ("Applications of Molecular Biology", [
                ("Molecular Biology in Biotechnology", "PCR and DNA sequencing enable targeted amplification and reading of nucleic acid sequences.", "What does PCR stand for?", "Polymerase Chain Reaction", "Mullis et al."),
                ("Molecular Biology in Cancer Research", "Molecular profiling identifies genetic and epigenetic alterations associated with tumor biology.", "Are Q-Cancer models clinically validated?", "No, exploratory research only", "Q-Cancer Stage 06.2.5"),
                ("Introduction to Molecular Biomarkers", "Molecular biomarkers are measurable biological indicators investigated in research cohorts.", "Can DNA methylation alone diagnose cancer clinically?", "No", "NCI Biomarker Definitions"),
            ]),
        ],
    ),
    _build_course(
        "CRS-02",
        "Epigenetics and DNA Methylation",
        "SCIENTIFIC FOUNDATIONS",
        "Intermediate",
        "8 weeks",
        "Q-Cancer Curriculum Team",
        "How epigenetic modifications regulate gene expression and how DNA methylation patterns are investigated in cancer research.",
        "nucleotide",
        2,
        [
            ("Introduction to Epigenetics", [
                ("What is Epigenetics?", "Epigenetics studies heritable changes in gene activity that do not alter the underlying DNA sequence.", "Does epigenetics change the DNA sequence?", "No", "Feinberg (2018)"),
                ("Genetics vs Epigenetics", "Genetics involves sequence variants; epigenetics involves reversible chemical marks on DNA and histones.", "Are epigenetic marks reversible?", "Yes", "Allis & Jenuwein (2016)"),
                ("Major Epigenetic Mechanisms", "Major mechanisms include DNA methylation, histone modification, and non-coding RNA regulation.", "Name one major epigenetic mechanism.", "DNA methylation", "Roadmap Epigenomics"),
            ]),
            ("Chromatin and Epigenetic Regulation", [
                ("Chromatin Organization", "Chromatin packages DNA with histone proteins inside the nucleus.", "What is the complex of DNA and histones called?", "Chromatin", "Alberts et al."),
                ("Histones and Nucleosomes", "A nucleosome consists of ~147 bp of DNA wrapped around a histone octamer.", "How many histone proteins form the core octamer?", "8", "Luger et al. (1997)"),
                ("Euchromatin and Heterochromatin", "Euchromatin is loosely packed and transcriptionally active; heterochromatin is condensed and silent.", "Which chromatin state is transcriptionally active?", "Euchromatin", "NHGRI"),
            ]),
            ("DNA Methylation Fundamentals", [
                ("What is DNA Methylation?", "DNA methylation adds a methyl group (-CH3) to the 5-carbon of cytosine, forming 5-methylcytosine.", "Which base is methylated in mammalian DNA?", "Cytosine", "Bird (2002)"),
                ("CpG Dinucleotides and CpG Islands", "CpG islands are CpG-rich regions often located near gene promoters.", "Where are CpG islands commonly located?", "Near gene promoters", "Gardiner-Garden & Frommer"),
                ("DNA Methyltransferases", "DNMT1 maintains methylation during replication, while DNMT3A/3B establish de novo methylation.", "Which enzyme maintains methylation after replication?", "DNMT1", "Bestor (2000)"),
            ]),
            ("Methylation Patterns", [
                ("Promoter Methylation", "Methylation of promoter CpG islands typically represses transcription.", "What effect does promoter hypermethylation usually have?", "Transcriptional repression", "Jones (2012)"),
                ("Hypermethylation", "Hypermethylation refers to increased methylation at specific CpG sites compared to reference controls.", "What is hypermethylation?", "Increased methylation at CpG sites", "Esteller (2008)"),
                ("Hypomethylation", "Hypomethylation refers to loss of methylation, often observed globally across repetitive elements in cancer.", "What is hypomethylation?", "Loss of DNA methylation", "Ehrlich (2009)"),
            ]),
            ("DNA Methylation and Gene Expression", [
                ("Gene Expression Regulation", "Epigenetic marks control chromatin accessibility for transcription factors.", "How does methylation affect transcription factor binding?", "Often blocks binding", "Yin et al. (2017)"),
                ("Methylation and Transcription", "Unmethylated promoters allow RNA Polymerase II recruitment; methylated promoters recruit MBD repressors.", "Which proteins bind methylated CpGs?", "Methyl-CpG-binding domain (MBD) proteins", "Bird (2002)"),
                ("Epigenetic Gene Silencing", "Promoter hypermethylation can silence tumor suppressor genes without any DNA mutation.", "Can methylation silence a gene without mutating it?", "Yes", "Baylin & Jones (2016)"),
            ]),
            ("Epigenetic Alterations in Cancer", [
                ("Cancer-Associated Hypermethylation", "Focal hypermethylation at tumor suppressor promoters is a hallmark of many cancers.", "Which genes are often silenced by hypermethylation?", "Tumor suppressor genes", "Esteller (2008)"),
                ("Global Hypomethylation", "Global hypomethylation can contribute to genomic instability.", "What can global hypomethylation promote?", "Genomic instability", "Ehrlich (2009)"),
                ("Epigenetic Changes and Tumor Biology", "Epigenetic plasticity contributes to tumor heterogeneity and adaptation.", "Do epigenetic changes contribute to tumor heterogeneity?", "Yes", "Flavahan et al. (2017)"),
            ]),
            ("DNA Methylation Measurement", [
                ("Bisulfite Conversion", "Sodium bisulfite converts unmethylated C to U while 5-methylcytosine remains C.", "What does bisulfite convert unmethylated cytosine into?", "Uracil", "Frommer et al. (1992)"),
                ("Methylation-Specific PCR", "MSP uses primers specific for methylated or unmethylated bisulfite-converted DNA.", "What does MSP stand for?", "Methylation-Specific PCR", "Herman et al. (1996)"),
                ("DNA Methylation Microarrays and Sequencing", "Illumina 450K/EPIC arrays and WGBS/BSMAP sequencing quantify CpG methylation genome-wide.", "Which array platforms are used in GSE148663 and GSE214344?", "Illumina 450K and EPIC", "Q-Cancer Stage 02"),
            ]),
            ("Computational DNA Methylation Research", [
                ("Beta Values and Methylation Matrices", "Beta = M / (M + U + 100) ranges from 0 to 1.", "What is the range of methylation beta-values?", "0 to 1", "Du et al. (2010)"),
                ("CpG Feature Analysis", "High-dimensional CpG matrices require fold-safe feature selection to avoid leakage.", "Where must feature selection be fitted?", "Inside training folds only", "Q-Cancer Stage 03"),
                ("Methylation Data Visualization", "Heatmaps, PCA, and beta-value distributions reveal technical and biological variation.", "Are educational methylation simulations real patient data?", "No, illustrative only", "Q-Cancer Guidelines"),
            ]),
        ],
    ),
    _build_course(
        "CRS-03",
        "Cancer Biology",
        "SCIENTIFIC FOUNDATIONS",
        "Intermediate",
        "8 weeks",
        "Q-Cancer Curriculum Team",
        "Cancer development, molecular changes, tumor biology, and the role of biomarkers in cancer research.",
        "cell",
        1,
        [
            ("Introduction to Cancer", [
                ("What is Cancer?", "Cancer is a group of diseases characterized by uncontrolled cell proliferation and potential spread.", "What characterizes cancer?", "Uncontrolled cell proliferation", "Hanahan & Weinberg (2011)"),
                ("Normal Cells vs Cancer Cells", "Normal cells obey growth-inhibitory signals and apoptosis; cancer cells evade them.", "What is programmed cell death called?", "Apoptosis", "Kerr et al. (1972)"),
                ("Benign and Malignant Tumors", "Benign tumors remain localized; malignant tumors can invade surrounding tissues and metastasize.", "Which tumor type can metastasize?", "Malignant", "NCI Dictionary"),
            ]),
            ("Cell Cycle and Cell Division", [
                ("Cell Cycle Fundamentals", "The eukaryotic cell cycle consists of G1, S (DNA synthesis), G2, and M (mitosis).", "In which phase is DNA replicated?", "S phase", "Alberts et al."),
                ("Cell Cycle Checkpoints", "G1/S, G2/M, and spindle checkpoints verify DNA integrity before division.", "What do cell cycle checkpoints verify?", "DNA integrity", "Hartwell & Weinert (1989)"),
                ("Uncontrolled Cell Proliferation", "Loss of checkpoint control allows damaged cells to divide continuously.", "What happens when checkpoints fail?", "Damaged cells divide", "Weinberg, Biology of Cancer"),
            ]),
            ("Cancer Development", [
                ("Tumor Initiation", "Tumor initiation begins with a genetic or epigenetic alteration conferring a growth advantage.", "What starts tumor initiation?", "A driver alteration", "Vogelstein et al. (2013)"),
                ("Tumor Progression", "Clonal evolution accumulates additional alterations during tumor progression.", "What drives tumor progression?", "Clonal evolution", "Nowell (1976)"),
                ("Tumor Microenvironment", "Tumors interact with immune cells, fibroblasts, and blood vessels in the microenvironment.", "Name one component of the tumor microenvironment.", "Immune cells", "Hanahan & Weinberg (2011)"),
            ]),
            ("Genetic Alterations in Cancer", [
                ("Oncogenes", "Oncogenes are mutated or overexpressed proto-oncogenes that drive cell proliferation.", "How do oncogenes affect cell growth?", "Drive proliferation", "Bishop (1987)"),
                ("Tumor Suppressor Genes", "Tumor suppressor genes (e.g., TP53, RB1) restrain growth and are often inactivated in cancer.", "Give an example of a tumor suppressor gene.", "TP53", "Knudson (1971)"),
                ("DNA Damage and Repair", "Defects in mismatch repair or homologous recombination accelerate mutation accumulation.", "What happens when DNA repair fails?", "Mutations accumulate", "Lord & Ashworth (2012)"),
            ]),
            ("Epigenetics in Cancer", [
                ("Cancer-Associated DNA Methylation", "Cancer cells exhibit focal promoter hypermethylation and global hypomethylation.", "What are the two main methylation changes in cancer?", "Focal hypermethylation and global hypomethylation", "Baylin & Jones (2016)"),
                ("Epigenetic Gene Silencing", "Silencing of repair genes like MLH1 can mimic genetic mutations.", "Can epigenetic silencing mimic a mutation?", "Yes", "Esteller (2008)"),
                ("Interaction of Genetic and Epigenetic Alterations", "Genetic and epigenetic changes cooperate during tumorigenesis.", "Do genetic and epigenetic alterations interact?", "Yes", "Flavahan et al. (2017)"),
            ]),
            ("Cancer Classification", [
                ("Major Cancer Types", "Carcinomas, sarcomas, leukemias, and lymphomas arise from different tissue lineages.", "Which cancer type arises from epithelial cells?", "Carcinoma", "NCI Classification"),
                ("Cancer Subtypes", "Molecularly distinct subtypes (e.g., TNBC in breast cancer) have different biological profiles.", "What does TNBC stand for?", "Triple-Negative Breast Cancer", "Perou et al. (2000)"),
                ("Molecular Classification Concepts", "Gene expression and methylation profiles help stratify cancer subtypes in research.", "What data types support molecular classification?", "Expression and methylation", "TCGA Research Network"),
            ]),
            ("Cancer Biomarkers", [
                ("Introduction to Biomarkers", "A biomarker is a biological molecule that indicates a normal or pathogenic process.", "What is a biomarker?", "A measurable biological indicator", "FDA-NIH BEST"),
                ("Molecular Biomarkers", "DNA mutations, methylation patterns, and proteins are studied as molecular biomarkers.", "Give an example of a molecular biomarker.", "DNA methylation", "Ludwig & Weinstein (2005)"),
                ("Biomarker Discovery and Validation", "Candidate biomarkers require independent external validation before clinical use.", "Is internal cross-validation sufficient for clinical validation?", "No", "Pepe et al. (2001)"),
            ]),
            ("Molecular Cancer Research", [
                ("Cancer Genomics", "Large-scale sequencing projects catalog somatic mutations across tumor types.", "Name a major cancer genomics consortium.", "TCGA", "TCGA"),
                ("Cancer Epigenomics", "Epigenomic profiling maps DNA methylation and chromatin states in tumors and cfDNA.", "What does cancer epigenomics study?", "Methylation and chromatin", "Roadmap Epigenomics"),
                ("Computational Cancer Research", "ML and QML models are explored on public datasets under strict reproducibility rules.", "Are Q-Cancer models clinically validated?", "No", "Q-Cancer Stage 06.2.5"),
            ]),
        ],
    ),
    _build_course(
        "CRS-04",
        "Cell-Free DNA and Liquid Biopsy",
        "SCIENTIFIC FOUNDATIONS",
        "Intermediate",
        "8 weeks",
        "Q-Cancer Curriculum Team",
        "Cell-free DNA, circulating tumor DNA, plasma-based research, liquid biopsy, and methylation profiling.",
        "central_dogma",
        8,
        [
            ("Introduction to cfDNA", [
                ("What is Cell-Free DNA?", "Cell-free DNA (cfDNA) consists of short DNA fragments circulating outside cells in blood plasma.", "Where is cfDNA found?", "Blood plasma", "Mandel & Metais (1948)"),
                ("Sources of Circulating DNA", "cfDNA is released primarily through apoptosis, necrosis, and active secretion.", "What is a primary release mechanism for cfDNA?", "Apoptosis", "Jahr et al. (2001)"),
                ("cfDNA Characteristics", "Healthy cfDNA fragments peak around ~167 bp, corresponding to nucleosome-protected DNA.", "What is the typical peak size of cfDNA?", "167 bp", "Lo et al. (2010)"),
            ]),
            ("Circulating Tumor DNA", [
                ("What is ctDNA?", "Circulating tumor DNA (ctDNA) is the tumor-derived fraction of cfDNA.", "What does ctDNA stand for?", "Circulating tumor DNA", "Diaz & Bardelli (2014)"),
                ("cfDNA vs ctDNA", "Most cfDNA comes from normal hematopoietic cells; ctDNA may be a small fraction.", "Which cells contribute most normal cfDNA?", "Hematopoietic cells", "Snyder et al. (2016)"),
                ("Tumor-Derived Molecular Signals", "ctDNA carries tumor-specific mutations and methylation signatures.", "What molecular signals can ctDNA carry?", "Mutations and methylation", "Wan et al. (2017)"),
            ]),
            ("Liquid Biopsy", [
                ("Liquid Biopsy Fundamentals", "Liquid biopsy analyzes biomarkers in biofluids such as blood plasma.", "What biofluid is most commonly used in liquid biopsy?", "Blood plasma", "Alix-Panabieres & Pantel"),
                ("Tissue Biopsy vs Liquid Biopsy", "Liquid biopsy is minimally invasive; tissue biopsy directly samples tumor architecture.", "Which method is minimally invasive?", "Liquid biopsy", "Siravegna et al. (2017)"),
                ("Applications and Research Limitations", "Low ctDNA fraction and pre-analytical variability remain key research challenges.", "Is cfDNA research a clinically validated diagnostic tool in Q-Cancer?", "No", "Q-Cancer Guidelines"),
            ]),
            ("Sample Collection and Processing", [
                ("Blood Plasma and Serum", "Plasma is preferred over serum for cfDNA because clotting in serum releases leukocyte genomic DNA.", "Why is plasma preferred over serum for cfDNA?", "Serum contains leukocyte DNA from clotting", "Q-Cancer Stage 06.1.8"),
                ("Sample Handling and Storage", "Double centrifugation and Streck/EDTA tubes minimize leukocyte lysis.", "What does double centrifugation prevent?", "Leukocyte DNA contamination", "Meddeb et al. (2019)"),
                ("DNA Extraction Concepts", "Magnetic-bead or silica-column kits isolate short cfDNA fragments.", "What is isolated during cfDNA extraction?", "Short DNA fragments", "QIAGEN cfDNA Handbook"),
            ]),
            ("cfDNA Analytical Methods", [
                ("Bisulfite Sequencing", "Bisulfite sequencing reads single-base methylation across cfDNA fragments.", "What does bisulfite sequencing measure?", "DNA methylation", "Frommer et al. (1992)"),
                ("Targeted Sequencing", "Targeted panels enrich specific genomic regions for deeper coverage.", "Why use targeted sequencing?", "Higher coverage at lower cost", "Newman et al. (2014)"),
                ("Methylation Profiling", "Methylation profiling of cfDNA is used in multi-cancer research studies like EpiPanGI Dx.", "Which GEO dataset is EpiPanGI Dx?", "GSE149438", "Q-Cancer Stage 06.2"),
            ]),
            ("cfDNA Data Characteristics", [
                ("Fragment Size Distribution", "ctDNA fragments are often slightly shorter (~145 bp) than normal cfDNA (~167 bp).", "Are ctDNA fragments typically shorter or longer than normal cfDNA?", "Shorter", "Underhill et al. (2016)"),
                ("Sequencing Coverage", "In GSE149438, regional bins require eff_CT_count >= 4 for reliable methylation estimation.", "What coverage threshold is used in GSE149438?", "eff_CT_count >= 4", "Q-Cancer Stage 06.2.2"),
                ("Methylation Patterns in cfDNA", "Tissue-of-origin methylation patterns help distinguish biological sources.", "What do tissue-of-origin patterns reflect?", "Cell type of origin", "Moss et al. (2018)"),
            ]),
            ("Computational cfDNA Analysis", [
                ("Raw Sequencing Data", "FASTQ reads are trimmed and aligned using bisulfite-aware aligners like BSMAP.", "Which aligner was used for GSE149438?", "BSMAP", "Xi & Li (2009)"),
                ("Methylation Matrix Construction", "CpG sites are aggregated into 1 Mb genomic bins (115 features in GSE149438).", "How many regional features are in GSE149438?", "115", "Q-Cancer Stage 06.2.2"),
                ("Quality Control and Feature Extraction", "QC filters low-coverage regions and prevents cross-fold data leakage.", "When must feature selection occur?", "Inside training folds", "Q-Cancer Stage 06.2.2.6"),
            ]),
            ("Applications and Limitations", [
                ("Multi-Cancer Research Concepts", "GSE149438 includes 6 GI cancer types (PDAC, ESCC, HCC, CRC, GC, EAC) and controls.", "How many GI cancer types are in GSE149438?", "6", "Q-Cancer Stage 06.2"),
                ("Cancer-Type Classification Research", "Exploratory ML models evaluate cancer-vs-normal and subtype signals.", "What is the GSE149438 sample count?", "300", "Q-Cancer Stage 06.2"),
                ("Scientific and Clinical Validation Limitations", "Small cohorts and lack of external validation preclude clinical claims.", "Are Q-Cancer cfDNA models clinically validated?", "No", "Q-Cancer Stage 06.3"),
            ]),
        ],
    ),
    _build_course(
        "CRS-05",
        "Genomic Data Science and Research Literacy",
        "SCIENTIFIC FOUNDATIONS",
        "Intermediate",
        "8 weeks",
        "Q-Cancer Curriculum Team",
        "How to discover, inspect, qualify, and interpret genomic research datasets.",
        "chromosome",
        3,
        [
            ("Introduction to Genomics Data", [
                ("What is Genomics?", "Genomics studies the structure, function, and evolution of entire genomes.", "What does genomics study?", "Entire genomes", "NHGRI"),
                ("Genomics vs Epigenomics", "Genomics examines DNA sequence; epigenomics examines chemical modifications.", "What is the focus of epigenomics?", "Chemical modifications on DNA/histones", "Roadmap Epigenomics"),
                ("Genomic Research Data Types", "Common modalities include microarray beta-values and bisulfite sequencing counts.", "Name two methylation data modalities.", "Microarrays and bisulfite sequencing", "Q-Cancer Stage 02"),
            ]),
            ("Public Genomic Databases", [
                ("NCBI Introduction", "NCBI hosts public biomedical databases including GEO, PubMed, and GenBank.", "What organization hosts GEO?", "NCBI", "NCBI"),
                ("GEO Database", "Gene Expression Omnibus (GEO) archives public functional genomics datasets.", "What does GEO stand for?", "Gene Expression Omnibus", "Barrett et al. (2013)"),
                ("Understanding GEO Accession Numbers", "GSE denotes a Series (study), GSM denotes a Sample, and GPL denotes a Platform.", "What does GSM denote?", "A single GEO Sample", "NCBI GEO"),
            ]),
            ("Dataset Structure and Metadata", [
                ("Samples and Series", "A GSE Series groups GSM samples and links to publications and supplementary files.", "What groups GSM samples together?", "GSE Series", "NCBI GEO"),
                ("Biological Material", "Plasma cfDNA, serum cfDNA, leukocyte DNA, and tumor tissue must never be mixed.", "Can plasma cfDNA and tumor tissue be mixed?", "No", "Q-Cancer Stage 06.1.8"),
                ("Platforms and Assays", "GPL13534 (450K), GPL21145 (EPIC), and GPL16791 (Illumina HiSeq) are distinct platforms.", "Which platform is Illumina EPIC?", "GPL21145", "Q-Cancer Stage 02"),
            ]),
            ("Data Quality", [
                ("Missing Values", "GSE97932 has ~25.19% missingness, requiring careful sensitivity analysis.", "What is the approximate missingness in GSE97932?", "25.19%", "Q-Cancer Stage 06.1"),
                ("Outliers and Data Quality", "Detection p-values identify low-quality probes in methylation arrays.", "What metric filters low-quality array probes?", "Detection p-value", "Q-Cancer Stage 02"),
                ("Batch Effects", "Technical variation between runs or platforms can confound biological signals.", "What can confound biological signals across runs?", "Batch effects", "Leek et al. (2010)"),
            ]),
            ("Dataset Qualification", [
                ("Biological Relevance", "External validation requires matching biological material (e.g., plasma cfDNA).", "What does external validation require?", "Matching biological material", "Q-Cancer Stage 06.2"),
                ("Clinical and Sample Metadata", "Verified cancer/control labels and unique patient IDs are mandatory.", "Are unverified labels allowed in supervised ML?", "No", "Q-Cancer registry_guard"),
                ("Research Objective Compatibility", "GSE207998 (0 controls) is approved for unsupervised research, not binary classification.", "Why is GSE207998 blocked from binary classification?", "Zero healthy controls", "Q-Cancer Stage 06.0"),
            ]),
            ("Genomic Data Preprocessing", [
                ("Array Data Fundamentals", "Array intensities M and U are converted to beta-values after probe QC.", "What formula computes beta-values?", "M / (M + U + 100)", "Q-Cancer Stage 02.5"),
                ("Sequencing Data Fundamentals", "Sequencing reads are aligned and binned into genomic regions.", "How are GSE149438 reads aggregated?", "1 Mb genomic bins", "Q-Cancer Stage 06.2"),
                ("Normalization and Feature Matrices", "Scaling and imputation must be fitted inside training folds only.", "Where must scaling be fitted?", "Inside training folds", "Q-Cancer Stage 03"),
            ]),
            ("Exploratory Data Analysis", [
                ("Descriptive Statistics", "Summary statistics check class balance, missingness, and variance.", "Why check class balance?", "To detect imbalance (e.g., 254 vs 46)", "Q-Cancer Stage 06.2.2"),
                ("Data Distributions", "Histograms and boxplots reveal skewness and technical artifacts.", "What do histograms show?", "Feature distributions", "Tukey (1977)"),
                ("PCA and Clustering Concepts", "PCA and K-Means explore structure in unlabeled cohorts like GSE97932.", "Which dataset used unsupervised PCA/clustering?", "GSE97932", "Q-Cancer Stage 06.1"),
            ]),
            ("Scientific Data Interpretation", [
                ("Research Hypotheses", "Clear hypotheses separate exploratory discovery from confirmatory validation.", "Should exploratory results be called confirmatory?", "No", "Q-Cancer Guidelines"),
                ("Scientific Evidence and Limitations", "Small cohorts (e.g., GSE214344, N=12) carry high statistical uncertainty.", "What is the sample size of GSE214344?", "12", "Q-Cancer Stage 03"),
                ("Reproducibility and Data Governance", "Centralized registry_guard enforces fail-closed dataset governance.", "What enforces fail-closed dataset access?", "registry_guard", "Q-Cancer Stage 06.2"),
            ]),
        ],
    ),
    _build_course(
        "CRS-06",
        "Artificial Intelligence and Classical Machine Learning",
        "COMPUTATIONAL INTELLIGENCE",
        "Intermediate",
        "8 weeks",
        "Q-Cancer Curriculum Team",
        "Foundations of AI, machine learning, model development, feature engineering, and evaluation.",
        "central_dogma",
        8,
        [
            ("Introduction to Artificial Intelligence", [
                ("What is Artificial Intelligence?", "AI encompasses computational systems that perform tasks requiring human-like intelligence.", "What is AI?", "Systems performing intelligent tasks", "Russell & Norvig"),
                ("AI, ML and Deep Learning", "Machine learning is a subset of AI; deep learning is a subset of ML using multi-layer neural networks.", "Is ML a subset of AI?", "Yes", "Goodfellow et al."),
                ("Applications of AI in Biology", "AI/ML models analyze high-dimensional genomics and methylation data.", "Name one application of ML in biology.", "Genomic classification", "Libbrecht & Noble (2015)"),
            ]),
            ("Machine Learning Fundamentals", [
                ("What is Machine Learning?", "ML algorithms learn patterns from data without explicit rule-based programming.", "How do ML models learn?", "From data", "Mitchell (1997)"),
                ("Supervised Learning", "Supervised learning uses labeled examples (e.g., cancer vs control) to predict outcomes.", "What does supervised learning require?", "Labeled examples", "Hastie et al."),
                ("Unsupervised Learning", "Unsupervised learning discovers structure (clusters, PCA) in unlabeled data.", "Does unsupervised learning use class labels?", "No", "Hastie et al."),
            ]),
            ("Data Preparation", [
                ("Features and Labels", "Features are input measurements (e.g., CpG bins); labels are target classes.", "What are input measurements called?", "Features", "Scikit-learn Docs"),
                ("Training, Validation and Test Sets", "Splitting data evaluates generalization on unseen samples.", "Why split into train and test sets?", "To evaluate generalization", "Hastie et al."),
                ("Data Leakage and Preprocessing", "Fitting scalers or feature selectors on the full dataset leaks test information.", "What causes preprocessing data leakage?", "Fitting on the full dataset before splitting", "Q-Cancer Stage 03.8"),
            ]),
            ("Classification Algorithms", [
                ("Logistic Regression", "Logistic Regression models class probabilities using a linear combination of features.", "Is Logistic Regression a linear classifier?", "Yes", "Cox (1958)"),
                ("Support Vector Machines", "SVMs find maximum-margin hyperplanes; RBF kernels map data into non-linear spaces.", "What does SVM maximize?", "Margin between classes", "Cortes & Vapnik (1995)"),
                ("Random Forest", "Random Forest ensembles decision trees; on imbalanced data it can overpredict the majority class.", "What happened to Random Forest specificity on GSE149438?", "0.0217 (majority-class bias)", "Q-Cancer Stage 06.2.2"),
            ]),
            ("Clustering and Dimensionality Reduction", [
                ("K-Means Clustering", "K-Means partitions samples into k clusters by minimizing within-cluster variance.", "What does K-Means minimize?", "Within-cluster variance", "MacQueen (1967)"),
                ("Hierarchical Clustering", "Hierarchical clustering builds a dendrogram of nested sample clusters.", "What visual represents hierarchical clustering?", "Dendrogram", "Ward (1963)"),
                ("PCA and Dimensionality Reduction", "PCA projects high-dimensional features onto orthogonal components of maximum variance.", "What does PCA maximize?", "Variance along orthogonal components", "Jolliffe (2002)"),
            ]),
            ("Model Training and Optimization", [
                ("Model Training", "Training optimizes model parameters on the training fold.", "Where are model parameters fitted?", "Training fold", "Scikit-learn Docs"),
                ("Hyperparameter Tuning", "Hyperparameters (e.g., SVM C, gamma) must be tuned via nested CV inside training folds.", "Where should hyperparameter tuning occur?", "Inside training folds", "Varma & Simon (2006)"),
                ("Cross-Validation", "Stratified 5-fold CV preserves class proportions across folds.", "What does StratifiedKFold preserve?", "Class proportions", "Kohavi (1995)"),
            ]),
            ("Model Evaluation", [
                ("Accuracy, Precision and Recall", "Accuracy alone is misleading on imbalanced datasets; sensitivity and specificity are essential.", "Why is accuracy misleading on imbalanced data?", "Majority class dominates accuracy", "Saito & Rehmsmeier"),
                ("F1, Specificity and ROC-AUC", "Balanced accuracy averages sensitivity and specificity; ROC-AUC measures ranking across thresholds.", "What is Balanced Accuracy?", "Average of sensitivity and specificity", "Brodersen et al."),
                ("Confusion Matrix and ROC Curves", "Confusion matrices show TP, FP, TN, FN counts from out-of-fold predictions.", "What are the four cells of a binary confusion matrix?", "TP, FP, TN, FN", "Fawcett (2006)"),
            ]),
            ("Machine Learning in Cancer Research", [
                ("Genomic Feature Engineering", "SelectKBest and PCA reduce 115+ methylation features for classical and quantum models.", "Which feature selector was used in Q-Cancer?", "SelectKBest (f_classif)", "Q-Cancer Stage 03.8"),
                ("Methylation-Based ML Concepts", "On GSE149438, RBF SVM achieved 0.6973 balanced accuracy and 0.7455 ROC-AUC.", "What was RBF SVM balanced accuracy on GSE149438?", "0.6973", "Q-Cancer Stage 06.2.2"),
                ("Scientific Model Comparison", "Paired out-of-fold comparisons with bootstrap CIs avoid overclaiming.", "Are educational ML outputs Q-Cancer research findings?", "No", "Q-Cancer Guidelines"),
            ]),
        ],
    ),
    _build_course(
        "CRS-07",
        "Fundamentals of Quantum Computing",
        "COMPUTATIONAL INTELLIGENCE",
        "Beginner",
        "8 weeks",
        "Q-Cancer Curriculum Team",
        "Conceptual and mathematical understanding of qubits, gates, circuits, entanglement, and noise.",
        "central_dogma",
        8,
        [
            ("Introduction to Quantum Computing", [
                ("Classical Computing", "Classical computers process deterministic bits (0 or 1) using Boolean logic gates.", "What are the two states of a classical bit?", "0 and 1", "Nielsen & Chuang"),
                ("Introduction to Quantum Computing", "Quantum computers manipulate quantum states using superposition and entanglement.", "What two phenomena power quantum computing?", "Superposition and entanglement", "Nielsen & Chuang"),
                ("Quantum vs Classical Systems", "Quantum advantage is problem-dependent and not automatic for every task.", "Does quantum computing automatically beat classical computing?", "No", "Preskill (2018)"),
            ]),
            ("Qubits", [
                ("What is a Qubit?", "A qubit is a two-level quantum system that can exist in a linear combination of |0> and |1>.", "What is the basic unit of quantum information?", "Qubit", "Nielsen & Chuang"),
                ("Quantum State Representation", "A pure qubit state is |psi> = alpha|0> + beta|1> with |alpha|^2 + |beta|^2 = 1.", "What must |alpha|^2 + |beta|^2 equal?", "1", "Dirac Notation"),
                ("Bloch Sphere", "The Bloch sphere geometrically represents single-qubit pure states on a unit sphere.", "What does the Bloch sphere represent?", "Single-qubit pure states", "Bloch (1946)"),
            ]),
            ("Superposition", [
                ("Quantum Superposition", "Superposition allows a qubit to exist in a coherent combination of basis states.", "What creates superposition from |0>?", "Hadamard gate", "Nielsen & Chuang"),
                ("Probability Amplitudes", "Complex amplitudes alpha and beta determine measurement probabilities |alpha|^2 and |beta|^2.", "How is measurement probability computed from amplitude?", "Squared magnitude", "Born Rule"),
                ("Quantum Measurement", "Measurement collapses a superposition into |0> or |1> probabilistically.", "What happens to superposition upon measurement?", "Collapses to a basis state", "Nielsen & Chuang"),
            ]),
            ("Entanglement", [
                ("Introduction to Entanglement", "Entanglement creates non-classical correlations between multiple qubits.", "Can entangled qubits be described independently?", "No", "Einstein et al. (1935)"),
                ("Bell States", "A Hadamard followed by CNOT creates a maximally entangled Bell state.", "Which two gates create a Bell state?", "Hadamard and CNOT", "Bell (1964)"),
                ("Quantum Correlations", "Measuring one entangled qubit immediately determines the state of its partner.", "What links entangled qubits?", "Quantum correlations", "Nielsen & Chuang"),
            ]),
            ("Quantum Gates", [
                ("Pauli Gates", "Pauli-X flips |0> and |1>; Pauli-Z flips the phase of |1>.", "Which gate acts as a quantum NOT gate?", "Pauli-X", "Qiskit Textbook"),
                ("Hadamard and Phase Gates", "Hadamard (H) creates equal superposition; rotation gates Ry(theta) encode continuous angles.", "Which rotation gate is used in basic angle encoding?", "Ry(theta)", "Q-Cancer Stage 04"),
                ("Controlled Gates", "CNOT flips the target qubit if the control qubit is |1>.", "When does CNOT flip the target qubit?", "When control is |1>", "Qiskit Textbook"),
            ]),
            ("Quantum Circuits", [
                ("Circuit Fundamentals", "Quantum circuits compose gates sequentially from left to right on qubit wires.", "How are quantum circuits read?", "Left to right", "Qiskit Textbook"),
                ("Circuit Construction", "Qiskit Statevector and Aer simulators execute circuit transformations.", "Which framework is used in Q-Cancer?", "Qiskit", "Q-Cancer Stage 04"),
                ("Measurement and Readout", "Finite shots introduce sampling noise compared to exact statevector simulation.", "What introduces sampling noise?", "Finite measurement shots", "Q-Cancer Stage 05"),
            ]),
            ("Quantum Noise", [
                ("Quantum Decoherence", "Decoherence causes qubits to lose phase and energy to the environment.", "What causes qubits to lose quantum coherence?", "Decoherence", "Preskill (2018)"),
                ("Gate Errors", "Depolarizing and readout errors degrade circuit fidelity on NISQ hardware.", "Name two NISQ noise sources.", "Depolarizing and readout errors", "Q-Cancer Stage 05"),
                ("Noise Models and Simulation", "Q-Cancer Stage 06.2.3.1 observed kernel Frobenius deviation under depolarizing noise.", "Did noise affect QSVM kernels in Q-Cancer?", "Yes", "Q-Cancer Stage 06.2.3.1"),
            ]),
            ("Quantum Computing Platforms", [
                ("Quantum Simulators", "Classical simulators model small qubit counts (2-8 qubits) accurately.", "Why are simulators limited to small qubit counts?", "Exponential statevector memory", "Qiskit Docs"),
                ("Quantum Hardware Concepts", "Superconducting and trapped-ion processors face connectivity and noise limits.", "Name one physical qubit technology.", "Superconducting qubits", "Preskill (2018)"),
                ("Quantum Computing Applications and Limitations", "Educational simulations illustrate principles and are not hardware benchmarks.", "Are educational circuit sims hardware benchmarks?", "No", "Q-Cancer Guidelines"),
            ]),
        ],
    ),
    _build_course(
        "CRS-08",
        "Quantum Machine Learning",
        "COMPUTATIONAL INTELLIGENCE",
        "Advanced",
        "8 weeks",
        "Q-Cancer Curriculum Team",
        "How quantum feature maps, quantum kernels, QSVM, and VQC are incorporated into machine learning.",
        "central_dogma",
        8,
        [
            ("Introduction to Quantum ML", [
                ("What is Quantum Machine Learning?", "QML explores quantum circuits as kernels or parameterized models for ML tasks.", "What does QML combine?", "Quantum computing and ML", "Biamonte et al. (2017)"),
                ("Classical ML vs Quantum ML", "QML must be benchmarked against strong classical baselines on identical CV splits.", "Why use identical CV splits?", "For fair comparison", "Q-Cancer Stage 03.8"),
                ("Quantum ML Research Areas", "Key paradigms include Quantum Kernel SVM (QSVM) and Variational Quantum Classifiers (VQC).", "Name two QML paradigms.", "QSVM and VQC", "Schuld & Petruccione"),
            ]),
            ("Quantum Data Encoding", [
                ("Basis Encoding", "Basis encoding maps binary strings directly to computational basis states.", "What does basis encoding map?", "Binary strings to basis states", "Schuld & Petruccione"),
                ("Angle Encoding", "Angle encoding maps scaled classical features into qubit rotation angles.", "What does angle encoding use?", "Rotation gates", "Q-Cancer Stage 04"),
                ("Amplitude Encoding", "Amplitude encoding stores 2^n features in n qubits but requires deep state preparation.", "How many features fit in n qubits via amplitude encoding?", "2^n", "Schuld & Petruccione"),
            ]),
            ("Quantum Feature Maps", [
                ("Feature Mapping Concepts", "A feature map phi(x) embeds classical data into a quantum Hilbert space.", "Where does phi(x) embed data?", "Quantum Hilbert space", "Havlicek et al. (2019)"),
                ("Feature Map Circuits", "Basic angle encoding applies single-qubit rotations without entanglement.", "Does basic angle encoding use entangling gates?", "No", "Q-Cancer Stage 04"),
                ("Entangling Feature Maps", "Entangling feature maps add CNOT/CZ layers to capture feature interactions.", "What do entangling layers add?", "Qubit-qubit correlations", "Havlicek et al. (2019)"),
            ]),
            ("Quantum Kernel Methods", [
                ("Kernel Methods", "Kernels measure pairwise similarity K(x_i, x_j) in a high-dimensional feature space.", "What does a kernel matrix measure?", "Pairwise similarity", "Scholkopf & Smola"),
                ("Quantum Kernel Estimation", "Fidelity kernels compute |<phi(x_i)|phi(x_j)>|^2 between encoded states.", "What is the fidelity kernel formula?", "|<phi(x_i)|phi(x_j)>|^2", "Havlicek et al. (2019)"),
                ("Quantum Kernel Matrices", "Kernel matrices must be symmetric and positive semi-definite.", "What properties must a valid kernel matrix satisfy?", "Symmetric and PSD", "Q-Cancer Stage 06.2.3.1"),
            ]),
            ("Quantum Kernel SVM", [
                ("Classical SVM Review", "Classical SVM solves a convex quadratic program using a kernel matrix.", "Is SVM optimization convex?", "Yes", "Cortes & Vapnik (1995)"),
                ("Quantum Kernel SVM Architecture", "QSVM replaces the classical RBF kernel with a quantum fidelity kernel.", "What does QSVM replace?", "The classical kernel", "Havlicek et al. (2019)"),
                ("Quantum Kernel Classification Workflow", "On GSE149438, 2-qubit QSVM achieved 0.7211 balanced accuracy (95% CI [0.6534, 0.7857]).", "What was 2-qubit QSVM balanced accuracy on GSE149438?", "0.7211", "Q-Cancer Stage 06.2.3"),
            ]),
            ("Variational Quantum Classifiers", [
                ("Parameterized Quantum Circuits", "PQCs use tunable rotation angles theta as trainable model weights.", "What are the trainable weights in a PQC?", "Rotation angles theta", "Cerezo et al. (2021)"),
                ("Variational Quantum Classifier Architecture", "VQC combines a feature map, an ansatz, and measurement expectation values.", "What are the three parts of a VQC?", "Feature map, ansatz, measurement", "Q-Cancer Stage 06.2.4"),
                ("Circuit Training and Optimization", "On GSE149438, 2q and 4q VQC did not outperform classical baselines.", "Did VQC outperform classical baselines on GSE149438?", "No", "Q-Cancer Stage 06.2.5"),
            ]),
            ("Quantum ML Evaluation", [
                ("Model Evaluation", "Repeated-seed evaluation (seeds 42, 7, 99) tests stability.", "Why test multiple random seeds?", "To assess stability", "Q-Cancer Stage 06.2.3.1"),
                ("Noise and Generalization", "Hardware noise can distort kernel matrices and reduce generalization.", "How does noise affect quantum kernels?", "Distorts kernel entries", "Q-Cancer Stage 06.2.3.1"),
                ("Classical Baseline Comparison", "Quantum advantage requires statistically significant superiority over tuned classical models.", "Has quantum advantage been established in Q-Cancer?", "No", "Q-Cancer Stage 06.2.5"),
            ]),
            ("Quantum ML Research Applications", [
                ("Quantum ML in Scientific Research", "QML is an active exploratory research area on small-to-medium datasets.", "Is QML ready for clinical deployment?", "No", "Q-Cancer Stage 06.2.5"),
                ("Quantum ML in Genomics Research", "High-dimensional genomics requires classical reduction before 2-4 qubit encoding.", "Why reduce features before quantum encoding?", "Limited qubit counts", "Q-Cancer Stage 03.8"),
                ("Limitations and Evidence Requirements", "Conclusion on GSE149438: QUANTUM_EVIDENCE_INSUFFICIENT.", "What is the Stage 06.2.5 conclusion?", "QUANTUM_EVIDENCE_INSUFFICIENT", "Q-Cancer Stage 06.2.5"),
            ]),
        ],
    ),
    _build_course(
        "CRS-09",
        "Hybrid Quantum-Classical Machine Learning",
        "COMPUTATIONAL INTELLIGENCE",
        "Advanced",
        "8 weeks",
        "Q-Cancer Curriculum Team",
        "Combining classical preprocessing and optimization with quantum circuits in hybrid ML pipelines.",
        "central_dogma",
        8,
        [
            ("Introduction to Hybrid Computing", [
                ("Hybrid Computational Systems", "Hybrid systems pair classical CPUs/GPUs with quantum processors (QPUs).", "What two processor types form a hybrid system?", "Classical and quantum", "Cerezo et al. (2021)"),
                ("Classical vs Quantum Processing", "Classical computers excel at data cleaning and optimization; QPUs evaluate quantum circuits.", "Which processor handles data cleaning?", "Classical", "Q-Cancer Stage 05"),
                ("Hybrid ML Architecture", "Hybrid ML embeds a quantum kernel or PQC inside a classical ML pipeline.", "Where does the quantum circuit sit in hybrid ML?", "Inside a classical pipeline", "Q-Cancer Stage 04"),
            ]),
            ("Classical Data Preparation", [
                ("Data Cleaning", "Imputation and outlier handling occur classically inside training folds.", "Where does imputation occur?", "Classically inside training folds", "Q-Cancer Stage 03"),
                ("Feature Engineering", "SelectKBest ranks methylation features by ANOVA F-value.", "What does SelectKBest use to rank features?", "ANOVA F-value", "Q-Cancer Stage 03.8"),
                ("Dimensionality Reduction", "PCA or SelectKBest compresses 115 features to 2-8 dimensions.", "Why compress 115 features?", "To fit 2-8 qubits", "Q-Cancer Stage 03.8"),
            ]),
            ("Quantum Feature Encoding", [
                ("Classical-to-Quantum Data Conversion", "Features are scaled to [0, pi] or [-pi, pi] before rotation encoding.", "Why scale features before rotation gates?", "To map into valid angle ranges", "Q-Cancer Stage 04"),
                ("Feature Encoding", "Angle encoding uses one qubit per reduced feature.", "How many qubits does angle encoding use for 4 features?", "4", "Q-Cancer Stage 04"),
                ("Encoding Limitations", "Information loss during compression can limit quantum model expressivity.", "What is a risk of aggressive dimensionality reduction?", "Information loss", "Q-Cancer Stage 06.2.5"),
            ]),
            ("Parameterized Quantum Circuits", [
                ("Circuit Architecture", "Hardware-efficient ansatzes alternate rotation and entangling layers.", "What layers alternate in an ansatz?", "Rotation and entangling layers", "Kandala et al. (2017)"),
                ("Variational Parameters", "Parameters theta are initialized reproducibly with fixed seeds.", "Why fix random seeds?", "Reproducibility", "Q-Cancer Stage 06.2.4"),
                ("Circuit Measurement", "Expectation values <Z> are mapped to class probabilities.", "What measurement maps to class scores?", "Expectation values", "Qiskit ML"),
            ]),
            ("Classical Optimization", [
                ("Classical Optimizers", "COBYLA and SPSA are gradient-free optimizers suited for noisy circuits.", "Name a gradient-free optimizer.", "COBYLA or SPSA", "Qiskit Docs"),
                ("Parameter Updates", "The classical optimizer updates theta to minimize cross-entropy loss.", "What does the optimizer minimize?", "Loss function", "Cerezo et al. (2021)"),
                ("Optimization Loops", "Each iteration evaluates the quantum circuit and updates parameters classically.", "What runs the parameter update?", "Classical optimizer", "Cerezo et al. (2021)"),
            ]),
            ("Hybrid Model Architectures", [
                ("Hybrid Classification", "Hybrid pipelines combine classical feature selection with QSVM or VQC.", "Name two hybrid classification approaches.", "Classical+QSVM and Classical+VQC", "Q-Cancer Stage 05"),
                ("Hybrid Kernel Methods", "Classical reduction + quantum fidelity kernel + classical SVM solver.", "Which solver trains on the quantum kernel?", "Classical SVM", "Q-Cancer Stage 04"),
                ("Hybrid Variational Models", "Classical reduction + VQC + classical optimizer.", "What is the role of the classical optimizer?", "Train VQC parameters", "Q-Cancer Stage 06.2.4"),
            ]),
            ("Hybrid Evaluation", [
                ("Model Metrics", "Evaluate Balanced Accuracy, Sensitivity, Specificity, and ROC-AUC.", "Name four key metrics.", "Balanced Accuracy, Sensitivity, Specificity, ROC-AUC", "Q-Cancer Stage 06.2.2"),
                ("Computational Cost", "Quantum kernel evaluation scales quadratically O(N^2) with sample size.", "How does kernel matrix evaluation scale with N?", "O(N^2)", "Q-Cancer Stage 06.2.3"),
                ("Classical Baseline Comparison", "Always compare against classical RBF SVM on the exact same folds.", "What is the primary classical comparator for QSVM?", "RBF SVM", "Q-Cancer Stage 06.2.3"),
            ]),
            ("Hybrid Computational Research", [
                ("Hybrid Research Workflows", "Currently gated in Q-Cancer pending stronger exploratory evidence.", "Why are hybrid neural nets gated in Q-Cancer?", "QUANTUM_EVIDENCE_INSUFFICIENT", "Q-Cancer Stage 06.2.5"),
                ("Reproducibility", "Save fold assignments, seeds, and SHA-256 checksums.", "What verifies artifact integrity?", "SHA-256 checksums", "Q-Cancer Stage 03.7"),
                ("Research Limitations and Future Directions", "Future progress requires larger qualified cohorts and noise-resilient hardware.", "What is needed for future external validation?", "Independent qualified cohorts", "Q-Cancer Stage 06.3"),
            ]),
        ],
    ),
    _build_course(
        "CRS-10",
        "Scientific Research Methods and Reproducibility",
        "LEARNING",
        "Beginner",
        "8 weeks",
        "Q-Cancer Curriculum Team",
        "Constructing research questions, designing reproducible experiments, and interpreting evidence.",
        "central_dogma",
        8,
        [
            ("Introduction to Scientific Research", [
                ("What is Scientific Research?", "Systematic inquiry that tests hypotheses using verifiable evidence.", "What does scientific research rely on?", "Verifiable evidence", "Popper"),
                ("Research Questions and Hypotheses", "A testable hypothesis specifies variables, population, and expected comparison.", "Must a scientific hypothesis be testable?", "Yes", "NIH"),
                ("Research Objectives", "Objectives define measurable milestones without assuming a predetermined outcome.", "Should research assume quantum superiority?", "No", "Q-Cancer Guidelines"),
            ]),
            ("Literature Review", [
                ("Searching Scientific Literature", "PubMed, GEO, and peer-reviewed journals provide primary evidence.", "Name a primary biomedical literature database.", "PubMed", "NCBI"),
                ("Reading Research Papers", "Verify sample counts, biological materials, and supplementary tables directly.", "Should sample counts be verified against supplementary tables?", "Yes", "Q-Cancer Stage 06.1.10"),
                ("Identifying Research Gaps", "Gaps include missing healthy controls or lack of external validation.", "What is a common gap in public cfDNA cohorts?", "Missing verified controls", "Q-Cancer Stage 06.3"),
            ]),
            ("Research Design", [
                ("Experimental Design", "Control groups and independent participants are essential for valid inference.", "Why are control groups essential?", "To establish baseline comparison", "Q-Cancer Stage 06.2"),
                ("Variables and Controls", "Confounders like batch or biological material must be controlled.", "Name a potential confounder in methylation studies.", "Batch effects", "Leek et al. (2010)"),
                ("Research Methodology", "Pre-specify preprocessing, CV strategy, and metrics before evaluating.", "When should evaluation metrics be chosen?", "Before evaluating", "Q-Cancer Stage 03"),
            ]),
            ("Data and Research Ethics", [
                ("Data Sources", "Use authoritative public repositories (NCBI GEO) with proper attribution.", "What is the authoritative GEO source?", "NCBI GEO", "Q-Cancer Stage 01"),
                ("Data Privacy and Governance", "Fail-closed registry_guard blocks unverified or excluded datasets.", "What does fail-closed governance mean?", "Missing evidence blocks approval", "Q-Cancer Stage 06.2"),
                ("Research Integrity", "Never fabricate sample counts, labels, or metric results.", "Is label fabrication ever acceptable?", "Never", "Q-Cancer Guidelines"),
            ]),
            ("Computational Experiments", [
                ("Experimental Pipelines", "Scikit-learn Pipelines encapsulate imputation, scaling, and modeling per fold.", "Why use sklearn Pipelines?", "Prevent data leakage", "Scikit-learn Docs"),
                ("Baselines and Comparisons", "Compare new methods against strong classical baselines.", "Why include classical baselines?", "To measure true added value", "Q-Cancer Stage 03"),
                ("Evaluation Protocols", "Report out-of-fold pooled metrics and uncertainty intervals.", "How should CV uncertainty be estimated?", "Bootstrap / paired OOF analysis", "Q-Cancer Stage 06.2.3.1"),
            ]),
            ("Scientific Interpretation", [
                ("Understanding Results", "Distinguish exploratory findings from confirmatory clinical evidence.", "Are exploratory CV results clinical proof?", "No", "Q-Cancer Guidelines"),
                ("Statistical and Scientific Limitations", "Small sample sizes yield wide confidence intervals.", "What do small sample sizes cause?", "Wide confidence intervals", "Q-Cancer Stage 03"),
                ("Avoiding Overclaiming", "Never claim clinical diagnostic capability or unverified quantum advantage.", "Should exploratory models claim clinical diagnosis?", "No", "Q-Cancer Guidelines"),
            ]),
            ("Reproducibility", [
                ("Reproducible Research", "Independent researchers should be able to reproduce results from saved artifacts.", "What makes research reproducible?", "Saved code, configs, seeds, and data", "Peng (2011)"),
                ("Random Seeds and Configurations", "Fixed random seeds (e.g., 42) ensure deterministic splits.", "Why fix random seeds?", "Deterministic splits", "Q-Cancer Stage 03.7"),
                ("Data and Model Versioning", "SHA-256 checksums and manifests track every artifact.", "What tracks artifact integrity?", "SHA-256 checksums", "Q-Cancer Stage 03.7"),
            ]),
            ("Scientific Communication", [
                ("Research Report Writing", "Reports document methods, limitations, and exact observed metrics.", "What must every research report include?", "Limitations and exact metrics", "Q-Cancer Stage 11"),
                ("Scientific Visualizations", "Clear axes, captions, and honest scales prevent misinterpretation.", "What prevents misinterpretation in plots?", "Clear labels and honest scales", "Tufte"),
                ("Presenting and Publishing Research", "Peer review scrutinizes methodology, controls, and reproducibility.", "What does peer review evaluate?", "Methodology and reproducibility", "Nature Editorial"),
            ]),
        ],
    ),
]

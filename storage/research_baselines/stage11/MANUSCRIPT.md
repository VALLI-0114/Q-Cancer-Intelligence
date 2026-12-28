# Exploratory Quantum-Assisted vs. Classical Machine Learning for Plasma Cell-Free DNA Methylation in Cancer Detection

## Abstract
**Background:** Cell-free DNA (cfDNA) methylation profiling offers a minimally invasive approach for cancer detection research. We evaluated classical machine learning (Logistic Regression, Linear SVM, RBF SVM, Random Forest), Quantum Kernel Support Vector Machines (QSVM), and Variational Quantum Classifiers (VQC) under strict leakage-free cross-validation and dataset governance.
**Methods:** Using the EpiPanGI Dx plasma cfDNA bisulfite-sequencing cohort (`GSE149438`, $N=300$: 254 gastrointestinal cancers, 46 normal controls; 115 regional 1 Mb CpG bins) under 5-fold Stratified CV (`seed=42`), we compared classical baselines against 2-to-8 qubit QSVM (`Statevector` fidelity kernel) and 2-to-4 qubit COBYLA-trained VQC. Secondary exploratory benchmarks were conducted on `GSE148663` ($N=32$ leukocyte DNA) and `GSE214344` ($N=12$ plasma cfDNA).
**Results:** On `GSE149438`, classical `rbf_svm` achieved Balanced Accuracy `0.6973` (Specificity `0.7174`, ROC-AUC `0.7455`), and `logistic_regression` achieved the highest ROC-AUC (`0.7534`). The best QSVM (`basic_angle_selectkbest_2q`) achieved Balanced Accuracy `0.7211` (95% bootstrap CI `[0.6534, 0.7857]`, ROC-AUC `0.7302`), which overlapped classical `rbf_svm` and showed moderate feature-selection instability (mean Jaccard `0.4000`) and sensitivity to depolarizing/readout noise. Unweighted VQC collapsed to the majority class (`0.4980` balanced accuracy, `0.0000` specificity).
**Conclusion:** Current simulator-based quantum models do not demonstrate statistically significant superiority over classical baselines (`QUANTUM_EVIDENCE_INSUFFICIENT`). Independent external validation (Stage 12) remains conditional on qualifying an external plasma cfDNA cohort passing all six governance criteria.

## 1. Datasets & Governance
- `GSE149438` (PMID: `34465601`, $N=300$, `GPL24676`)
- `GSE148663` ($N=32$, `GPL13534`)
- `GSE214344` ($N=12$, `GPL21145`)
- `GSE207998` ($N=123$ TNBC tissue, unsupervised only) & `GSE97932` ($N=654$ serum DNA, unsupervised only)

## 2. Target Journals
- *PLOS ONE* / *Scientific Reports* / *Briefings in Bioinformatics* (suitable for reproducible negative/exploratory QML benchmarks).

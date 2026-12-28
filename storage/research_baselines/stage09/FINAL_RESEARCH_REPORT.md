# Q-Cancer Intelligence — Final Research Report (Stage 09)

## 1. Executive Summary
Q-Cancer Intelligence investigated DNA methylation-based cancer detection across classical ML, Quantum Support Vector Machines (QSVM), and Variational Quantum Classifiers (VQC) under strict leakage-free cross-validation and dataset governance.

## 2. Core Research Findings
1. **Primary Exploratory Benchmark (`GSE149438`, $N=300$ plasma cfDNA: 254 GI cancer, 46 Normal):**
   - **Best Classical:** `rbf_svm` (Balanced Accuracy `0.6973`, Specificity `0.7174`) / `logistic_regression` (ROC-AUC `0.7534`). Random Forest achieved `0.8433` accuracy but collapsed to `0.0217` specificity due to majority-class prediction.
   - **Best QSVM:** `basic_angle_selectkbest_2q` (Balanced Accuracy `0.7211`, 95% CI `[0.6534, 0.7857]`, ROC-AUC `0.7302`, Specificity `0.8043`; noiseless `Statevector` runtime `0.4072s`). Across seeds `[42, 7, 99]`, balanced accuracy was `0.7211`, `0.7093`, `0.6668`.
   - **Best VQC:** `vqc_pca_2q` (Balanced Accuracy `0.4980`, Specificity `0.0000` — majority-class collapse).
   - **Quantum Conclusion:** `QUANTUM_EVIDENCE_INSUFFICIENT` — no statistically significant quantum advantage was demonstrated.
2. **Secondary Cohorts:**
   - `GSE148663` ($N=32$ leukocyte DNA): Classical `linear_svm` ROC-AUC `0.8909` vs. QSVM `0.8227`.
   - `GSE214344` ($N=12$ plasma cfDNA): High-variance exploratory only.
   - `GSE207998` ($N=123$ TNBC tissue) & `GSE97932` ($N=654$ serum DNA): Unsupervised research only.
3. **External Validation (Stage 08):** `NO_APPROVED_EXTERNAL_VALIDATION_COHORT`.

## 3. Reproducibility & Verification
- **Automated Test Suite:** `56/56` tests passing (`python -m pytest tests -v`).
- **Centralized Governance:** Enforced via `dataset_qualification_registry.json` and `registry_guard.py`.

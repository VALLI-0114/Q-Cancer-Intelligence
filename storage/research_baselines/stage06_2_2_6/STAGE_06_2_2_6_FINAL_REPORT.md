# Stage 06.2.2.6 — GSE149438 Validation & Robustness Audit

- **Integrity:** PASS (300 GSMs, 115 features, seed=42, no CV leakage)
- **Best Balanced Model:** `rbf_svm` (Balanced Acc `0.6973`) / `logistic_regression` (ROC-AUC `0.7534`)
- **Random Forest Anomaly:** Accuracy `0.8433` vs Specificity `0.0217` (predicts nearly all samples as Cancer)
- **Quantum Recommendation:** `APPROVED_WITH_RESTRICTIONS` (awaiting owner approval)

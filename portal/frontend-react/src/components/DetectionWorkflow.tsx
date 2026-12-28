import React, { useState } from "react";

const STAGES = [
  {
    id: 1,
    title: "1. Blood Sample",
    summary: "Conceptual blood collection for plasma cfDNA research (distinct from public GEO dataset analysis).",
    detail: "In prospective research, peripheral blood is collected in specialized tubes to prevent leukocyte lysis. In Q-Cancer Intelligence, all current experiments analyze public NCBI GEO datasets.",
  },
  {
    id: 2,
    title: "2. Plasma & cfDNA Separation",
    summary: "Isolation of plasma-derived cell-free DNA (cfDNA) fragments.",
    detail: "Plasma is separated from cellular components; GSE149438 (N=300) and GSE214344 (N=12) profile plasma-derived cfDNA, kept strictly separate from leukocyte DNA (GSE148663) and tumor tissue (GSE207998).",
  },
  {
    id: 3,
    title: "3. DNA Methylation Measurement",
    summary: "Bisulfite sequencing (BSMAP) or Illumina 450K/EPIC methylation arrays.",
    detail: "GSE149438 uses bisulfite sequencing aggregated into 1 Mb genomic bins (eff_CT_count >= 4, 115 features). GSE214344 and GSE148663 use Illumina EPIC/450K beta-values.",
  },
  {
    id: 4,
    title: "4. Data Processing & Feature Preparation",
    summary: "Leakage-free fold-local imputation, scaling, and feature selection.",
    detail: "SimpleImputer(median) -> StandardScaler -> SelectKBest fitted strictly inside each 5-fold Stratified CV training fold (seed 42). Governed by fail-closed registry_guard.",
  },
  {
    id: 5,
    title: "5. AI–Quantum Analysis",
    summary: "Three parallel branches: Classical ML, Quantum ML (QSVM/VQC), and Hybrid.",
    detail: "Classical (LR, Linear/RBF SVM, RF), Quantum (2q–4q QSVM & VQC), and Hybrid pipelines evaluated on identical CV splits. Quantum advantage is not established.",
  },
  {
    id: 6,
    title: "6. Research Detection Insights",
    summary: "Research-only metrics: Balanced Accuracy, Sensitivity, Specificity, F1, ROC-AUC.",
    detail: "GSE149438: 2q QSVM 0.7211 bal. acc. (specificity 0.8043) vs RBF SVM 0.6973 (specificity 0.7174). Research predictions only — not clinical diagnoses.",
  },
];

export const DetectionWorkflow: React.FC = () => {
  const [active, setActive] = useState<number>(1);
  const current = STAGES.find((s) => s.id === active) || STAGES[0];

  return (
    <div style={{ background: "#fff", border: "1px solid #E8DFF0", borderRadius: "12px", padding: "20px" }}>
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", flexWrap: "wrap", gap: "8px", marginBottom: "14px" }}>
        <h2 style={{ margin: 0, color: "#4B2878", fontSize: "18px" }}>6-Stage cfDNA Detection Research Workflow</h2>
        <span style={{ fontSize: "11px", padding: "4px 10px", borderRadius: "999px", background: "#E9DDF8", color: "#4B2878", fontWeight: 700 }}>
          Research Predictions Only · Not Clinical Diagnosis
        </span>
      </div>
      <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fit, minmax(150px, 1fr))", gap: "8px", marginBottom: "14px" }}>
        {STAGES.map((st) => (
          <button
            key={st.id}
            onClick={() => setActive(st.id)}
            style={{
              padding: "10px",
              borderRadius: "8px",
              border: active === st.id ? "1px solid #7041A6" : "1px solid #E8DFF0",
              background: active === st.id ? "#7041A6" : "#FBF9FE",
              color: active === st.id ? "#fff" : "#30233D",
              cursor: "pointer",
              textAlign: "left",
              fontSize: "12px",
              fontWeight: active === st.id ? 700 : 500,
            }}
          >
            {st.title}
          </button>
        ))}
      </div>
      <div style={{ padding: "14px", background: "#F5F0FB", borderRadius: "8px", border: "1px solid #E8DFF0", fontSize: "13px" }}>
        <strong style={{ color: "#4B2878" }}>{current.title}: {current.summary}</strong>
        <p style={{ margin: "6px 0 0", color: "#30233D", lineHeight: 1.6 }}>{current.detail}</p>
      </div>
    </div>
  );
};

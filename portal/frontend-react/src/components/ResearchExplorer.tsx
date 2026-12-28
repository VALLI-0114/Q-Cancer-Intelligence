import React, { useEffect, useState } from "react";

interface ResearchExplorerProps {
  apiBase: string;
  datasets: any[];
}

const EXPLORER_SECTIONS = [
  { group: "RESEARCH OVERVIEW", items: [{ id: "home", label: "Research Home" }, { id: "objectives", label: "Research Objectives" }, { id: "pipeline", label: "Research Pipeline" }] },
  { group: "DATA & SCIENCE", items: [{ id: "datasets", label: "Dataset Explorer" }, { id: "qualification", label: "Dataset Qualification" }, { id: "methylation", label: "Methylation Analysis" }] },
  { group: "COMPUTATIONAL METHODS", items: [{ id: "classical", label: "Classical ML" }, { id: "quantum", label: "Quantum ML" }, { id: "hybrid", label: "Hybrid Quantum-Classical ML" }] },
  { group: "EXPERIMENTAL EVIDENCE", items: [{ id: "experiments", label: "Published Experiments" }, { id: "comparisons", label: "Model Comparisons" }, { id: "visualizations", label: "Scientific Visualizations" }] },
  { group: "KNOWLEDGE LIBRARY", items: [{ id: "publications", label: "Research Publications" }, { id: "artifacts", label: "Research Artifacts" }, { id: "glossary", label: "Scientific Glossary" }, { id: "ethics", label: "Limitations & Ethics" }] },
];

const GLOSSARY_TERMS = [
  { term: "cfDNA", def: "Cell-free DNA: short DNA fragments circulating outside cells in blood plasma." },
  { term: "ctDNA", def: "Circulating tumor DNA: the tumor-derived fraction of cfDNA carrying tumor-associated methylation/mutation signals." },
  { term: "DNA methylation", def: "Epigenetic addition of a methyl group (-CH3) to cytosine in CpG dinucleotides." },
  { term: "CpG site", def: "A cytosine followed by a guanine in the 5'->3' DNA sequence." },
  { term: "Beta-value", def: "Methylation proportion M / (M + U + 100), ranging from 0 (unmethylated) to 1 (fully methylated)." },
  { term: "Bisulfite sequencing", def: "Sequencing after sodium bisulfite converts unmethylated C to U while leaving 5-methylcytosine as C." },
  { term: "Balanced accuracy", def: "Average of sensitivity and specificity; critical for imbalanced datasets like GSE149438 (254 cancer vs 46 control)." },
  { term: "QSVM", def: "Quantum Support Vector Machine using a quantum fidelity kernel K(x_i, x_j) = |<phi(x_i)|phi(x_j)>|^2." },
  { term: "VQC", def: "Variational Quantum Classifier combining a feature map, parameterized ansatz, and classical optimizer." },
  { term: "registry_guard", def: "Centralized fail-closed governance mechanism blocking unverified or excluded datasets from supervised ML." },
];

const PIPELINE_STAGES = [
  { id: 1, title: "1. Dataset Collection", desc: "Acquire public NCBI GEO datasets via HTTPS-first downloader with SHA-256 verification." },
  { id: 2, title: "2. Dataset Qualification", desc: "Enforce 6-criteria fail-closed eligibility via registry_guard before supervised ML." },
  { id: 3, title: "3. Data Preprocessing", desc: "Modality-specific: Illumina 450K/EPIC beta-value QC vs BSMAP 1 Mb genomic binning (eff_CT_count >= 4)." },
  { id: 4, title: "4. Feature Analysis", desc: "Fold-safe SimpleImputer(median), StandardScaler, and SelectKBest/PCA inside training folds only." },
  { id: 5, title: "5. Model Development", desc: "Three branches: Classical ML (LR, SVM, RF), Quantum ML (QSVM, VQC), and Hybrid pipelines." },
  { id: 6, title: "6. Model Evaluation", desc: "5-fold Stratified CV, out-of-fold Balanced Accuracy, Specificity, ROC-AUC, and 95% bootstrap CIs." },
  { id: 7, title: "7. Scientific Interpretation", desc: "Compare fairly against classical baselines; never claim clinical validity or unverified quantum advantage." },
];

export const ResearchExplorer: React.FC<ResearchExplorerProps> = ({ apiBase, datasets }) => {
  const [section, setSection] = useState<string>("home");
  const [summary, setSummary] = useState<any>(null);
  const [models, setModels] = useState<any[]>([]);
  const [quantum, setQuantum] = useState<any>(null);
  const [artifacts, setArtifacts] = useState<any[]>([]);
  const [dsSearch, setDsSearch] = useState<string>("");
  const [dsStatus, setDsStatus] = useState<string>("ALL");
  const [selectedDs, setSelectedDs] = useState<any>(null);
  const [activeStage, setActiveStage] = useState<number>(1);
  const [glossaryFilter, setGlossaryFilter] = useState<string>("");

  useEffect(() => {
    Promise.all([
      fetch(`${apiBase}/api/dashboard/summary`).then((r) => (r.ok ? r.json() : null)),
      fetch(`${apiBase}/api/models/comparison`).then((r) => (r.ok ? r.json() : null)),
      fetch(`${apiBase}/api/quantum/summary`).then((r) => (r.ok ? r.json() : null)),
      fetch(`${apiBase}/api/artifacts`).then((r) => (r.ok ? r.json() : null)),
    ])
      .then(([s, m, q, a]) => {
        if (s) setSummary(s);
        if (m) setModels(m.models || []);
        if (q) setQuantum(q);
        if (a) setArtifacts(a.artifacts || a || []);
      })
      .catch(() => {});
  }, [apiBase]);

  const filteredDatasets = datasets.filter((d) => {
    const matchText =
      d.accession?.toLowerCase().includes(dsSearch.toLowerCase()) ||
      d.biological_material?.toLowerCase().includes(dsSearch.toLowerCase());
    const matchStatus = dsStatus === "ALL" || d.status === dsStatus;
    return matchText && matchStatus;
  });

  const filteredGlossary = GLOSSARY_TERMS.filter(
    (g) => g.term.toLowerCase().includes(glossaryFilter.toLowerCase()) || g.def.toLowerCase().includes(glossaryFilter.toLowerCase())
  );

  return (
    <div style={{ display: "grid", gridTemplateColumns: "230px 1fr", gap: "20px", alignItems: "start" }}>
      <aside style={{ background: "#fff", border: "1px solid #E8DFF0", borderRadius: "10px", padding: "14px" }}>
        <div style={{ fontSize: "12px", fontWeight: 700, color: "#4B2878", marginBottom: "10px" }}>
          Q-CANCER RESEARCH EXPLORER (READ-ONLY)
        </div>
        {EXPLORER_SECTIONS.map((g) => (
          <div key={g.group} style={{ marginBottom: "12px" }}>
            <div style={{ fontSize: "10px", fontWeight: 700, color: "#64748B", marginBottom: "4px" }}>{g.group}</div>
            {g.items.map((item) => (
              <button
                key={item.id}
                onClick={() => setSection(item.id)}
                style={{
                  width: "100%", textAlign: "left", padding: "6px 8px", marginBottom: "2px", borderRadius: "6px", border: "none", cursor: "pointer", fontSize: "12px",
                  background: section === item.id ? "#E9DDF8" : "transparent",
                  color: section === item.id ? "#7041A6" : "#334155",
                  fontWeight: section === item.id ? 600 : 400,
                }}
              >
                {item.label}
              </button>
            ))}
          </div>
        ))}
      </aside>

      <div style={{ background: "#fff", border: "1px solid #E8DFF0", borderRadius: "10px", padding: "22px", minWidth: 0 }}>
        {section === "home" && (
          <div>
            <h2 style={{ margin: "0 0 6px", color: "#4B2878" }}>Q-Cancer Research Explorer</h2>
            <p style={{ fontSize: "13px", color: "#475569", marginTop: 0 }}>
              Explore how computational intelligence, DNA methylation research, and quantum machine learning are investigated for plasma-derived cfDNA research.
            </p>
            <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fit, minmax(160px, 1fr))", gap: "12px", margin: "16px 0" }}>
              <div style={{ padding: "12px", background: "#F8FAFC", borderRadius: "8px", border: "1px solid #E8DFF0" }}>
                <div style={{ fontSize: "11px", color: "#64748B" }}>Registered Datasets</div>
                <div style={{ fontSize: "22px", fontWeight: 700, color: "#4B2878" }}>{summary?.total_registered_datasets ?? datasets.length}</div>
              </div>
              <div style={{ padding: "12px", background: "#F8FAFC", borderRadius: "8px", border: "1px solid #E8DFF0" }}>
                <div style={{ fontSize: "11px", color: "#64748B" }}>Separate Research Approved</div>
                <div style={{ fontSize: "22px", fontWeight: 700, color: "#7041A6" }}>{summary?.approved_separate_research ?? 1}</div>
              </div>
              <div style={{ padding: "12px", background: "#F8FAFC", borderRadius: "8px", border: "1px solid #E8DFF0" }}>
                <div style={{ fontSize: "11px", color: "#64748B" }}>Models Compared</div>
                <div style={{ fontSize: "22px", fontWeight: 700, color: "#259B75" }}>{models.length || summary?.unified_model_comparisons || 0}</div>
              </div>
              <div style={{ padding: "12px", background: "#F8FAFC", borderRadius: "8px", border: "1px solid #E8DFF0" }}>
                <div style={{ fontSize: "11px", color: "#64748B" }}>Published Artifacts</div>
                <div style={{ fontSize: "22px", fontWeight: 700, color: "#8064CC" }}>{artifacts.length}</div>
              </div>
            </div>
            <div style={{ padding: "14px", background: "#E9DDF8", border: "1px solid #BFDBFE", borderRadius: "8px", fontSize: "13px" }}>
              <strong>Featured Research Finding (GSE149438, N = 300):</strong> 2-qubit QSVM Balanced Accuracy = <strong>0.7211</strong> vs RBF SVM = <strong>0.6973</strong> (Difference: 0.0238 / 2.38 percentage points).
              <div style={{ marginTop: "4px", color: "#1E40AF" }}>Qualification: An observed experimental difference. Quantum advantage has not been established.</div>
            </div>
          </div>
        )}

        {section === "objectives" && (
          <div style={{ fontSize: "13px", lineHeight: 1.6 }}>
            <h2 style={{ margin: "0 0 10px" }}>Research Objectives</h2>
            <p><strong>1. DNA Methylation Research:</strong> Investigate CpG site and promoter methylation patterns in plasma-derived cfDNA.</p>
            <p><strong>2. Classical Machine Learning:</strong> Establish leakage-free baselines (Logistic Regression, Linear/RBF SVM, Random Forest).</p>
            <p><strong>3. Quantum Machine Learning:</strong> Evaluate 2–4 qubit QSVM fidelity kernels and Variational Quantum Classifiers (VQC).</p>
            <p><strong>4. Hybrid Quantum-Classical ML:</strong> Combine fold-safe classical feature selection with quantum encoding and classical optimization.</p>
          </div>
        )}

        {section === "pipeline" && (
          <div>
            <h2 style={{ margin: "0 0 12px", fontSize: "17px" }}>7-Stage Scientific Research Pipeline</h2>
            <div style={{ display: "flex", gap: "6px", flexWrap: "wrap", marginBottom: "14px" }}>
              {PIPELINE_STAGES.map((st) => (
                <button key={st.id} onClick={() => setActiveStage(st.id)} style={{ padding: "6px 10px", borderRadius: "6px", border: "1px solid #CBD5E1", cursor: "pointer", fontSize: "12px", background: activeStage === st.id ? "#7041A6" : "#F8FAFC", color: activeStage === st.id ? "#fff" : "#4B2878" }}>
                  Stage {st.id}
                </button>
              ))}
            </div>
            {PIPELINE_STAGES.filter((s) => s.id === activeStage).map((s) => (
              <div key={s.id} style={{ padding: "14px", background: "#F8FAFC", borderRadius: "8px", border: "1px solid #E8DFF0", fontSize: "13px" }}>
                <strong>{s.title}</strong>
                <p style={{ margin: "6px 0 0" }}>{s.desc}</p>
              </div>
            ))}
          </div>
        )}

        {(section === "datasets" || section === "qualification") && (
          <div>
            <h2 style={{ margin: "0 0 10px", fontSize: "17px" }}>
              {section === "qualification" ? "Dataset Qualification Explorer (registry_guard)" : "GEO Dataset Explorer (Read-Only)"}
            </h2>
            <div style={{ display: "flex", gap: "8px", marginBottom: "12px", flexWrap: "wrap" }}>
              <input value={dsSearch} onChange={(e) => setDsSearch(e.target.value)} placeholder="Search accession or material..." style={{ padding: "7px 10px", borderRadius: "6px", border: "1px solid #CBD5E1", width: "220px", fontSize: "12px" }} />
              <select value={dsStatus} onChange={(e) => setDsStatus(e.target.value)} style={{ padding: "7px 10px", borderRadius: "6px", border: "1px solid #CBD5E1", fontSize: "12px" }}>
                <option value="ALL">All Statuses ({datasets.length})</option>
                {Array.from(new Set(datasets.map((d) => d.status))).map((s: any) => <option key={s} value={s}>{s}</option>)}
              </select>
            </div>
            <table style={{ width: "100%", borderCollapse: "collapse", fontSize: "12px" }}>
              <thead>
                <tr style={{ borderBottom: "1px solid #E8DFF0", textAlign: "left", color: "#64748B" }}>
                  <th style={{ padding: "6px" }}>Accession</th>
                  <th style={{ padding: "6px" }}>Biological Material</th>
                  <th style={{ padding: "6px" }}>Samples</th>
                  <th style={{ padding: "6px" }}>Status</th>
                </tr>
              </thead>
              <tbody>
                {filteredDatasets.map((d) => (
                  <tr key={d.accession} onClick={() => setSelectedDs(d)} style={{ borderBottom: "1px solid #F1F5F9", cursor: "pointer", background: selectedDs?.accession === d.accession ? "#E9DDF8" : "transparent" }}>
                    <td style={{ padding: "6px", fontWeight: 600, color: "#7041A6" }}>{d.accession}</td>
                    <td style={{ padding: "6px" }}>{d.biological_material}</td>
                    <td style={{ padding: "6px" }}>{d.samples}</td>
                    <td style={{ padding: "6px" }}>{d.status}</td>
                  </tr>
                ))}
              </tbody>
            </table>
            {selectedDs && (
              <div style={{ marginTop: "12px", padding: "12px", background: "#F8FAFC", borderRadius: "8px", border: "1px solid #E8DFF0", fontSize: "12px" }}>
                <strong>{selectedDs.accession}</strong> — Status: {selectedDs.status} · Material: {selectedDs.biological_material} · Samples: {selectedDs.samples}
              </div>
            )}
          </div>
        )}

        {(section === "experiments" || section === "comparisons") && (
          <div>
            <h2 style={{ margin: "0 0 10px", fontSize: "17px" }}>Published Experiments &amp; Model Comparisons (GSE149438)</h2>
            <table style={{ width: "100%", borderCollapse: "collapse", fontSize: "12px" }}>
              <thead>
                <tr style={{ borderBottom: "1px solid #E8DFF0", textAlign: "left", color: "#64748B" }}>
                  <th style={{ padding: "6px" }}>Model</th>
                  <th style={{ padding: "6px" }}>Balanced Accuracy</th>
                  <th style={{ padding: "6px" }}>Specificity</th>
                  <th style={{ padding: "6px" }}>ROC-AUC</th>
                </tr>
              </thead>
              <tbody>
                {models.map((m, i) => (
                  <tr key={i} style={{ borderBottom: "1px solid #F1F5F9" }}>
                    <td style={{ padding: "6px", fontWeight: 600 }}>{m.model}</td>
                    <td style={{ padding: "6px" }}>{m.balanced_accuracy ?? "Not reported"}</td>
                    <td style={{ padding: "6px" }}>{m.specificity ?? "Not reported"}</td>
                    <td style={{ padding: "6px" }}>{m.roc_auc ?? "Not reported"}</td>
                  </tr>
                ))}
              </tbody>
            </table>
            {quantum && (
              <div style={{ marginTop: "12px", padding: "10px", background: "#F5F3FF", borderRadius: "8px", fontSize: "12px", color: "#4C1D95" }}>
                {quantum.disclaimer || "Quantum advantage has not been established."}
              </div>
            )}
          </div>
        )}

        {(section === "publications" || section === "artifacts") && (
          <div>
            <h2 style={{ margin: "0 0 10px", fontSize: "17px" }}>Published Research Artifacts ({artifacts.length})</h2>
            <ul style={{ margin: 0, paddingLeft: "18px", fontSize: "12px", lineHeight: 1.8 }}>
              {artifacts.slice(0, 30).map((a: any, i: number) => (
                <li key={i}><code>{a.stage ? `${a.stage}/${a.filename}` : JSON.stringify(a)}</code></li>
              ))}
            </ul>
          </div>
        )}

        {section === "glossary" && (
          <div>
            <h2 style={{ margin: "0 0 10px", fontSize: "17px" }}>Scientific Glossary</h2>
            <input value={glossaryFilter} onChange={(e) => setGlossaryFilter(e.target.value)} placeholder="Search glossary..." style={{ padding: "7px 10px", borderRadius: "6px", border: "1px solid #CBD5E1", width: "240px", marginBottom: "12px", fontSize: "12px" }} />
            {filteredGlossary.map((g) => (
              <div key={g.term} style={{ padding: "8px 0", borderBottom: "1px solid #F1F5F9", fontSize: "13px" }}>
                <strong>{g.term}:</strong> {g.def}
              </div>
            ))}
          </div>
        )}

        {(section === "methylation" || section === "classical" || section === "quantum" || section === "hybrid" || section === "visualizations" || section === "ethics") && (
          <div style={{ fontSize: "13px", lineHeight: 1.6 }}>
            <h2 style={{ margin: "0 0 10px", fontSize: "17px" }}>{section.toUpperCase()}</h2>
            {section === "ethics" ? (
              <div style={{ padding: "14px", background: "#FEF2F2", border: "1px solid #FECACA", borderRadius: "8px", color: "#991B1B" }}>
                Q-Cancer Intelligence is an academic research initiative. Results displayed in this educational explorer are research findings and must not be interpreted as medical diagnoses, treatment recommendations, or proof of clinical validity.
              </div>
            ) : (
              <p>
                Explore this topic through our structured 10-course curriculum and published GSE149438 / GSE148663 / GSE214344 artifacts. All results are exploratory and subject to fail-closed <code>registry_guard</code> governance.
              </p>
            )}
          </div>
        )}
      </div>
    </div>
  );
};

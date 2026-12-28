import React, { useState } from "react";

interface InteractiveLabsProps {
  datasets: any[];
}

const LABS = [
  { id: 1, title: "DNA Double Helix", tag: "Molecular" },
  { id: 2, title: "DNA Methylation", tag: "Epigenetics" },
  { id: 3, title: "cfDNA Fragments", tag: "Liquid Biopsy" },
  { id: 4, title: "GEO Dataset Lab", tag: "Genomics" },
  { id: 5, title: "Classical ML", tag: "AI / ML" },
  { id: 6, title: "Quantum Circuit", tag: "Quantum" },
  { id: 7, title: "Quantum ML", tag: "QSVM / VQC" },
  { id: 8, title: "Hybrid Pipeline", tag: "Workflow" },
];

export const InteractiveLabs: React.FC<InteractiveLabsProps> = ({ datasets }) => {
  const [activeLab, setActiveLab] = useState<number>(1);
  const [dnaSeq, setDnaSeq] = useState<string>("ATGCCGTA");
  const [cpgSites, setCpgSites] = useState<boolean[]>([false, true, false, true, false]);
  const [ctdnaPct, setCtdnaPct] = useState<number>(18);
  const [threshold, setThreshold] = useState<number>(55);
  const [qGate, setQGate] = useState<"H" | "X" | "Z">("H");
  const [noisePct, setNoisePct] = useState<number>(5);

  const comp = (s: string) =>
    s
      .toUpperCase()
      .split("")
      .map((b) => ({ A: "T", T: "A", G: "C", C: "G" }[b] || "?"))
      .join("");

  const methCount = cpgSites.filter(Boolean).length;
  const exprPct = Math.max(5, 100 - methCount * 19);

  const sens = Math.max(35, 105 - threshold);
  const spec = Math.min(96, threshold + 18);

  return (
    <div style={{ display: "flex", flexDirection: "column", gap: "18px" }}>
      <div style={{ background: "linear-gradient(135deg, #4B2878 0%, #7041A6 100%)", color: "#fff", borderRadius: "12px", padding: "20px 24px", display: "flex", justifyContent: "space-between", alignItems: "center", flexWrap: "wrap", gap: "12px" }}>
        <div>
          <div style={{ fontSize: "11px", fontWeight: 700, letterSpacing: "0.08em", color: "#E9DDF8" }}>INTERACTIVE VIRTUAL LABORATORY</div>
          <h2 style={{ margin: "4px 0 0", fontSize: "20px", fontWeight: 700 }}>Hands-On Scientific &amp; Quantum ML Experiments</h2>
        </div>
        <div style={{ fontSize: "12px", background: "rgba(255,255,255,0.14)", padding: "6px 12px", borderRadius: "999px" }}>
          Educational Simulation Environment
        </div>
      </div>

      <div style={{ display: "flex", gap: "8px", flexWrap: "wrap" }}>
        {LABS.map((lab) => {
          const active = activeLab === lab.id;
          return (
            <button
              key={lab.id}
              onClick={() => setActiveLab(lab.id)}
              style={{
                padding: "9px 14px",
                borderRadius: "8px",
                border: active ? "1px solid #7041A6" : "1px solid #E8DFF0",
                background: active ? "#7041A6" : "#FFFFFF",
                color: active ? "#FFFFFF" : "#4B2878",
                cursor: "pointer",
                fontSize: "13px",
                fontWeight: active ? 600 : 500,
                boxShadow: active ? "0 4px 12px rgba(36,104,200,0.22)" : "none",
              }}
            >
              {lab.id}. {lab.title}
            </button>
          );
        })}
      </div>

      <div style={{ background: "#FFFFFF", border: "1px solid #E8DFF0", borderRadius: "12px", padding: "24px", boxShadow: "0 2px 10px rgba(20,44,70,0.04)" }}>
        {activeLab === 1 && (
          <div>
            <h3 style={{ margin: "0 0 6px", color: "#4B2878" }}>Lab 1: DNA Double Helix Builder</h3>
            <p style={{ fontSize: "13px", color: "#64748B", marginTop: 0 }}>Click nucleotides to build a 5'→3' strand and observe antiparallel pairing &amp; hydrogen bonds.</p>
            <div style={{ display: "flex", gap: "8px", marginBottom: "14px", flexWrap: "wrap" }}>
              {["A", "T", "G", "C"].map((b) => (
                <button key={b} onClick={() => setDnaSeq((s) => (s.length < 14 ? s + b : s))} style={{ padding: "8px 16px", borderRadius: "6px", border: "1px solid #7041A6", background: "#E9DDF8", color: "#4B2878", fontWeight: 700, cursor: "pointer" }}>
                  + {b}
                </button>
              ))}
              <button onClick={() => setDnaSeq("ATGCCGTA")} style={{ padding: "8px 14px", borderRadius: "6px", border: "none", background: "#F1F5F9", cursor: "pointer", fontSize: "12px" }}>
                Reset
              </button>
            </div>
            <div style={{ fontFamily: "monospace", fontSize: "16px", background: "#F8FAFC", padding: "16px", borderRadius: "8px", border: "1px solid #E8DFF0", lineHeight: 1.8 }}>
              <div style={{ color: "#7041A6", fontWeight: 700 }}>5'- {dnaSeq} -3'</div>
              <div style={{ color: "#8064CC" }}>{"    "}{dnaSeq.split("").map((b) => (b === "G" || b === "C" ? "⋮" : ":")).join("")} (2 H-bonds A-T, 3 H-bonds G-C)</div>
              <div style={{ color: "#8B5CC7", fontWeight: 700 }}>3'- {comp(dnaSeq)} -5'</div>
            </div>
          </div>
        )}

        {activeLab === 2 && (
          <div>
            <h3 style={{ margin: "0 0 6px", color: "#4B2878" }}>Lab 2: DNA Methylation &amp; Gene Expression Simulator</h3>
            <p style={{ fontSize: "13px", color: "#64748B", marginTop: 0 }}>Toggle CpG sites in a simulated promoter island to observe illustrative gene expression changes.</p>
            <div style={{ display: "flex", gap: "10px", flexWrap: "wrap", margin: "14px 0" }}>
              {cpgSites.map((m, i) => (
                <button key={i} onClick={() => { const n = [...cpgSites]; n[i] = !n[i]; setCpgSites(n); }} style={{ padding: "10px 14px", borderRadius: "8px", border: "none", cursor: "pointer", fontWeight: 600, background: m ? "#8064CC" : "#E8DFF0", color: m ? "#fff" : "#4B2878" }}>
                  CpG-{i + 1}: {m ? "Methylated (5mC)" : "Unmethylated"}
                </button>
              ))}
            </div>
            <div style={{ background: "#F8FAFC", padding: "14px", borderRadius: "8px", border: "1px solid #E8DFF0" }}>
              <div style={{ fontSize: "13px", marginBottom: "6px" }}>Illustrative Gene Expression: <strong>{exprPct}%</strong></div>
              <div style={{ height: "12px", background: "#E8DFF0", borderRadius: "999px", overflow: "hidden" }}>
                <div style={{ width: `${exprPct}%`, height: "100%", background: "#259B75", transition: "width 0.25s ease" }} />
              </div>
            </div>
          </div>
        )}

        {activeLab === 3 && (
          <div>
            <h3 style={{ margin: "0 0 6px", color: "#4B2878" }}>Lab 3: Plasma cfDNA vs ctDNA Fragmentation Lab</h3>
            <label style={{ fontSize: "13px", color: "#475569" }}>Simulated ctDNA fraction: <strong>{ctdnaPct}%</strong></label>
            <input type="range" min={1} max={50} value={ctdnaPct} onChange={(e) => setCtdnaPct(Number(e.target.value))} style={{ display: "block", width: "320px", margin: "12px 0" }} />
            <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: "12px" }}>
              <div style={{ padding: "12px", background: "#E9DDF8", borderRadius: "8px" }}>Normal cfDNA (~167 bp): <strong>{100 - ctdnaPct}%</strong></div>
              <div style={{ padding: "12px", background: "#F5F3FF", borderRadius: "8px" }}>Shortened ctDNA (~145 bp): <strong>{ctdnaPct}%</strong></div>
            </div>
          </div>
        )}

        {activeLab === 4 && (
          <div>
            <h3 style={{ margin: "0 0 6px", color: "#4B2878" }}>Lab 4: GEO Public Metadata Explorer</h3>
            <div style={{ fontSize: "13px", maxHeight: "260px", overflowY: "auto" }}>
              {datasets.map((d) => (
                <div key={d.accession} style={{ padding: "8px 0", borderBottom: "1px solid #F1F5F9" }}>
                  <strong style={{ color: "#7041A6" }}>{d.accession}</strong> — {d.biological_material} ({d.samples} samples) · <code>{d.status}</code>
                </div>
              ))}
            </div>
          </div>
        )}

        {activeLab === 5 && (
          <div>
            <h3 style={{ margin: "0 0 6px", color: "#4B2878" }}>Lab 5: Classical ML Decision Threshold Lab</h3>
            <label style={{ fontSize: "13px", color: "#475569" }}>Classification Threshold: <strong>{threshold}%</strong></label>
            <input type="range" min={10} max={90} value={threshold} onChange={(e) => setThreshold(Number(e.target.value))} style={{ display: "block", width: "320px", margin: "12px 0" }} />
            <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: "12px", fontSize: "13px" }}>
              <div style={{ padding: "12px", background: "#ECFDF5", borderRadius: "8px" }}>Simulated Sensitivity: <strong>{sens}%</strong></div>
              <div style={{ padding: "12px", background: "#E9DDF8", borderRadius: "8px" }}>Simulated Specificity: <strong>{spec}%</strong></div>
            </div>
          </div>
        )}

        {activeLab === 6 && (
          <div>
            <h3 style={{ margin: "0 0 6px", color: "#4B2878" }}>Lab 6: Quantum Circuit &amp; Gate Simulator</h3>
            <div style={{ display: "flex", gap: "8px", margin: "12px 0" }}>
              {(["H", "X", "Z"] as const).map((g) => (
                <button key={g} onClick={() => setQGate(g)} style={{ padding: "8px 16px", borderRadius: "6px", border: "none", cursor: "pointer", fontWeight: 700, background: qGate === g ? "#8064CC" : "#E8DFF0", color: qGate === g ? "#fff" : "#4B2878" }}>
                  Apply {g} Gate
                </button>
              ))}
            </div>
            <div style={{ padding: "14px", background: "#F5F3FF", borderRadius: "8px", fontSize: "13px", color: "#4C1D95" }}>
              {qGate === "H" && "Hadamard (H) on |0⟩ → (|0⟩ + |1⟩)/√2 · P(0) = 50%, P(1) = 50%"}
              {qGate === "X" && "Pauli-X on |0⟩ → |1⟩ · P(0) = 0%, P(1) = 100%"}
              {qGate === "Z" && "Pauli-Z on |0⟩ → |0⟩ · P(0) = 100%, P(1) = 0%"}
            </div>
          </div>
        )}

        {activeLab === 7 && (
          <div>
            <h3 style={{ margin: "0 0 6px", color: "#4B2878" }}>Lab 7: Quantum ML Noise &amp; Kernel Lab</h3>
            <label style={{ fontSize: "13px", color: "#475569" }}>Simulated Depolarizing Noise: <strong>{noisePct}%</strong></label>
            <input type="range" min={0} max={25} value={noisePct} onChange={(e) => setNoisePct(Number(e.target.value))} style={{ display: "block", width: "320px", margin: "12px 0" }} />
            <div style={{ padding: "12px", background: "#F8FAFC", borderRadius: "8px", fontSize: "13px" }}>
              Estimated Kernel Fidelity: <strong>{Math.max(50, 100 - noisePct * 1.8).toFixed(1)}%</strong> (Illustrative simulation)
            </div>
          </div>
        )}

        {activeLab === 8 && (
          <div>
            <h3 style={{ margin: "0 0 6px", color: "#4B2878" }}>Lab 8: Hybrid Quantum-Classical Pipeline Lab</h3>
            <div style={{ padding: "14px", background: "#F8FAFC", borderRadius: "8px", fontSize: "13px", lineHeight: 1.7 }}>
              <strong>Methylation Matrix</strong> → <strong>Fold-Safe Imputer + Scaler</strong> → <strong>SelectKBest (k=2..4)</strong> → <strong>Quantum Feature Map</strong> → <strong>Classical SVM / Optimizer</strong>
            </div>
          </div>
        )}
      </div>
    </div>
  );
};

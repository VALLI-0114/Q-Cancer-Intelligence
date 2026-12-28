import React, { useEffect, useState } from "react";

interface ChallengeAlignmentProps {
  apiBase: string;
  token: string;
}

export const ChallengeAlignment: React.FC<ChallengeAlignmentProps> = ({ apiBase, token }) => {
  const [workstreams, setWorkstreams] = useState<any[]>([]);
  const [statComp, setStatComp] = useState<any>(null);
  const [nSamples, setNSamples] = useState<number>(100);
  const [collectionCost, setCollectionCost] = useState<number>(15);
  const [extractionCost, setExtractionCost] = useState<number>(35);
  const [assayCost, setAssayCost] = useState<number>(180);
  const [computeCost, setComputeCost] = useState<number>(2);
  const [costResult, setCostResult] = useState<any>(null);

  const headers = { "Content-Type": "application/json", Authorization: `Bearer ${token}` };

  useEffect(() => {
    Promise.all([
      fetch(`${apiBase}/api/researcher/challenge-alignment`, { headers }).then((r) => (r.ok ? r.json() : null)),
      fetch(`${apiBase}/api/researcher/statistical-comparison`, { headers }).then((r) => (r.ok ? r.json() : null)),
    ])
      .then(([d, s]) => {
        if (d?.workstreams) setWorkstreams(d.workstreams);
        if (s) setStatComp(s);
      })
      .catch(() => {});
  }, [apiBase, token]);

  const handleCalculateCost = async (e: React.FormEvent) => {
    e.preventDefault();
    const res = await fetch(`${apiBase}/api/researcher/cost-feasibility`, {
      method: "POST",
      headers,
      body: JSON.stringify({
        n_samples: nSamples,
        collection_cost: collectionCost,
        extraction_cost: extractionCost,
        assay_cost: assayCost,
        compute_cost: computeCost,
      }),
    });
    if (res.ok) setCostResult(await res.json());
  };

  return (
    <div style={{ display: "flex", flexDirection: "column", gap: "20px" }}>
      <div style={{ background: "#fff", border: "1px solid #E8DFF0", borderRadius: "12px", padding: "20px" }}>
        <h2 style={{ margin: "0 0 6px", color: "#4B2878" }}>Challenge Alignment &amp; Research Validation</h2>
        <p style={{ margin: 0, fontSize: "13px", color: "#72667D" }}>
          Six major research workstreams evaluated against actual backend records and fail-closed <code>registry_guard</code> governance. Targets are experimental hypotheses, not guaranteed outcomes.
        </p>
      </div>

      <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fit, minmax(320px, 1fr))", gap: "16px" }}>
        {workstreams.map((ws) => (
          <div key={ws.id} style={{ background: "#fff", border: "1px solid #E8DFF0", borderRadius: "12px", padding: "18px" }}>
            <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: "8px" }}>
              <strong style={{ color: "#4B2878", fontSize: "15px" }}>{ws.title}</strong>
              <span style={{ fontSize: "11px", padding: "3px 8px", borderRadius: "999px", background: "#E9DDF8", color: "#4B2878", fontWeight: 700 }}>{ws.status}</span>
            </div>
            <div style={{ fontSize: "12px", color: "#72667D", marginBottom: "6px" }}><strong>Eligible Datasets:</strong> {(ws.eligible_datasets || []).join(", ")}</div>
            <div style={{ fontSize: "13px", color: "#30233D", marginBottom: "6px" }}><strong>Latest Verified Result:</strong> {ws.latest_result}</div>
            <div style={{ fontSize: "12px", color: "#C64C62", marginBottom: "6px" }}><strong>Limitations:</strong> {ws.limitations}</div>
            {ws.id === "WS-1" && statComp?.paired_bal_acc_diff_95_ci && (
              <div style={{ fontSize: "12px", color: "#4B2878", background: "#F5F0FB", padding: "6px 8px", borderRadius: "6px", marginBottom: "6px" }}>
                <strong>Paired 95% CI:</strong> [{statComp.paired_bal_acc_diff_95_ci.join(", ")}] · McNemar χ² = {statComp.mcnemar_chi2}
              </div>
            )}
            <div style={{ fontSize: "12px", color: "#7041A6" }}><strong>Next Action:</strong> {ws.next_action}</div>
          </div>
        ))}
      </div>

      <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: "20px" }}>
        <form onSubmit={handleCalculateCost} style={{ background: "#fff", border: "1px solid #E8DFF0", borderRadius: "12px", padding: "20px", fontSize: "13px" }}>
          <h3 style={{ margin: "0 0 10px", color: "#4B2878" }}>Screening Cost Feasibility Calculator</h3>
          <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: "8px", marginBottom: "10px" }}>
            <label>Samples: <input type="number" value={nSamples} onChange={(e) => setNSamples(Number(e.target.value))} style={{ width: "100%", padding: "6px", borderRadius: "6px", border: "1px solid #E8DFF0" }} /></label>
            <label>Collection ($): <input type="number" value={collectionCost} onChange={(e) => setCollectionCost(Number(e.target.value))} style={{ width: "100%", padding: "6px", borderRadius: "6px", border: "1px solid #E8DFF0" }} /></label>
            <label>Extraction ($): <input type="number" value={extractionCost} onChange={(e) => setExtractionCost(Number(e.target.value))} style={{ width: "100%", padding: "6px", borderRadius: "6px", border: "1px solid #E8DFF0" }} /></label>
            <label>Assay ($): <input type="number" value={assayCost} onChange={(e) => setAssayCost(Number(e.target.value))} style={{ width: "100%", padding: "6px", borderRadius: "6px", border: "1px solid #E8DFF0" }} /></label>
            <label>Compute ($): <input type="number" value={computeCost} onChange={(e) => setComputeCost(Number(e.target.value))} style={{ width: "100%", padding: "6px", borderRadius: "6px", border: "1px solid #E8DFF0" }} /></label>
          </div>
          <button type="submit" style={{ padding: "8px 16px", background: "#7041A6", color: "#fff", border: "none", borderRadius: "8px", cursor: "pointer", fontWeight: 600 }}>
            Calculate Estimated Cost
          </button>
          {costResult && (
            <div style={{ marginTop: "10px", padding: "10px", background: "#FBF9FE", borderRadius: "8px", border: "1px solid #E8DFF0" }}>
              <div><strong>Per Sample:</strong> ${costResult.cost_per_sample} | <strong>Total ({costResult.n_samples} samples):</strong> ${costResult.total_estimated_cost}</div>
              <div style={{ fontSize: "11px", color: "#72667D", marginTop: "4px" }}>{costResult.note}</div>
            </div>
          )}
        </form>

        <div style={{ background: "#FBF9FE", border: "1px solid #E8DFF0", borderRadius: "12px", padding: "20px", fontSize: "13px" }}>
          <h3 style={{ margin: "0 0 8px", color: "#4B2878" }}>Treatment-Related Research Stratification</h3>
          <div style={{ padding: "8px 10px", background: "#FEF2F2", border: "1px solid #FECACA", borderRadius: "6px", color: "#991B1B", fontWeight: 600, marginBottom: "10px" }}>
            Exploratory research stratification — not a clinical decision-support tool.
          </div>
          <p style={{ margin: 0, color: "#30233D", lineHeight: 1.6 }}>
            Subtype stratification (PDAC, ESCC, HCC, CRC, GC, EAC in GSE149438) is strictly exploratory. No personalized treatment recommendations or clinical effectiveness claims are generated.
          </p>
        </div>
      </div>
    </div>
  );
};

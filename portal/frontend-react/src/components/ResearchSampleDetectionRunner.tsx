import React, { useState } from "react";

interface ResearchSampleDetectionRunnerProps {
  apiBase: string;
  token: string;
}

export const ResearchSampleDetectionRunner: React.FC<ResearchSampleDetectionRunnerProps> = ({ apiBase, token }) => {
  const [fileName, setFileName] = useState<string>("");
  const [csvText, setCsvText] = useState<string>("");
  const [analysisId, setAnalysisId] = useState<string>("");
  const [validation, setValidation] = useState<any>(null);
  const [prepStatus, setPrepStatus] = useState<string>("");
  const [results, setResults] = useState<any>(null);
  const [error, setError] = useState<string>("");

  const headers = { "Content-Type": "application/json", Authorization: `Bearer ${token}` };

  const handleDownloadTemplate = async () => {
    const res = await fetch(`${apiBase}/api/researcher/detection/template`, { headers });
    if (!res.ok) return;
    const data = await res.json();
    const blob = new Blob([data.csv_content], { type: "text/csv" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = data.filename || "gse149438_methylation_template.csv";
    a.click();
    URL.revokeObjectURL(url);
  };

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;
    setFileName(file.name);
    setError("");
    setValidation(null);
    setPrepStatus("");
    setResults(null);
    const reader = new FileReader();
    reader.onload = () => setCsvText(String(reader.result || ""));
    reader.readAsText(file);
  };

  const handleAutoRun = async () => {
    setError("");
    setValidation(null);
    setPrepStatus("");
    setResults(null);
    const res = await fetch(`${apiBase}/api/researcher/detection/auto-run`, {
      method: "POST",
      headers,
      body: JSON.stringify({ filename: fileName || "sample.csv", csv_text: csvText }),
    });
    const data = await res.json();
    if (!res.ok) {
      setError(data.detail || "Automated analysis failed.");
      return;
    }
    setAnalysisId(data.analysis_id);
    setValidation(data.validation);
    if (data.pipeline_state !== "FAILED") {
      setPrepStatus(`Pipeline State: ${data.pipeline_state} (Feature alignment -> Training-time SimpleImputer -> StandardScaler -> SelectKBest)`);
      setResults(data.results);
    }
  };

  return (
    <div style={{ background: "#fff", border: "1px solid #E8DFF0", borderRadius: "12px", padding: "20px", marginTop: "20px" }}>
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", flexWrap: "wrap", gap: "10px", marginBottom: "12px" }}>
        <div>
          <h3 style={{ margin: 0, color: "#4B2878" }}>Research Sample Detection Runner</h3>
          <div style={{ fontSize: "12px", color: "#72667D" }}>
            Upload DNA Methylation CSV → Data Validation → Preprocessing → RBF SVM + 2-Qubit QSVM → Research Detection Insights
          </div>
        </div>
        <button onClick={handleDownloadTemplate} style={{ padding: "7px 12px", background: "#E9DDF8", color: "#4B2878", border: "1px solid #D8C6EC", borderRadius: "6px", cursor: "pointer", fontSize: "12px", fontWeight: 600 }}>
          Download 115-Feature CSV Template
        </button>
      </div>

      <div style={{ display: "flex", gap: "10px", alignItems: "center", flexWrap: "wrap", marginBottom: "12px" }}>
        <input type="file" accept=".csv" onChange={handleFileChange} style={{ fontSize: "13px" }} />
        <button
          onClick={handleAutoRun}
          disabled={!csvText}
          style={{ padding: "8px 16px", background: csvText ? "#7041A6" : "#958AA0", color: "#fff", border: "none", borderRadius: "6px", cursor: csvText ? "pointer" : "not-allowed", fontSize: "12px", fontWeight: 600 }}
        >
          Run Research Analysis
        </button>
      </div>

      {error && <div style={{ padding: "10px", background: "#FEF2F2", border: "1px solid #FECACA", borderRadius: "6px", color: "#C64C62", fontSize: "12px", marginBottom: "10px" }}>{error}</div>}

      {validation && (
        <div style={{ padding: "12px", background: "#F5F0FB", borderRadius: "8px", border: "1px solid #E8DFF0", fontSize: "12px", marginBottom: "10px" }}>
          <strong>Validation State: {validation.state}</strong> · Samples: {validation.total_samples} · Features: {validation.total_features} · Missing: {validation.missing_values} · Non-numeric: {validation.non_numeric_values}
          {validation.missing_features?.length > 0 && (
            <div style={{ color: "#C64C62", marginTop: "4px" }}>Missing features (first 10): {validation.missing_features.join(", ")}</div>
          )}
        </div>
      )}

      {prepStatus && (
        <div style={{ padding: "10px", background: "#FBF9FE", borderRadius: "8px", border: "1px solid #E8DFF0", fontSize: "12px", marginBottom: "10px" }}>
          <strong>Preprocessing Applied:</strong> {prepStatus}
        </div>
      )}

      {results && (
        <div style={{ padding: "14px", background: "#FBF9FE", borderRadius: "8px", border: "1px solid #E8DFF0", fontSize: "12px" }}>
          <div><strong>RBF SVM:</strong> {results.rbf_svm?.status} {results.rbf_svm?.predicted_classes ? `— ${results.rbf_svm.predicted_classes.join(", ")} (Scores: ${results.rbf_svm.decision_scores.join(", ")})` : results.rbf_svm?.reason}</div>
          <div style={{ marginTop: "6px" }}><strong>2-Qubit QSVM:</strong> {results.qsvm_2q?.status} {results.qsvm_2q?.predicted_classes ? `— ${results.qsvm_2q.predicted_classes.join(", ")} (Scores: ${results.qsvm_2q.decision_scores.join(", ")})` : results.qsvm_2q?.reason}</div>
          {results.model_agreement !== null && results.model_agreement !== undefined && (
            <div style={{ marginTop: "6px", color: "#4B2878" }}><strong>Model Agreement:</strong> {(results.model_agreement * 100).toFixed(1)}%</div>
          )}
          <div style={{ marginTop: "8px", color: "#C64C62", fontWeight: 600 }}>{results.disclaimer}</div>
        </div>
      )}
    </div>
  );
};

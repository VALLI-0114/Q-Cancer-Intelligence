import React, { useEffect, useState } from "react";
import { ChallengeAlignment } from "./ChallengeAlignment";
import { DetectionWorkflow } from "./DetectionWorkflow";
import { ResearchSampleDetectionRunner } from "./ResearchSampleDetectionRunner";

interface ResearcherWorkspaceProps {
  apiBase: string;
  token: string;
  userEmail: string;
  userName: string;
  datasets: any[];
  models: any[];
  quantum: any;
  artifacts: any[];
  summary: any;
  onLogout: () => void;
}

const SIDEBAR_ITEMS = [
  { id: "overview", label: "Overview" },
  { id: "workflow", label: "Detection Workflow" },
  { id: "challenge", label: "Challenge Alignment" },
  { id: "validation", label: "Validation Engine" },
  { id: "reproducibility", label: "Reproducibility & Orchestration" },
  { id: "projects", label: "Projects" },
  { id: "datasets", label: "Dataset Registry" },
  { id: "qualification", label: "Dataset Qualification" },
  { id: "preprocessing", label: "Data Preprocessing" },
  { id: "experiments", label: "Experiments" },
  { id: "classical", label: "Classical ML" },
  { id: "quantum", label: "Quantum ML" },
  { id: "hybrid", label: "Hybrid ML" },
  { id: "comparison", label: "Model Comparison" },
  { id: "visualizations", label: "Visualizations" },
  { id: "artifacts", label: "Research Artifacts" },
  { id: "collaboration", label: "Collaboration" },
  { id: "activity", label: "Research Activity" },
  { id: "profile", label: "Profile & Settings" },
];

export const ResearcherWorkspace: React.FC<ResearcherWorkspaceProps> = ({
  apiBase,
  token,
  userEmail,
  userName,
  datasets,
  models,
  quantum,
  artifacts,
  summary,
  onLogout,
}) => {
  const [activeNav, setActiveNav] = useState<string>("overview");
  const [sidebarCollapsed, setSidebarCollapsed] = useState<boolean>(false);
  const [projects, setProjects] = useState<any[]>([]);
  const [experiments, setExperiments] = useState<any[]>([]);
  const [activity, setActivity] = useState<any[]>([]);
  const [qualRequests, setQualRequests] = useState<any[]>([]);
  const [datasetSearch, setDatasetSearch] = useState<string>("");
  const [statusFilter, setStatusFilter] = useState<string>("ALL");
  const [selectedDataset, setSelectedDataset] = useState<any>(null);

  // Qualification request form
  const [qDataset, setQDataset] = useState<string>("GSE122126");
  const [qObjective, setQObjective] = useState<string>("SUPERVISED_CLASSIFICATION");
  const [qEvidence, setQEvidence] = useState<string>("");
  const [qNotes, setQNotes] = useState<string>("");
  const [qMsg, setQMsg] = useState<string>("");

  const [valPillars, setValPillars] = useState<any[]>([]);
  const [valReport, setValReport] = useState<any>(null);
  const [manifests, setManifests] = useState<any[]>([]);
  const [orchDataset, setOrchDataset] = useState<string>("GSE149438");
  const [orchModel, setOrchModel] = useState<string>("Quantum Kernel SVM (2q)");
  const [orchMsg, setOrchMsg] = useState<string>("");
  const [orchErr, setOrchErr] = useState<string>("");

  // Editable Researcher Profile
  const [profile, setProfile] = useState<any>({
    full_name: userName,
    email: userEmail,
    institution: "",
    department: "",
    designation: "Researcher",
    specialization: "DNA Methylation & QML",
    orcid: "",
    email_notifications: true,
  });
  const [profileMsg, setProfileMsg] = useState<string>("");

  // Collaboration state
  const [collabEmail, setCollabEmail] = useState<string>("");
  const [collabList, setCollabList] = useState<any[]>([
    { email: "admin@qcancer.org", role: "Platform Reviewer", project: "PRJ-001", status: "ACTIVE" },
  ]);
  const [projTitle, setProjTitle] = useState<string>("");
  const [projDesc, setProjDesc] = useState<string>("");
  const [projMsg, setProjMsg] = useState<string>("");

  // New experiment form
  const [expDataset, setExpDataset] = useState<string>("GSE149438");
  const [expObjective, setExpObjective] = useState<string>("SUPERVISED_CLASSIFICATION");
  const [expModel, setExpModel] = useState<string>("Quantum Kernel SVM (2q)");
  const [expMsg, setExpMsg] = useState<string>("");
  const [expErr, setExpErr] = useState<string>("");

  const headers = {
    "Content-Type": "application/json",
    Authorization: `Bearer ${token}`,
  };

  const fetchResearcherData = async () => {
    try {
      const [pRes, eRes, aRes, qRes, prRes, vRes, mRes] = await Promise.all([
        fetch(`${apiBase}/api/researcher/projects`, { headers }),
        fetch(`${apiBase}/api/researcher/experiments`, { headers }),
        fetch(`${apiBase}/api/researcher/activity`, { headers }),
        fetch(`${apiBase}/api/researcher/qualification-requests`, { headers }),
        fetch(`${apiBase}/api/researcher/profile`, { headers }),
        fetch(`${apiBase}/api/researcher/validation-engine`, { headers }),
        fetch(`${apiBase}/api/researcher/reproducibility/manifests`, { headers }),
      ]);
      if (mRes.ok) {
        const mData = await mRes.json();
        setManifests(mData.manifests || []);
      }
      if (vRes.ok) {
        const vData = await vRes.json();
        setValPillars(vData.pillars || []);
      }
      if (prRes.ok) {
        const prData = await prRes.json();
        if (prData.profile) setProfile(prData.profile);
      }
      if (pRes.ok) {
        const pData = await pRes.json();
        setProjects(pData.projects || []);
      }
      if (eRes.ok) {
        const eData = await eRes.json();
        setExperiments(eData.experiments || []);
      }
      if (aRes.ok) {
        const aData = await aRes.json();
        setActivity(aData.logs || []);
      }
      if (qRes.ok) {
        const qData = await qRes.json();
        setQualRequests(qData.requests || []);
      }
    } catch {
      // keep existing state on transient error
    }
  };

  useEffect(() => {
    fetchResearcherData();
  }, [token]);

  const handleSaveProfile = async (e: React.FormEvent) => {
    e.preventDefault();
    setProfileMsg("");
    const res = await fetch(`${apiBase}/api/researcher/profile`, {
      method: "PUT",
      headers,
      body: JSON.stringify(profile),
    });
    if (res.ok) setProfileMsg("Researcher profile & settings saved.");
    else setProfileMsg("Failed to save profile.");
  };

  const handleInviteCollaborator = (e: React.FormEvent) => {
    e.preventDefault();
    if (!collabEmail.trim()) return;
    setCollabList([...collabList, { email: collabEmail.trim(), role: "Collaborator", project: projects[0]?.id || "PRJ-001", status: "INVITED" }]);
    setCollabEmail("");
  };

  const handleCreateProject = async (e: React.FormEvent) => {
    e.preventDefault();
    setProjMsg("");
    const res = await fetch(`${apiBase}/api/researcher/projects`, {
      method: "POST",
      headers,
      body: JSON.stringify({ title: projTitle, description: projDesc, datasets: ["GSE149438"] }),
    });
    if (res.ok) {
      setProjTitle("");
      setProjDesc("");
      setProjMsg("Project created.");
      fetchResearcherData();
    } else {
      const err = await res.json();
      setProjMsg(err.detail || "Failed to create project.");
    }
  };

  const handleCreateExperiment = async (e: React.FormEvent) => {
    e.preventDefault();
    setExpMsg("");
    setExpErr("");
    const res = await fetch(`${apiBase}/api/researcher/experiments`, {
      method: "POST",
      headers,
      body: JSON.stringify({ dataset: expDataset, research_objective: expObjective, model_family: expModel, seed: 42, cv_folds: 5 }),
    });
    const data = await res.json();
    if (res.ok) {
      setExpMsg(`Queued ${data.experiment?.id} (${expObjective}) on ${expDataset}.`);
      fetchResearcherData();
    } else {
      setExpErr(data.detail || "Experiment blocked by registry_guard.");
    }
  };

  const handleSubmitQualificationRequest = async (e: React.FormEvent) => {
    e.preventDefault();
    setQMsg("");
    const res = await fetch(`${apiBase}/api/researcher/qualification-requests`, {
      method: "POST",
      headers,
      body: JSON.stringify({
        dataset: qDataset,
        proposed_objective: qObjective,
        supporting_evidence: qEvidence,
        metadata_notes: qNotes,
      }),
    });
    if (res.ok) {
      setQEvidence("");
      setQNotes("");
      setQMsg("Qualification re-evaluation request submitted for Administrator review.");
      fetchResearcherData();
    } else {
      const err = await res.json();
      setQMsg(err.detail || "Failed to submit request.");
    }
  };

  const uniqueStatuses = Array.from(new Set(datasets.map((d) => d.status).filter(Boolean)));
  const filteredDatasets = datasets.filter((d) => {
    const matchesSearch =
      d.accession?.toLowerCase().includes(datasetSearch.toLowerCase()) ||
      d.biological_material?.toLowerCase().includes(datasetSearch.toLowerCase()) ||
      d.status?.toLowerCase().includes(datasetSearch.toLowerCase());
    const matchesStatus = statusFilter === "ALL" || d.status === statusFilter;
    return matchesSearch && matchesStatus;
  });

  const selectedExpDatasetObj = datasets.find((d) => d.accession === expDataset);
  const getPermittedObjectives = (d: any): string[] => {
    if (!d) return [];
    const objs = ["METADATA_EXPLORATION", "LABEL_VERIFICATION"];
    const st = String(d.status || "").toUpperCase();
    const pu = Array.isArray(d.permitted_uses) ? d.permitted_uses.join(" ").toUpperCase() : "";
    if (st.includes("UNSUPERVISED") || st.includes("APPROVED_WITH_RESTRICTIONS") || st.includes("APPROVED_FOR_SEPARATE_RESEARCH")) {
      objs.push("UNSUPERVISED_CLUSTERING", "EXPLORATORY_ANALYSIS");
    }
    if (pu.includes("CLASSIFICATION") || pu.includes("EXTERNAL_VALIDATION") || st.includes("APPROVED_WITH_RESTRICTIONS") || st.includes("APPROVED_FOR_SEPARATE_RESEARCH")) {
      objs.push("SUPERVISED_CLASSIFICATION", "SEPARATE_RESEARCH");
    }
    return objs;
  };
  const expPermittedObjectives = getPermittedObjectives(selectedExpDatasetObj);
  const isExpObjectiveAllowed = expPermittedObjectives.includes(expObjective);

  const activeLabel = SIDEBAR_ITEMS.find((i) => i.id === activeNav)?.label || "Overview";

  return (
    <div style={{ display: "flex", minHeight: "100vh", background: "#F5F0FB", color: "#17263D", fontFamily: "Times New Roman, Times, serif" }}>
      {/* Collapsible Sidebar */}
      <aside
        style={{
          width: sidebarCollapsed ? "64px" : "250px",
          background: "#4B2878",
          color: "#FFFFFF",
          display: "flex",
          flexDirection: "column",
          transition: "width 0.2s ease",
          flexShrink: 0,
        }}
      >
        <div style={{ padding: "18px 16px", borderBottom: "1px solid rgba(255,255,255,0.12)", display: "flex", justifyContent: "space-between", alignItems: "center" }}>
          {!sidebarCollapsed && (
            <div>
              <div style={{ fontWeight: 700, fontSize: "15px", letterSpacing: "0.02em" }}>Q-Cancer</div>
              <div style={{ fontSize: "11px", color: "#E9DDF8" }}>Researcher Workspace</div>
            </div>
          )}
          <button
            onClick={() => setSidebarCollapsed(!sidebarCollapsed)}
            style={{ background: "rgba(255,255,255,0.1)", border: "none", color: "#fff", borderRadius: "6px", padding: "4px 8px", cursor: "pointer" }}
            title="Toggle sidebar"
          >
            {sidebarCollapsed ? "»" : "«"}
          </button>
        </div>

        <nav style={{ flex: 1, overflowY: "auto", padding: "10px 8px" }}>
          {SIDEBAR_ITEMS.map((item) => {
            const active = activeNav === item.id;
            return (
              <button
                key={item.id}
                onClick={() => setActiveNav(item.id)}
                style={{
                  width: "100%",
                  textAlign: "left",
                  padding: "9px 12px",
                  marginBottom: "3px",
                  borderRadius: "6px",
                  border: "none",
                  cursor: "pointer",
                  fontSize: "13px",
                  fontWeight: active ? 600 : 400,
                  background: active ? "#7041A6" : "transparent",
                  color: active ? "#FFFFFF" : "#CBD5E1",
                  whiteSpace: "nowrap",
                  overflow: "hidden",
                  textOverflow: "ellipsis",
                }}
              >
                {sidebarCollapsed ? item.label.slice(0, 2).toUpperCase() : item.label}
              </button>
            );
          })}
        </nav>

        <div style={{ padding: "12px", borderTop: "1px solid rgba(255,255,255,0.12)" }}>
          {!sidebarCollapsed && (
            <div style={{ fontSize: "12px", color: "#CBD5E1", marginBottom: "8px", overflow: "hidden", textOverflow: "ellipsis" }}>
              {userName || userEmail}
            </div>
          )}
          <button
            onClick={onLogout}
            style={{ width: "100%", padding: "7px 10px", borderRadius: "6px", border: "1px solid rgba(255,255,255,0.25)", background: "transparent", color: "#fff", cursor: "pointer", fontSize: "12px" }}
          >
            {sidebarCollapsed ? "Exit" : "Sign Out"}
          </button>
        </div>
      </aside>

      {/* Main Content */}
      <div style={{ flex: 1, display: "flex", flexDirection: "column", minWidth: 0 }}>
        <header style={{ background: "#FFFFFF", borderBottom: "1px solid #E8DFF0", padding: "14px 24px", display: "flex", justifyContent: "space-between", alignItems: "center" }}>
          <div>
            <div style={{ fontSize: "12px", color: "#64748B" }}>Q-Cancer Intelligence / Researcher / {activeLabel}</div>
            <h1 style={{ margin: "2px 0 0", fontSize: "20px", fontWeight: 700, color: "#4B2878" }}>{activeLabel}</h1>
          </div>
          <div style={{ fontSize: "12px", background: "#E9DDF8", color: "#4B2878", padding: "6px 12px", borderRadius: "999px", fontWeight: 600 }}>
            Research Only · Not Clinically Validated
          </div>
        </header>

        <main style={{ padding: "24px", flex: 1 }}>
          {activeNav === "overview" && (
            <div style={{ display: "flex", flexDirection: "column", gap: "20px" }}>
              {/* Personalized Welcome Header & Quick Actions */}
              <div style={{ background: "#fff", border: "1px solid #E8DFF0", borderRadius: "12px", padding: "20px", display: "flex", justifyContent: "space-between", alignItems: "center", flexWrap: "wrap", gap: "12px" }}>
                <div>
                  <h2 style={{ margin: 0, fontSize: "20px", color: "#4B2878" }}>Welcome, {profile.full_name || userName || userEmail}</h2>
                  <div style={{ fontSize: "13px", color: "#72667D", marginTop: "4px" }}>
                    Scientific Research Command Center · Active Project: <strong>{projects[0]?.title || "GI_CFDNA_GSE149438"}</strong>
                  </div>
                </div>
                <div style={{ display: "flex", gap: "8px", flexWrap: "wrap" }}>
                  <button onClick={() => setActiveNav("projects")} style={{ padding: "8px 12px", background: "#7041A6", color: "#fff", border: "none", borderRadius: "8px", cursor: "pointer", fontSize: "12px" }}>Create / Open Project</button>
                  <button onClick={() => setActiveNav("datasets")} style={{ padding: "8px 12px", background: "#E9DDF8", color: "#4B2878", border: "1px solid #D8C6EC", borderRadius: "8px", cursor: "pointer", fontSize: "12px" }}>Explore Datasets</button>
                  <button onClick={() => setActiveNav("experiments")} style={{ padding: "8px 12px", background: "#E9DDF8", color: "#4B2878", border: "1px solid #D8C6EC", borderRadius: "8px", cursor: "pointer", fontSize: "12px" }}>Start Experiment</button>
                </div>
              </div>

              {/* Pillar 1 & 2: Research Progress & Dataset Intelligence */}
              <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: "20px" }}>
                <div style={{ background: "#fff", border: "1px solid #E8DFF0", borderRadius: "12px", padding: "18px" }}>
                  <h3 style={{ margin: "0 0 10px", fontSize: "16px", color: "#4B2878" }}>1. Research Progress ({projects.length} Active Projects)</h3>
                  {projects.slice(0, 3).map((p) => (
                    <div key={p.id} style={{ padding: "8px 0", borderBottom: "1px solid #F5F0FB", fontSize: "13px", display: "flex", justifyContent: "space-between" }}>
                      <div><strong>{p.id}</strong> — {p.title}</div>
                      <button onClick={() => setActiveNav("projects")} style={{ background: "none", border: "none", color: "#7041A6", cursor: "pointer", fontSize: "12px" }}>Open →</button>
                    </div>
                  ))}
                </div>
                <div style={{ background: "#fff", border: "1px solid #E8DFF0", borderRadius: "12px", padding: "18px" }}>
                  <h3 style={{ margin: "0 0 10px", fontSize: "16px", color: "#4B2878" }}>2. Dataset Intelligence ({datasets.length} Registered)</h3>
                  <div style={{ fontSize: "13px", color: "#30233D", lineHeight: 1.7 }}>
                    <div>• Separate Research Approved: <strong>{datasets.filter((d) => String(d.status).includes("SEPARATE_RESEARCH")).length}</strong></div>
                    <div>• Approved With Restrictions: <strong>{datasets.filter((d) => String(d.status).includes("RESTRICTIONS")).length}</strong></div>
                    <div>• Unsupervised Only: <strong>{datasets.filter((d) => String(d.status).includes("UNSUPERVISED")).length}</strong></div>
                    <div>• Excluded / Needs Verification: <strong>{datasets.filter((d) => String(d.status).includes("EXCLUDED") || String(d.status).includes("VERIFICATION")).length}</strong></div>
                  </div>
                </div>
              </div>

              {/* Pillar 3 & 4: Experiment Monitoring & Featured Scientific Evidence */}
              <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: "20px" }}>
                <div style={{ background: "#fff", border: "1px solid #E8DFF0", borderRadius: "12px", padding: "18px" }}>
                  <h3 style={{ margin: "0 0 10px", fontSize: "16px", color: "#4B2878" }}>3. Experiment Monitoring ({experiments.length} Total)</h3>
                  {experiments.slice(0, 4).map((exp) => (
                    <div key={exp.id} style={{ padding: "6px 0", borderBottom: "1px solid #F5F0FB", fontSize: "12px", display: "flex", justifyContent: "space-between" }}>
                      <span><strong>{exp.id}</strong> ({exp.dataset}) — {exp.model_family}</span>
                      <span style={{ color: "#7041A6", fontWeight: 600 }}>{exp.status}</span>
                    </div>
                  ))}
                </div>
                <div style={{ background: "#FBF9FE", border: "1px solid #E8DFF0", borderRadius: "12px", padding: "18px" }}>
                  <h3 style={{ margin: "0 0 8px", fontSize: "16px", color: "#4B2878" }}>4. Scientific Evidence (GSE149438)</h3>
                  <div style={{ fontSize: "13px", lineHeight: 1.6 }}>
                    <div><strong>2-qubit QSVM:</strong> 0.7211 Balanced Accuracy</div>
                    <div><strong>RBF SVM:</strong> 0.6973 Balanced Accuracy (Diff: +0.0238)</div>
                    <div style={{ marginTop: "6px", color: "#7041A6", fontWeight: 600 }}>Quantum advantage has not been established.</div>
                  </div>
                </div>
              </div>
            </div>
          )}

          {activeNav === "reproducibility" && (
            <div style={{ display: "grid", gridTemplateColumns: "1fr 340px", gap: "20px" }}>
              <div style={{ background: "#fff", border: "1px solid #E8DFF0", borderRadius: "12px", padding: "20px" }}>
                <h2 style={{ margin: "0 0 12px", color: "#4B2878", fontSize: "17px" }}>Immutable Reproducibility Manifests ({manifests.length})</h2>
                {manifests.map((m) => (
                  <div key={m.manifest_id} style={{ padding: "12px", border: "1px solid #E8DFF0", borderRadius: "8px", marginBottom: "10px", fontSize: "12px" }}>
                    <div style={{ fontWeight: 700, color: "#4B2878" }}>{m.manifest_id} — {m.dataset} ({m.model})</div>
                    <div style={{ color: "#72667D", marginTop: "4px" }}>Registry: {m.registry_decision} · Seed: {m.seed} · {m.cv_protocol}</div>
                    <div style={{ color: "#30233D", marginTop: "4px" }}>Preprocessing: {m.preprocessing}</div>
                    <div style={{ color: "#7041A6", marginTop: "4px", wordBreak: "break-all" }}>SHA-256: <code>{m.sha256_checksum}</code></div>
                  </div>
                ))}
              </div>
              <form
                onSubmit={async (e) => {
                  e.preventDefault();
                  setOrchMsg("");
                  setOrchErr("");
                  const res = await fetch(`${apiBase}/api/researcher/reproducibility/orchestrate`, {
                    method: "POST",
                    headers,
                    body: JSON.stringify({ dataset: orchDataset, objective: "SUPERVISED_CLASSIFICATION", model: orchModel, seed: 42 }),
                  });
                  const d = await res.json();
                  if (res.ok) {
                    setOrchMsg(`Orchestrated ${d.manifest.manifest_id}`);
                    fetchResearcherData();
                  } else {
                    setOrchErr(d.detail || "Blocked by registry_guard.");
                  }
                }}
                style={{ background: "#fff", border: "1px solid #E8DFF0", borderRadius: "12px", padding: "20px", height: "fit-content", fontSize: "13px" }}
              >
                <h3 style={{ margin: "0 0 10px", color: "#4B2878", fontSize: "15px" }}>Orchestrate Reproducible Run</h3>
                <select value={orchDataset} onChange={(e) => setOrchDataset(e.target.value)} style={{ width: "100%", padding: "8px", marginBottom: "10px", borderRadius: "6px", border: "1px solid #E8DFF0" }}>
                  {datasets.map((d) => <option key={d.accession} value={d.accession}>{d.accession} ({d.status})</option>)}
                </select>
                <select value={orchModel} onChange={(e) => setOrchModel(e.target.value)} style={{ width: "100%", padding: "8px", marginBottom: "12px", borderRadius: "6px", border: "1px solid #E8DFF0" }}>
                  <option>RBF SVM</option>
                  <option>Quantum Kernel SVM (2q)</option>
                  <option>Variational Quantum Classifier (2q)</option>
                </select>
                <button type="submit" style={{ width: "100%", padding: "9px", background: "#7041A6", color: "#fff", border: "none", borderRadius: "8px", fontWeight: 600, cursor: "pointer" }}>
                  Orchestrate &amp; Lock Manifest
                </button>
                {orchMsg && <div style={{ marginTop: "8px", color: "#278B68", fontSize: "12px" }}>{orchMsg}</div>}
                {orchErr && <div style={{ marginTop: "8px", color: "#C64C62", fontSize: "12px" }}>{orchErr}</div>}
              </form>
            </div>
          )}

          {activeNav === "validation" && (
            <div style={{ display: "flex", flexDirection: "column", gap: "18px" }}>
              <div style={{ background: "#fff", border: "1px solid #E8DFF0", borderRadius: "12px", padding: "20px", display: "flex", justifyContent: "space-between", alignItems: "center", flexWrap: "wrap", gap: "10px" }}>
                <div>
                  <h2 style={{ margin: "0 0 4px", color: "#4B2878" }}>Research Validation Engine</h2>
                  <div style={{ fontSize: "13px", color: "#72667D" }}>6-pillar scientific credibility, leakage-free CV, and automated evidence reporting.</div>
                </div>
                <button
                  onClick={async () => {
                    const r = await fetch(`${apiBase}/api/researcher/validation-engine/report`, { headers });
                    if (r.ok) setValReport(await r.json());
                  }}
                  style={{ padding: "8px 14px", background: "#7041A6", color: "#fff", border: "none", borderRadius: "8px", cursor: "pointer", fontWeight: 600, fontSize: "13px" }}
                >
                  Generate Evidence Report
                </button>
              </div>
              <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fit, minmax(300px, 1fr))", gap: "14px" }}>
                {valPillars.map((p) => (
                  <div key={p.id} style={{ background: "#fff", border: "1px solid #E8DFF0", borderRadius: "10px", padding: "16px" }}>
                    <div style={{ display: "flex", justifyContent: "space-between", marginBottom: "6px" }}>
                      <strong style={{ color: "#4B2878", fontSize: "14px" }}>{p.id}. {p.name}</strong>
                      <span style={{ fontSize: "11px", padding: "2px 8px", borderRadius: "999px", background: "#E9DDF8", color: "#4B2878", fontWeight: 700 }}>{p.status}</span>
                    </div>
                    <div style={{ fontSize: "13px", color: "#30233D" }}>{p.detail}</div>
                  </div>
                ))}
              </div>
              {valReport && (
                <pre style={{ background: "#FBF9FE", border: "1px solid #E8DFF0", borderRadius: "10px", padding: "16px", fontSize: "12px", overflowX: "auto" }}>
                  {JSON.stringify(valReport, null, 2)}
                </pre>
              )}
            </div>
          )}

          {activeNav === "workflow" && (
            <div>
              <DetectionWorkflow />
              <ResearchSampleDetectionRunner apiBase={apiBase} token={token} />
            </div>
          )}

          {activeNav === "challenge" && (
            <ChallengeAlignment apiBase={apiBase} token={token} />
          )}

          {activeNav === "projects" && (
            <div style={{ display: "grid", gridTemplateColumns: "1fr 340px", gap: "20px" }}>
              <div style={{ background: "#fff", border: "1px solid #E8DFF0", borderRadius: "10px", padding: "20px" }}>
                <h2 style={{ margin: "0 0 14px", fontSize: "16px" }}>Research Projects</h2>
                {projects.map((p) => (
                  <div key={p.id} style={{ padding: "12px", border: "1px solid #E8DFF0", borderRadius: "8px", marginBottom: "10px" }}>
                    <div style={{ fontWeight: 700, color: "#4B2878" }}>{p.id} — {p.title}</div>
                    <div style={{ fontSize: "13px", color: "#475569", marginTop: "4px" }}>{p.description}</div>
                    <div style={{ fontSize: "12px", color: "#64748B", marginTop: "6px" }}>Datasets: {(p.datasets || []).join(", ")} · Status: {p.status}</div>
                  </div>
                ))}
              </div>
              <form onSubmit={handleCreateProject} style={{ background: "#fff", border: "1px solid #E8DFF0", borderRadius: "10px", padding: "20px", height: "fit-content" }}>
                <h3 style={{ margin: "0 0 12px", fontSize: "15px" }}>Create New Project</h3>
                <input
                  value={projTitle}
                  onChange={(e) => setProjTitle(e.target.value)}
                  placeholder="Project title"
                  required
                  style={{ width: "100%", padding: "8px 10px", marginBottom: "10px", borderRadius: "6px", border: "1px solid #CBD5E1", boxSizing: "border-box" }}
                />
                <textarea
                  value={projDesc}
                  onChange={(e) => setProjDesc(e.target.value)}
                  placeholder="Scientific objective..."
                  rows={3}
                  style={{ width: "100%", padding: "8px 10px", marginBottom: "10px", borderRadius: "6px", border: "1px solid #CBD5E1", boxSizing: "border-box" }}
                />
                <button type="submit" style={{ width: "100%", padding: "9px", background: "#7041A6", color: "#fff", border: "none", borderRadius: "6px", fontWeight: 600, cursor: "pointer" }}>
                  Create Project
                </button>
                {projMsg && <div style={{ marginTop: "8px", fontSize: "12px", color: "#0F766E" }}>{projMsg}</div>}
              </form>
            </div>
          )}

          {(activeNav === "datasets" || activeNav === "qualification") && (
            <div style={{ display: "flex", flexDirection: "column", gap: "20px" }}>
              <div style={{ background: "#fff", border: "1px solid #E8DFF0", borderRadius: "10px", padding: "20px" }}>
                <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: "14px", flexWrap: "wrap", gap: "10px" }}>
                  <h2 style={{ margin: 0, fontSize: "16px" }}>
                    {activeNav === "qualification" ? "Fail-Closed Dataset Qualification Registry (All 10 Datasets)" : "GEO Dataset Registry (All 10 Datasets)"}
                  </h2>
                  <div style={{ display: "flex", gap: "10px" }}>
                    <select
                      value={statusFilter}
                      onChange={(e) => setStatusFilter(e.target.value)}
                      style={{ padding: "7px 10px", borderRadius: "6px", border: "1px solid #CBD5E1", fontSize: "13px" }}
                    >
                      <option value="ALL">All Statuses ({datasets.length})</option>
                      {uniqueStatuses.map((s: any) => (
                        <option key={s} value={s}>{s}</option>
                      ))}
                    </select>
                    <input
                      value={datasetSearch}
                      onChange={(e) => setDatasetSearch(e.target.value)}
                      placeholder="Filter by accession, material, status..."
                      style={{ padding: "7px 12px", borderRadius: "6px", border: "1px solid #CBD5E1", width: "240px" }}
                    />
                  </div>
                </div>
                <table style={{ width: "100%", borderCollapse: "collapse", fontSize: "13px" }}>
                  <thead>
                    <tr style={{ borderBottom: "1px solid #E8DFF0", textAlign: "left", color: "#64748B" }}>
                      <th style={{ padding: "8px" }}>Accession</th>
                      <th style={{ padding: "8px" }}>Biological Material</th>
                      <th style={{ padding: "8px" }}>Samples</th>
                      <th style={{ padding: "8px" }}>Status</th>
                      <th style={{ padding: "8px" }}>Permitted Objectives</th>
                    </tr>
                  </thead>
                  <tbody>
                    {filteredDatasets.map((d) => (
                      <tr
                        key={d.accession}
                        onClick={() => setSelectedDataset(d)}
                        style={{ borderBottom: "1px solid #F1F5F9", cursor: "pointer", background: selectedDataset?.accession === d.accession ? "#E9DDF8" : "transparent" }}
                      >
                        <td style={{ padding: "8px", fontWeight: 600, color: "#7041A6" }}>{d.accession}</td>
                        <td style={{ padding: "8px" }}>{d.biological_material}</td>
                        <td style={{ padding: "8px" }}>{d.sample_count}</td>
                        <td style={{ padding: "8px" }}>{d.status}</td>
                        <td style={{ padding: "8px", fontSize: "12px", color: "#475569" }}>{getPermittedObjectives(d).join(", ")}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
                {selectedDataset && (
                  <div style={{ marginTop: "16px", padding: "14px", background: "#F8FAFC", borderRadius: "8px", border: "1px solid #E8DFF0", fontSize: "13px" }}>
                    <div style={{ fontWeight: 700, color: "#4B2878", marginBottom: "6px" }}>{selectedDataset.accession} — Dataset Details & Qualification Evidence</div>
                    <div><strong>Platform:</strong> {selectedDataset.platform || "N/A"} | <strong>Status:</strong> {selectedDataset.status}</div>
                    <div style={{ marginTop: "4px" }}><strong>Permitted Uses:</strong> {Array.isArray(selectedDataset.permitted_uses) ? selectedDataset.permitted_uses.join(", ") : JSON.stringify(selectedDataset.permitted_uses)}</div>
                    <div style={{ marginTop: "4px" }}><strong>Notes / Restrictions:</strong> {selectedDataset.notes || selectedDataset.exclusion_reason || "Verified in dataset_qualification_registry.json"}</div>
                    <button
                      onClick={() => { setQDataset(selectedDataset.accession); setActiveNav("qualification"); }}
                      style={{ marginTop: "10px", padding: "6px 12px", background: "#7041A6", color: "#fff", border: "none", borderRadius: "6px", cursor: "pointer", fontSize: "12px" }}
                    >
                      Request Qualification Re-Evaluation
                    </button>
                  </div>
                )}
              </div>

              {activeNav === "qualification" && (
                <div style={{ display: "grid", gridTemplateColumns: "380px 1fr", gap: "20px" }}>
                  <form onSubmit={handleSubmitQualificationRequest} style={{ background: "#fff", border: "1px solid #E8DFF0", borderRadius: "10px", padding: "20px" }}>
                    <h3 style={{ margin: "0 0 12px", fontSize: "15px" }}>Request Dataset Re-Evaluation</h3>
                    <label style={{ fontSize: "12px", color: "#64748B" }}>Dataset Accession</label>
                    <select value={qDataset} onChange={(e) => setQDataset(e.target.value)} style={{ width: "100%", padding: "8px", marginBottom: "10px", borderRadius: "6px", border: "1px solid #CBD5E1" }}>
                      {datasets.map((d) => <option key={d.accession} value={d.accession}>{d.accession} ({d.status})</option>)}
                    </select>
                    <label style={{ fontSize: "12px", color: "#64748B" }}>Proposed Research Objective</label>
                    <select value={qObjective} onChange={(e) => setQObjective(e.target.value)} style={{ width: "100%", padding: "8px", marginBottom: "10px", borderRadius: "6px", border: "1px solid #CBD5E1" }}>
                      <option value="SUPERVISED_CLASSIFICATION">SUPERVISED_CLASSIFICATION</option>
                      <option value="UNSUPERVISED_CLUSTERING">UNSUPERVISED_CLUSTERING</option>
                      <option value="EXTERNAL_VALIDATION">EXTERNAL_VALIDATION</option>
                    </select>
                    <textarea
                      value={qEvidence}
                      onChange={(e) => setQEvidence(e.target.value)}
                      placeholder="Supporting scientific evidence / publication PMID / GSM label proof..."
                      required
                      rows={3}
                      style={{ width: "100%", padding: "8px", marginBottom: "10px", borderRadius: "6px", border: "1px solid #CBD5E1", boxSizing: "border-box" }}
                    />
                    <input
                      value={qNotes}
                      onChange={(e) => setQNotes(e.target.value)}
                      placeholder="Metadata documentation reference (optional)"
                      style={{ width: "100%", padding: "8px", marginBottom: "10px", borderRadius: "6px", border: "1px solid #CBD5E1", boxSizing: "border-box" }}
                    />
                    <button type="submit" style={{ width: "100%", padding: "9px", background: "#7041A6", color: "#fff", border: "none", borderRadius: "6px", fontWeight: 600, cursor: "pointer" }}>
                      Submit for Admin Review
                    </button>
                    {qMsg && <div style={{ marginTop: "8px", fontSize: "12px", color: "#0F766E" }}>{qMsg}</div>}
                  </form>

                  <div style={{ background: "#fff", border: "1px solid #E8DFF0", borderRadius: "10px", padding: "20px" }}>
                    <h3 style={{ margin: "0 0 12px", fontSize: "15px" }}>Qualification Review History</h3>
                    {qualRequests.length === 0 ? (
                      <div style={{ fontSize: "13px", color: "#64748B" }}>No qualification requests submitted yet.</div>
                    ) : (
                      qualRequests.map((r) => (
                        <div key={r.id} style={{ padding: "10px", border: "1px solid #E8DFF0", borderRadius: "8px", marginBottom: "8px", fontSize: "13px" }}>
                          <div><strong>{r.id}</strong> — {r.dataset} ({r.proposed_objective}) · <strong>{r.status}</strong></div>
                          <div style={{ color: "#475569", marginTop: "4px" }}>{r.supporting_evidence}</div>
                          {r.review && (
                            <div style={{ marginTop: "6px", padding: "6px 8px", background: "#F8FAFC", borderRadius: "6px", fontSize: "12px" }}>
                              Reviewed by {r.review.reviewer}: {r.review.review_comments} (Rationale: {r.review.approval_rationale})
                            </div>
                          )}
                        </div>
                      ))
                    )}
                  </div>
                </div>
              )}
            </div>
          )}

          {activeNav === "experiments" && (
            <div style={{ display: "grid", gridTemplateColumns: "1fr 340px", gap: "20px" }}>
              <div style={{ background: "#fff", border: "1px solid #E8DFF0", borderRadius: "10px", padding: "20px" }}>
                <h2 style={{ margin: "0 0 12px", fontSize: "16px" }}>Experiment Runs</h2>
                <table style={{ width: "100%", borderCollapse: "collapse", fontSize: "13px" }}>
                  <thead>
                    <tr style={{ borderBottom: "1px solid #E8DFF0", textAlign: "left", color: "#64748B" }}>
                      <th style={{ padding: "8px" }}>ID</th>
                      <th style={{ padding: "8px" }}>Dataset</th>
                      <th style={{ padding: "8px" }}>Model</th>
                      <th style={{ padding: "8px" }}>Seed / CV</th>
                      <th style={{ padding: "8px" }}>Status</th>
                    </tr>
                  </thead>
                  <tbody>
                    {experiments.map((e) => (
                      <tr key={e.id} style={{ borderBottom: "1px solid #F1F5F9" }}>
                        <td style={{ padding: "8px", fontWeight: 600 }}>{e.id}</td>
                        <td style={{ padding: "8px" }}>{e.dataset}</td>
                        <td style={{ padding: "8px" }}>{e.model_family}</td>
                        <td style={{ padding: "8px" }}>{e.seed} / {e.cv_folds}-fold</td>
                        <td style={{ padding: "8px" }}>{e.status}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
              <form onSubmit={handleCreateExperiment} style={{ background: "#fff", border: "1px solid #E8DFF0", borderRadius: "10px", padding: "20px", height: "fit-content" }}>
                <h3 style={{ margin: "0 0 12px", fontSize: "15px" }}>Launch Experiment (Registry-Guarded)</h3>
                <label style={{ fontSize: "12px", color: "#64748B" }}>Dataset Accession (All 10)</label>
                <select
                  value={expDataset}
                  onChange={(e) => setExpDataset(e.target.value)}
                  style={{ width: "100%", padding: "8px", marginBottom: "10px", borderRadius: "6px", border: "1px solid #CBD5E1" }}
                >
                  {datasets.map((d) => (
                    <option key={d.accession} value={d.accession}>{d.accession} ({d.status})</option>
                  ))}
                </select>
                <label style={{ fontSize: "12px", color: "#64748B" }}>Research Objective</label>
                <select
                  value={expObjective}
                  onChange={(e) => setExpObjective(e.target.value)}
                  style={{ width: "100%", padding: "8px", marginBottom: "10px", borderRadius: "6px", border: "1px solid #CBD5E1" }}
                >
                  <option value="SUPERVISED_CLASSIFICATION">Supervised Cancer Classification</option>
                  <option value="SEPARATE_RESEARCH">Separate GI Cancer Research</option>
                  <option value="UNSUPERVISED_CLUSTERING">Unsupervised Clustering</option>
                  <option value="EXPLORATORY_ANALYSIS">Exploratory Analysis</option>
                  <option value="METADATA_EXPLORATION">Metadata Exploration</option>
                  <option value="LABEL_VERIFICATION">Label Verification</option>
                </select>
                {!isExpObjectiveAllowed && (
                  <div style={{ padding: "10px", marginBottom: "10px", background: "#FEF2F2", border: "1px solid #FECACA", borderRadius: "6px", fontSize: "12px", color: "#991B1B" }}>
                    <strong>Ineligible for {expObjective}:</strong> Status is <code>{selectedExpDatasetObj?.status}</code>.
                    <div style={{ marginTop: "4px" }}>Permitted: {expPermittedObjectives.join(", ")}</div>
                    <button
                      type="button"
                      onClick={() => { setQDataset(expDataset); setActiveNav("qualification"); }}
                      style={{ marginTop: "6px", background: "none", border: "none", color: "#7041A6", textDecoration: "underline", cursor: "pointer", padding: 0, fontSize: "12px" }}
                    >
                      Open Qualification Review Workflow
                    </button>
                  </div>
                )}
                <label style={{ fontSize: "12px", color: "#64748B" }}>Model / Method</label>
                <select
                  value={expModel}
                  onChange={(e) => setExpModel(e.target.value)}
                  style={{ width: "100%", padding: "8px", marginBottom: "12px", borderRadius: "6px", border: "1px solid #CBD5E1" }}
                >
                  <option>Logistic Regression</option>
                  <option>Linear SVM</option>
                  <option>RBF SVM</option>
                  <option>Quantum Kernel SVM (2q)</option>
                  <option>Variational Quantum Classifier (2q)</option>
                  <option>PCA + K-Means Clustering</option>
                  <option>Metadata &amp; Label Audit</option>
                </select>
                <button
                  type="submit"
                  disabled={!isExpObjectiveAllowed}
                  style={{ width: "100%", padding: "9px", background: isExpObjectiveAllowed ? "#7041A6" : "#94A3B8", color: "#fff", border: "none", borderRadius: "6px", fontWeight: 600, cursor: isExpObjectiveAllowed ? "pointer" : "not-allowed" }}
                >
                  Queue Experiment
                </button>
                {expMsg && <div style={{ marginTop: "8px", fontSize: "12px", color: "#0F766E" }}>{expMsg}</div>}
                {expErr && <div style={{ marginTop: "8px", fontSize: "12px", color: "#DC2626" }}>{expErr}</div>}
              </form>
            </div>
          )}

          {(activeNav === "classical" || activeNav === "quantum" || activeNav === "comparison") && (
            <div style={{ background: "#fff", border: "1px solid #E8DFF0", borderRadius: "10px", padding: "20px" }}>
              <h2 style={{ margin: "0 0 12px", fontSize: "16px" }}>
                {activeNav === "quantum" ? "Quantum ML (QSVM & VQC) — GSE149438" : "Classical vs. Quantum Model Comparison (GSE149438)"}
              </h2>
              <table style={{ width: "100%", borderCollapse: "collapse", fontSize: "13px" }}>
                <thead>
                  <tr style={{ borderBottom: "1px solid #E8DFF0", textAlign: "left", color: "#64748B" }}>
                    <th style={{ padding: "8px" }}>Model</th>
                    <th style={{ padding: "8px" }}>Balanced Accuracy</th>
                    <th style={{ padding: "8px" }}>ROC-AUC</th>
                    <th style={{ padding: "8px" }}>Specificity</th>
                  </tr>
                </thead>
                <tbody>
                  {models.map((m, idx) => (
                    <tr key={idx} style={{ borderBottom: "1px solid #F1F5F9" }}>
                      <td style={{ padding: "8px", fontWeight: 600 }}>{m.model || m.Model}</td>
                      <td style={{ padding: "8px" }}>{m.balanced_accuracy ?? m["Balanced Accuracy"] ?? "—"}</td>
                      <td style={{ padding: "8px" }}>{m.roc_auc ?? m["ROC-AUC"] ?? "—"}</td>
                      <td style={{ padding: "8px" }}>{m.specificity ?? m.Specificity ?? "—"}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
              {quantum && (
                <div style={{ marginTop: "16px", padding: "12px", background: "#F5F3FF", borderRadius: "8px", fontSize: "13px", color: "#4C1D95" }}>
                  Quantum Summary: {quantum.conclusion || "QUANTUM_EVIDENCE_INSUFFICIENT — Exploratory results comparable to classical baselines."}
                </div>
              )}
            </div>
          )}

          {activeNav === "artifacts" && (
            <div style={{ background: "#fff", border: "1px solid #E8DFF0", borderRadius: "10px", padding: "20px" }}>
              <h2 style={{ margin: "0 0 12px", fontSize: "16px" }}>Research Artifacts (storage/research_baselines/)</h2>
              <ul style={{ margin: 0, paddingLeft: "18px", fontSize: "13px", lineHeight: 1.8 }}>
                {artifacts.map((a, i) => (
                  <li key={i}>{typeof a === "string" ? a : a.path || JSON.stringify(a)}</li>
                ))}
              </ul>
            </div>
          )}

          {activeNav === "activity" && (
            <div style={{ background: "#fff", border: "1px solid #E8DFF0", borderRadius: "10px", padding: "20px" }}>
              <h2 style={{ margin: "0 0 12px", fontSize: "16px" }}>Research Activity & Audit Trail</h2>
              {activity.length === 0 ? (
                <div style={{ fontSize: "13px", color: "#64748B" }}>No recent activity logged in this session.</div>
              ) : (
                <ul style={{ margin: 0, paddingLeft: "18px", fontSize: "13px", lineHeight: 1.8 }}>
                  {activity.map((log, i) => (
                    <li key={i}>{log.event} — {JSON.stringify(log)}</li>
                  ))}
                </ul>
              )}
            </div>
          )}

          {(activeNav === "preprocessing" || activeNav === "hybrid" || activeNav === "visualizations") && (
            <div style={{ background: "#fff", border: "1px solid #E8DFF0", borderRadius: "10px", padding: "20px" }}>
              <h2 style={{ margin: "0 0 8px", fontSize: "16px" }}>{activeLabel}</h2>
              {activeNav === "preprocessing" && (
                <p style={{ fontSize: "13px", color: "#475569" }}>
                  Modality-aware pipelines: Illumina 450K/EPIC arrays (GSE148663, GSE214344) use beta-value filtering &amp; fold-local SimpleImputer + StandardScaler + SelectKBest. Bisulfite sequencing (GSE149438) uses streaming BSMAP 1 Mb genomic CpG bins (eff_CT_count &gt;= 4, 115 features).
                </p>
              )}
              {activeNav === "hybrid" && (
                <p style={{ fontSize: "13px", color: "#475569" }}>
                  Hybrid quantum-classical neural networks are currently gated pending stronger exploratory evidence (Stage 06.2.5 status: QUANTUM_EVIDENCE_INSUFFICIENT).
                </p>
              )}
              {activeNav === "visualizations" && (
                <p style={{ fontSize: "13px", color: "#475569" }}>
                  Visualizations are generated from saved out-of-fold predictions in storage/research_baselines/.
                </p>
              )}
            </div>
          )}

          {activeNav === "collaboration" && (
            <div style={{ display: "grid", gridTemplateColumns: "1fr 340px", gap: "20px" }}>
              <div style={{ background: "#fff", border: "1px solid #E8DFF0", borderRadius: "10px", padding: "20px" }}>
                <h2 style={{ margin: "0 0 12px", fontSize: "16px" }}>Active Collaborators &amp; Shared Projects</h2>
                {collabList.map((c, i) => (
                  <div key={i} style={{ padding: "10px 0", borderBottom: "1px solid #F5F0FB", fontSize: "13px", display: "flex", justifyContent: "space-between" }}>
                    <span><strong>{c.email}</strong> — {c.role} ({c.project})</span>
                    <span style={{ color: "#7041A6", fontWeight: 600 }}>{c.status}</span>
                  </div>
                ))}
              </div>
              <form onSubmit={handleInviteCollaborator} style={{ background: "#fff", border: "1px solid #E8DFF0", borderRadius: "10px", padding: "20px", height: "fit-content" }}>
                <h3 style={{ margin: "0 0 10px", fontSize: "15px" }}>Invite Collaborator</h3>
                <input value={collabEmail} onChange={(e) => setCollabEmail(e.target.value)} placeholder="researcher@institution.edu" required style={{ width: "100%", padding: "8px", marginBottom: "10px", borderRadius: "6px", border: "1px solid #CBD5E1", boxSizing: "border-box" }} />
                <button type="submit" style={{ width: "100%", padding: "9px", background: "#7041A6", color: "#fff", border: "none", borderRadius: "6px", fontWeight: 600, cursor: "pointer" }}>Send Invitation</button>
              </form>
            </div>
          )}

          {activeNav === "profile" && (
            <form onSubmit={handleSaveProfile} style={{ background: "#fff", border: "1px solid #E8DFF0", borderRadius: "10px", padding: "20px", maxWidth: "540px", fontSize: "13px" }}>
              <h2 style={{ margin: "0 0 14px", fontSize: "16px" }}>Editable Researcher Profile &amp; Settings</h2>
              <label style={{ display: "block", marginBottom: "4px", color: "#72667D" }}>Full Name</label>
              <input value={profile.full_name || ""} onChange={(e) => setProfile({ ...profile, full_name: e.target.value })} style={{ width: "100%", padding: "8px", marginBottom: "10px", borderRadius: "6px", border: "1px solid #E8DFF0", boxSizing: "border-box" }} />
              <label style={{ display: "block", marginBottom: "4px", color: "#72667D" }}>Institution</label>
              <input value={profile.institution || ""} onChange={(e) => setProfile({ ...profile, institution: e.target.value })} style={{ width: "100%", padding: "8px", marginBottom: "10px", borderRadius: "6px", border: "1px solid #E8DFF0", boxSizing: "border-box" }} />
              <label style={{ display: "block", marginBottom: "4px", color: "#72667D" }}>Department &amp; Designation</label>
              <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: "8px", marginBottom: "10px" }}>
                <input value={profile.department || ""} onChange={(e) => setProfile({ ...profile, department: e.target.value })} placeholder="Department" style={{ padding: "8px", borderRadius: "6px", border: "1px solid #E8DFF0" }} />
                <input value={profile.designation || ""} onChange={(e) => setProfile({ ...profile, designation: e.target.value })} placeholder="Designation" style={{ padding: "8px", borderRadius: "6px", border: "1px solid #E8DFF0" }} />
              </div>
              <label style={{ display: "block", marginBottom: "4px", color: "#72667D" }}>Research Specialization &amp; ORCID</label>
              <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: "8px", marginBottom: "10px" }}>
                <input value={profile.specialization || ""} onChange={(e) => setProfile({ ...profile, specialization: e.target.value })} placeholder="Specialization" style={{ padding: "8px", borderRadius: "6px", border: "1px solid #E8DFF0" }} />
                <input value={profile.orcid || ""} onChange={(e) => setProfile({ ...profile, orcid: e.target.value })} placeholder="0000-0000-0000-0000" style={{ padding: "8px", borderRadius: "6px", border: "1px solid #E8DFF0" }} />
              </div>
              <label style={{ display: "flex", alignItems: "center", gap: "8px", marginBottom: "14px", cursor: "pointer" }}>
                <input type="checkbox" checked={!!profile.email_notifications} onChange={(e) => setProfile({ ...profile, email_notifications: e.target.checked })} />
                Receive experiment &amp; qualification notifications
              </label>
              <button type="submit" style={{ padding: "9px 16px", background: "#7041A6", color: "#fff", border: "none", borderRadius: "6px", fontWeight: 600, cursor: "pointer" }}>Save Profile &amp; Settings</button>
              {profileMsg && <div style={{ marginTop: "8px", color: "#278B68", fontWeight: 600 }}>{profileMsg}</div>}
            </form>
          )}
        </main>
      </div>
    </div>
  );
};

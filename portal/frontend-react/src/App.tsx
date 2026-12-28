import "./index.css";
import React, { useEffect, useState } from "react";
import { ResearcherWorkspace } from "./components/ResearcherWorkspace";
import { StudentWorkspace } from "./components/StudentWorkspace";

type Role = "PUBLIC_VISITOR" | "RESEARCHER" | "STUDENT" | "PLATFORM_ADMINISTRATOR";
type AuthView = "public" | "login" | "register-researcher" | "register-student";

const STAGES = [
  { id: "01", title: "DATASET ACQUISITION", desc: "Obtain publicly available NCBI GEO genomic research datasets." },
  { id: "02", title: "SCIENTIFIC QUALIFICATION", desc: "Evaluate sample origin, clinical labels, and 6-criteria eligibility." },
  { id: "03", title: "DATA PREPROCESSING", desc: "Modality-specific BSMAP binning & array detection p-value filtering." },
  { id: "04", title: "CLASSICAL MACHINE LEARNING", desc: "Establish Logistic Regression, Linear/RBF SVM, and Random Forest baselines." },
  { id: "05", title: "QUANTUM MACHINE LEARNING", desc: "Investigate QSVM fidelity kernels and 2–4 qubit VQC circuits." },
  { id: "06", title: "HYBRID MODELLING", desc: "Combine classical preprocessing with quantum circuit execution." },
  { id: "07", title: "SCIENTIFIC EVALUATION", desc: "Assess Balanced Accuracy, Specificity, ROC-AUC, and 95% bootstrap CIs." },
  { id: "08", title: "REPRODUCIBILITY", desc: "Preserve configurations, seeds, SHA-256 checksums, and audit logs." },
];

export default function App() {
  const [role, setRole] = useState<Role>("PUBLIC_VISITOR");
  const [token, setToken] = useState<string>("");
  const [userName, setUserName] = useState<string>("Public Visitor");
  const [authView, setAuthView] = useState<AuthView>("public");
  const [tab, setTab] = useState<string>("overview");
  const [activeStage, setActiveStage] = useState<number>(0);
  const [dsSearch, setDsSearch] = useState<string>("");

  const [summary, setSummary] = useState<any>(null);
  const [datasets, setDatasets] = useState<Record<string, any>>({});
  const [models, setModels] = useState<any>(null);
  const [quantum, setQuantum] = useState<any>(null);
  const [artifacts, setArtifacts] = useState<any[]>([]);
  const [courses, setCourses] = useState<any[]>([]);
  const [adminUsers, setAdminUsers] = useState<any[]>([]);
  const [auditLogs, setAuditLogs] = useState<any[]>([]);

  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [regName, setRegName] = useState("");
  const [regOrg, setRegOrg] = useState("");
  const [regDept, setRegDept] = useState("");
  const [authMsg, setAuthMsg] = useState("");

  useEffect(() => {
    Promise.all([
      fetch("/api/dashboard/summary").then((r) => (r.ok ? r.json() : null)),
      fetch("/api/datasets").then((r) => (r.ok ? r.json() : { datasets: {} })),
      fetch("/api/models/comparison").then((r) => (r.ok ? r.json() : null)),
      fetch("/api/quantum/summary").then((r) => (r.ok ? r.json() : null)),
      fetch("/api/artifacts").then((r) => (r.ok ? r.json() : { artifacts: [] })),
    ]).then(([s, d, m, q, a]) => {
      if (s) setSummary(s);
      if (d?.datasets) setDatasets(d.datasets);
      if (m) setModels(m);
      if (q) setQuantum(q);
      if (a?.artifacts) setArtifacts(a.artifacts);
    });
  }, []);

  const loadRoleData = async (userRole: Role, tok: string) => {
    if (userRole === "STUDENT") {
      const c = await fetch("/api/student/courses", { headers: { Authorization: `Bearer ${tok}` } }).then((r) => (r.ok ? r.json() : { courses: [] }));
      setCourses(c.courses || []);
      setTab("learning");
    } else if (userRole === "PLATFORM_ADMINISTRATOR") {
      const [u, l] = await Promise.all([
        fetch("/api/admin/users", { headers: { Authorization: `Bearer ${tok}` } }).then((r) => (r.ok ? r.json() : { users: [] })),
        fetch("/api/admin/audit-log", { headers: { Authorization: `Bearer ${tok}` } }).then((r) => (r.ok ? r.json() : { logs: [] })),
      ]);
      setAdminUsers(u.users || []);
      setAuditLogs(l.logs || []);
      setTab("users");
    } else {
      setTab("overview");
    }
  };

  const handleLogin = async (e: React.FormEvent) => {
    e.preventDefault();
    setAuthMsg("");
    const res = await fetch("/api/auth/login", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ email, password }) });
    const data = await res.json();
    if (!res.ok) { setAuthMsg(data.detail || "Login failed"); return; }
    setToken(data.access_token); setRole(data.role); setUserName(data.full_name || email);
    await loadRoleData(data.role, data.access_token);
  };

  const handleRegister = async (targetRole: "researcher" | "student", e: React.FormEvent) => {
    e.preventDefault();
    setAuthMsg("");
    const url = targetRole === "researcher" ? "/api/auth/register/researcher" : "/api/auth/register/student";
    const body = targetRole === "researcher"
      ? { full_name: regName, email, password, institution: regOrg, department: regDept, designation: "Researcher" }
      : { full_name: regName, email, password, university: regOrg, department: regDept, degree: "BSc/MSc" };
    const res = await fetch(url, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) });
    const data = await res.json();
    if (!res.ok) { setAuthMsg(data.detail || "Registration failed"); return; }
    setAuthMsg(targetRole === "researcher" ? "Registered! Account is PENDING_APPROVAL by an administrator." : "Registered! You can now sign in.");
  };

  const approveUser = async (targetEmail: string) => {
    await fetch(`/api/admin/users/${encodeURIComponent(targetEmail)}/approve`, { method: "POST", headers: { Authorization: `Bearer ${token}` } });
    await loadRoleData("PLATFORM_ADMINISTRATOR", token);
  };

  const card: React.CSSProperties = { background: "#FFFFFF", border: "1px solid #E8DFF0", borderRadius: 10, padding: 20, marginBottom: 16 };
  const btnPrimary: React.CSSProperties = { padding: "10px 18px", background: "#7041A6", color: "#FFF", border: "none", borderRadius: 6, cursor: "pointer", fontWeight: 600 };
  const btnGhost: React.CSSProperties = { padding: "8px 14px", background: "#FFF", color: "#4B2878", border: "1px solid #CBD5E1", borderRadius: 6, cursor: "pointer" };

  return (
    <div style={{ minHeight: "100vh", background: "#F5F0FB", color: "#4B2878" }}>
      {/* STICKY NAVBAR */}
      <header style={{ position: "sticky", top: 0, zIndex: 50, background: "#FFFFFF", borderBottom: "1px solid #E8DFF0", padding: "12px 28px", display: "flex", justifyContent: "space-between", alignItems: "center", flexWrap: "wrap", gap: 12 }}>
        <div style={{ display: "flex", alignItems: "center", gap: 10, cursor: "pointer" }} onClick={() => { setRole("PUBLIC_VISITOR"); setAuthView("public"); }}>
          <svg width="28" height="28" viewBox="0 0 28 28" fill="none"><circle cx="14" cy="14" r="12" stroke="#7041A6" strokeWidth="2"/><path d="M8 9C12 14 16 14 20 19M20 9C16 14 12 14 8 19" stroke="#8B5CC7" strokeWidth="2" strokeLinecap="round"/></svg>
          <div>
            <strong style={{ color: "#4B2878", fontSize: 16 }}>Q-Cancer Intelligence</strong>
            <div className="mono" style={{ fontSize: 10, color: "#64748B" }}>DNA METHYLATION &amp; QUANTUM ML</div>
          </div>
        </div>
        <nav style={{ display: "flex", gap: 14, alignItems: "center", flexWrap: "wrap", fontSize: 13 }}>
          {role === "PUBLIC_VISITOR" && (
            <>
              <a href="#science" onClick={() => setAuthView("public")} style={{ color: "#4B2878", textDecoration: "none" }}>Science</a>
              <a href="#datasets" onClick={() => setAuthView("public")} style={{ color: "#4B2878", textDecoration: "none" }}>Datasets</a>
              <a href="#methodology" onClick={() => setAuthView("public")} style={{ color: "#4B2878", textDecoration: "none" }}>Methodology</a>
              <button onClick={() => setAuthView("register-researcher")} style={btnGhost}>Researcher Sign Up</button>
              <button onClick={() => setAuthView("register-student")} style={btnGhost}>Student Sign Up</button>
              <button onClick={() => setAuthView("login")} style={btnPrimary}>Login</button>
            </>
          )}
          {role !== "PUBLIC_VISITOR" && (
            <>
              <span style={{ color: "#64748B" }}>{userName} ({role})</span>
              <button onClick={() => { setRole("PUBLIC_VISITOR"); setToken(""); setUserName("Public Visitor"); setAuthView("public"); }} style={btnGhost}>Logout</button>
            </>
          )}
        </nav>
      </header>

      {/* PUBLIC LANDING PAGE */}
      {role === "PUBLIC_VISITOR" && authView === "public" && (
        <div>
          {/* SECTION 01: HERO */}
          <section style={{ maxWidth: 1200, margin: "0 auto", padding: "56px 24px", display: "grid", gridTemplateColumns: "repeat(auto-fit, minmax(320px, 1fr))", gap: 40, alignItems: "center" }}>
            <div>
              <div className="mono" style={{ fontSize: 12, color: "#8B5CC7", fontWeight: 600, letterSpacing: 1.5, marginBottom: 12 }}>SCIENTIFIC RESEARCH INITIATIVE</div>
              <h1 style={{ fontSize: 44, lineHeight: 1.12, margin: "0 0 18px 0", color: "#4B2878" }}>Decoding Cancer Through Molecular Intelligence.</h1>
              <p style={{ fontSize: 17, lineHeight: 1.6, color: "#475569", marginBottom: 24 }}>
                Exploring cancer-associated DNA methylation patterns in cell-free DNA through artificial intelligence, quantum machine learning and hybrid computational approaches.
              </p>
              <div style={{ display: "flex", gap: 12, flexWrap: "wrap", marginBottom: 18 }}>
                <a href="#datasets" style={{ ...btnPrimary, textDecoration: "none" }}>Explore Our Research</a>
                <button onClick={() => setAuthView("register-researcher")} style={btnGhost}>Join the Research Community</button>
              </div>
              <div className="mono" style={{ fontSize: 11, color: "#64748B" }}>An academic research initiative. Not a clinically validated diagnostic system.</div>
            </div>
            <div style={{ display: "flex", justifyContent: "center" }}>
              <svg width="260" height="260" viewBox="0 0 260 260" fill="none" style={{ animation: "slowSpin 40s linear infinite" }}>
                <circle cx="130" cy="130" r="110" stroke="#7041A6" strokeOpacity="0.2" strokeWidth="1.5" strokeDasharray="6 6"/>
                <circle cx="130" cy="130" r="78" stroke="#8064CC" strokeOpacity="0.3" strokeWidth="1.5"/>
                <path d="M70 60 C110 130, 150 130, 190 200 M190 60 C150 130, 110 130, 70 200" stroke="#8B5CC7" strokeWidth="3" strokeLinecap="round"/>
                <circle cx="130" cy="130" r="8" fill="#7041A6"/>
              </svg>
            </div>
          </section>

          {/* SECTION 02 & 03: SCIENCE */}
          <section id="science" style={{ background: "#FFFFFF", padding: "56px 24px", borderTop: "1px solid #E8DFF0", borderBottom: "1px solid #E8DFF0" }}>
            <div style={{ maxWidth: 1200, margin: "0 auto" }}>
              <h2 style={{ fontSize: 30, marginTop: 0 }}>Understanding the molecular signals behind cancer research.</h2>
              <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fit, minmax(280px, 1fr))", gap: 24, marginTop: 24 }}>
                <div style={{ borderLeft: "3px solid #7041A6", paddingLeft: 16 }}>
                  <h3>DNA &amp; Epigenetics</h3>
                  <p style={{ color: "#475569", lineHeight: 1.6 }}>Beyond genetic sequence, epigenetic modifications regulate gene expression without altering the underlying DNA code.</p>
                </div>
                <div style={{ borderLeft: "3px solid #8B5CC7", paddingLeft: 16 }}>
                  <h3>DNA Methylation</h3>
                  <p style={{ color: "#475569", lineHeight: 1.6 }}>Methyl groups attach to CpG dinucleotides; altered methylation patterns are investigated as molecular signatures in cancer research.</p>
                </div>
                <div style={{ borderLeft: "3px solid #8064CC", paddingLeft: 16 }}>
                  <h3>Cell-Free DNA (cfDNA)</h3>
                  <p style={{ color: "#475569", lineHeight: 1.6 }}>Fragmented DNA circulating in blood plasma enables non-invasive liquid biopsy research across multiple cancer types.</p>
                </div>
              </div>
            </div>
          </section>

          {/* SECTION 05: DATASETS & EPI-PANGI DX */}
          <section id="datasets" style={{ maxWidth: 1200, margin: "0 auto", padding: "56px 24px" }}>
            <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", flexWrap: "wrap", gap: 12, marginBottom: 18 }}>
              <h2 style={{ fontSize: 30, margin: 0 }}>Research grounded in genomic data.</h2>
              <input placeholder="Search GEO accession..." value={dsSearch} onChange={(e) => setDsSearch(e.target.value)} style={{ padding: "8px 12px", border: "1px solid #CBD5E1", borderRadius: 6 }} />
            </div>
            <div style={card}>
              <table style={{ width: "100%", borderCollapse: "collapse" }}>
                <thead><tr style={{ background: "#F5F0FB" }}><th style={{ padding: 10, textAlign: "left" }}>Accession</th><th>Biological Material</th><th>Samples</th><th>Status</th></tr></thead>
                <tbody>
                  {Object.entries(datasets).filter(([acc]) => acc.toLowerCase().includes(dsSearch.toLowerCase())).map(([acc, d]) => (
                    <tr key={acc} style={{ borderTop: "1px solid #E8DFF0" }}><td style={{ padding: 10 }}><strong>{acc}</strong></td><td>{d.biological_material}</td><td>{d.samples}</td><td className="mono" style={{ fontSize: 12 }}>{d.status}</td></tr>
                  ))}
                </tbody>
              </table>
            </div>
            <div style={{ ...card, background: "#E9DDF8", borderColor: "#BFDBFE" }}>
              <div className="mono" style={{ fontSize: 11, color: "#7041A6" }}>FEATURED RESEARCH: EPIPANGI DX (GSE149438)</div>
              <h3 style={{ margin: "6px 0" }}>Expanding gastrointestinal cancer research.</h3>
              <p style={{ color: "#475569", margin: 0 }}>300 GEO plasma cfDNA records (254 GI cancer across Pancreatic, Esophageal, Liver, Colorectal, and Gastric; 46 normal controls) using bisulfite sequencing (`GPL24676`).</p>
            </div>
          </section>

          {/* SECTION 06: METHODOLOGY */}
          <section id="methodology" style={{ background: "#FFFFFF", padding: "56px 24px", borderTop: "1px solid #E8DFF0" }}>
            <div style={{ maxWidth: 1200, margin: "0 auto" }}>
              <h2 style={{ fontSize: 30, marginTop: 0 }}>From molecular data to computational investigation.</h2>
              <div style={{ display: "flex", gap: 8, flexWrap: "wrap", marginBottom: 16 }}>
                {STAGES.map((st, idx) => (
                  <button key={st.id} onClick={() => setActiveStage(idx)} style={{ padding: "8px 12px", borderRadius: 6, border: "1px solid #E8DFF0", cursor: "pointer", background: activeStage === idx ? "#7041A6" : "#F5F0FB", color: activeStage === idx ? "#FFF" : "#4B2878", fontWeight: 600, fontSize: 12 }}>
                    {st.id} — {st.title}
                  </button>
                ))}
              </div>
              <div style={card}>
                <h3 style={{ marginTop: 0 }}>{STAGES[activeStage].id} — {STAGES[activeStage].title}</h3>
                <p style={{ color: "#475569", margin: 0 }}>{STAGES[activeStage].desc}</p>
              </div>
            </div>
          </section>

          {/* FOOTER */}
          <footer style={{ background: "#4B2878", color: "#E8DFF0", padding: "36px 24px", fontSize: 13 }}>
            <div style={{ maxWidth: 1200, margin: "0 auto", display: "flex", justifyContent: "space-between", flexWrap: "wrap", gap: 20 }}>
              <div><strong>Q-Cancer Intelligence</strong><p style={{ color: "#94A3B8", maxWidth: 460 }}>An academic research initiative investigating DNA methylation-based computational approaches. Not a clinically validated diagnostic system.</p></div>
              <div style={{ color: "#94A3B8" }}>Stages 01–11 Completed • {summary ? `${summary.total_registered_datasets} Registered Datasets` : ""}</div>
            </div>
          </footer>
        </div>
      )}

      {/* LOGIN & REGISTRATION */}
      {role === "PUBLIC_VISITOR" && authView === "login" && (
        <div style={{ ...card, maxWidth: 420, margin: "48px auto" }}>
          <h3>Sign In</h3>
          <form onSubmit={handleLogin}>
            <input placeholder="Email" value={email} onChange={(e) => setEmail(e.target.value)} style={{ width: "100%", padding: 10, marginBottom: 10, boxSizing: "border-box" }} />
            <input type="password" placeholder="Password" value={password} onChange={(e) => setPassword(e.target.value)} style={{ width: "100%", padding: 10, marginBottom: 10, boxSizing: "border-box" }} />
            <button type="submit" style={{ ...btnPrimary, width: "100%" }}>Sign In</button>
          </form>
          {authMsg && <p style={{ color: "#DC2626", fontSize: 13 }}>{authMsg}</p>}
        </div>
      )}

      {role === "PUBLIC_VISITOR" && (authView === "register-researcher" || authView === "register-student") && (
        <div style={{ ...card, maxWidth: 460, margin: "48px auto" }}>
          <h3>{authView === "register-researcher" ? "Researcher Registration" : "Student Registration"}</h3>
          <form onSubmit={(e) => handleRegister(authView === "register-researcher" ? "researcher" : "student", e)}>
            <input placeholder="Full Name" value={regName} onChange={(e) => setRegName(e.target.value)} style={{ width: "100%", padding: 10, marginBottom: 8, boxSizing: "border-box" }} />
            <input placeholder="Email" value={email} onChange={(e) => setEmail(e.target.value)} style={{ width: "100%", padding: 10, marginBottom: 8, boxSizing: "border-box" }} />
            <input type="password" placeholder="Password" value={password} onChange={(e) => setPassword(e.target.value)} style={{ width: "100%", padding: 10, marginBottom: 8, boxSizing: "border-box" }} />
            <input placeholder={authView === "register-researcher" ? "Institution" : "University"} value={regOrg} onChange={(e) => setRegOrg(e.target.value)} style={{ width: "100%", padding: 10, marginBottom: 8, boxSizing: "border-box" }} />
            <input placeholder="Department" value={regDept} onChange={(e) => setRegDept(e.target.value)} style={{ width: "100%", padding: 10, marginBottom: 12, boxSizing: "border-box" }} />
            <button type="submit" style={{ ...btnPrimary, width: "100%" }}>Submit Registration</button>
          </form>
          {authMsg && <p style={{ color: "#7041A6", fontSize: 13 }}>{authMsg}</p>}
        </div>
      )}

      {/* RESEARCHER WORKSPACE */}
      {role === "RESEARCHER" && (
        <ResearcherWorkspace
          apiBase=""
          token={token}
          userEmail={email}
          userName={userName}
          datasets={Object.entries(datasets).map(([acc, d]) => ({ accession: acc, ...d, sample_count: d.samples }))}
          models={models?.models || []}
          quantum={quantum}
          artifacts={artifacts}
          summary={summary ? { total_datasets: summary.total_registered_datasets, external_validation_approved: summary.external_validation_approved || 0 } : null}
          onLogout={() => { setRole("PUBLIC_VISITOR"); setToken(""); setUserName("Public Visitor"); setAuthView("public"); }}
        />
      )}

      {/* STUDENT WORKSPACE */}
      {role === "STUDENT" && (
        <StudentWorkspace
          apiBase=""
          token={token}
          userEmail={email}
          userName={userName}
          datasets={Object.entries(datasets).map(([acc, d]) => ({ accession: acc, ...d }))}
          onLogout={() => { setRole("PUBLIC_VISITOR"); setToken(""); setUserName("Public Visitor"); setAuthView("public"); }}
        />
      )}

      {/* ADMIN WORKSPACE */}
      {role === "PLATFORM_ADMINISTRATOR" && (
        <div style={{ maxWidth: 1200, margin: "24px auto", padding: "0 24px" }}>
          <div style={card}>
            <h2>Platform Administrator Workspace</h2>
            <h3>User Management &amp; Researcher Approvals</h3>
            <table style={{ width: "100%", borderCollapse: "collapse", marginBottom: 18 }}>
              <thead><tr style={{ background: "#E9DDF8" }}><th style={{ padding: 8, textAlign: "left" }}>Email</th><th>Role</th><th>Status</th><th>Action</th></tr></thead>
              <tbody>
                {adminUsers.map((u) => (
                  <tr key={u.email} style={{ borderTop: "1px solid #E8DFF0" }}>
                    <td style={{ padding: 8 }}>{u.email}</td><td>{u.role}</td><td>{u.status}</td>
                    <td>{u.status === "PENDING_APPROVAL" && <button onClick={() => approveUser(u.email)} style={btnPrimary}>Approve</button>}</td>
                  </tr>
                ))}
              </tbody>
            </table>
            <h3>Audit Logs ({auditLogs.length})</h3>
            <ul>{auditLogs.slice(-10).map((l, i) => <li key={i}><code>{l.timestamp_utc}</code> — {l.actor}: {l.action} ({l.target})</li>)}</ul>
          </div>
        </div>
      )}
    </div>
  );
}

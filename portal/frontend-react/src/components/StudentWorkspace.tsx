import React, { useEffect, useState } from "react";
import { ScientificDiagram, MolecularBioSimulator } from "./MolecularBioSimulators";
import { ResearchExplorer } from "./ResearchExplorer";
import { InteractiveLabs } from "./InteractiveLabs";

interface StudentWorkspaceProps {
  apiBase: string;
  token: string;
  userEmail: string;
  userName: string;
  datasets: any[];
  onLogout: () => void;
}

const NAV_GROUPS = [
  { group: "LEARNING", items: [{ id: "dashboard", label: "Dashboard" }, { id: "courses", label: "All Courses (10)" }] },
  { group: "PRACTICAL LEARNING", items: [{ id: "labs", label: "Interactive Labs (8)" }, { id: "research-explorer", label: "Research Explorer" }, { id: "projects", label: "Guided Projects" }] },
  { group: "EVALUATION", items: [{ id: "assignments", label: "Assignments" }, { id: "assessments", label: "Assessments & QR" }, { id: "results", label: "My Results" }] },
  { group: "ACHIEVEMENTS & AI", items: [{ id: "certificates", label: "Certificates" }, { id: "assistant", label: "AI Learning Assistant" }] },
  { group: "ACCOUNT", items: [{ id: "profile", label: "Profile & Settings" }] },
];

export const StudentWorkspace: React.FC<StudentWorkspaceProps> = ({
  apiBase,
  token,
  userEmail,
  userName,
  datasets,
  onLogout,
}) => {
  const [activeNav, setActiveNav] = useState<string>("dashboard");
  const [searchQuery, setSearchQuery] = useState<string>("");
  const [dashboard, setDashboard] = useState<any>(null);
  const [courses, setCourses] = useState<any[]>([]);
  const [selectedCourse, setSelectedCourse] = useState<any>(null);
  const [activeLessonIdx, setActiveLessonIdx] = useState<number>(0);
  const [selectedCheckOpt, setSelectedCheckOpt] = useState<string>("");

  const [assignments, setAssignments] = useState<any[]>([]);
  const [submissions, setSubmissions] = useState<any[]>([]);
  const [asgText, setAsgText] = useState<Record<string, string>>({});

  const [assessments, setAssessments] = useState<any[]>([]);
  const [results, setResults] = useState<any[]>([]);
  const [qrInput, setQrInput] = useState<string>("");
  const [activeAssessment, setActiveAssessment] = useState<any>(null);
  const [answers, setAnswers] = useState<Record<string, string>>({});
  const [asmMsg, setAsmMsg] = useState<string>("");

  const [projects, setProjects] = useState<any[]>([]);
  const [projSubs, setProjSubs] = useState<any[]>([]);
  const [projText, setProjText] = useState<Record<string, string>>({});

  // AI Assistant
  const [aiQuestion, setAiQuestion] = useState<string>("");
  const [aiAnswer, setAiAnswer] = useState<string>("");

  // Editable Profile & Settings
  const [profile, setProfile] = useState<any>({
    full_name: userName,
    email: userEmail,
    institution: "",
    department: "",
    degree: "",
    academic_year: "",
    interests: "",
    email_notifications: true,
  });
  const [profileMsg, setProfileMsg] = useState<string>("");

  const headers = { "Content-Type": "application/json", Authorization: `Bearer ${token}` };

  const loadAll = async () => {
    try {
      const [dRes, cRes, aRes, qRes, pRes, prRes] = await Promise.all([
        fetch(`${apiBase}/api/student/dashboard`, { headers }),
        fetch(`${apiBase}/api/student/courses`, { headers }),
        fetch(`${apiBase}/api/student/assignments`, { headers }),
        fetch(`${apiBase}/api/student/assessments`, { headers }),
        fetch(`${apiBase}/api/student/projects`, { headers }),
        fetch(`${apiBase}/api/student/profile`, { headers }),
      ]);
      if (prRes.ok) {
        const prData = await prRes.json();
        if (prData.profile) setProfile(prData.profile);
      }
      if (dRes.ok) setDashboard(await dRes.json());
      if (cRes.ok) {
        const cd = await cRes.json();
        setCourses(cd.courses || []);
      }
      if (aRes.ok) {
        const ad = await aRes.json();
        setAssignments(ad.assignments || []);
        setSubmissions(ad.submissions || []);
      }
      if (qRes.ok) {
        const qd = await qRes.json();
        setAssessments(qd.assessments || []);
        setResults(qd.results || []);
      }
      if (pRes.ok) {
        const pd = await pRes.json();
        setProjects(pd.projects || []);
        setProjSubs(pd.submissions || []);
      }
    } catch {
      // ignore transient errors
    }
  };

  useEffect(() => {
    loadAll();
  }, [token]);

  const handleEnroll = async (courseId: string) => {
    await fetch(`${apiBase}/api/student/courses/${courseId}/enroll`, { method: "POST", headers });
    loadAll();
  };

  const handleCompleteLesson = async (lessonId: string) => {
    await fetch(`${apiBase}/api/student/lessons/${lessonId}/complete`, { method: "POST", headers });
    loadAll();
  };

  const handleSubmitAssignment = async (assignmentId: string) => {
    const content = asgText[assignmentId] || "";
    if (!content.trim()) return;
    await fetch(`${apiBase}/api/student/assignments/${assignmentId}/submit`, {
      method: "POST",
      headers,
      body: JSON.stringify({ content }),
    });
    setAsgText({ ...asgText, [assignmentId]: "" });
    loadAll();
  };

  const handleAccessQR = async () => {
    setAsmMsg("");
    const res = await fetch(`${apiBase}/api/student/assessments/qr`, {
      method: "POST",
      headers,
      body: JSON.stringify({ qr_code: qrInput }),
    });
    const data = await res.json();
    if (res.ok) {
      setActiveAssessment(data.assessment);
      setAnswers({});
    } else {
      setAsmMsg(data.detail || "Invalid QR code.");
    }
  };

  const handleSubmitAssessment = async () => {
    if (!activeAssessment) return;
    const res = await fetch(`${apiBase}/api/student/assessments/${activeAssessment.id}/submit`, {
      method: "POST",
      headers,
      body: JSON.stringify({ answers }),
    });
    const data = await res.json();
    if (res.ok) {
      setAsmMsg(`Graded: ${data.result.score}% (${data.result.correct}/${data.result.total})`);
      setActiveAssessment(null);
      loadAll();
    }
  };

  const handleSubmitProject = async (projectId: string) => {
    const summary = projText[projectId] || "";
    if (!summary.trim()) return;
    await fetch(`${apiBase}/api/student/projects/${projectId}/submit`, {
      method: "POST",
      headers,
      body: JSON.stringify({ summary }),
    });
    setProjText({ ...projText, [projectId]: "" });
    loadAll();
  };

  const handleAskAssistant = async (e: React.FormEvent) => {
    e.preventDefault();
    const res = await fetch(`${apiBase}/api/student/assistant`, {
      method: "POST",
      headers,
      body: JSON.stringify({ question: aiQuestion }),
    });
    const data = await res.json();
    if (res.ok) setAiAnswer(`${data.answer} — ${data.disclaimer}`);
  };

  const filteredCourses = courses.filter(
    (c) =>
      c.title.toLowerCase().includes(searchQuery.toLowerCase()) ||
      c.category.toLowerCase().includes(searchQuery.toLowerCase())
  );

  const handleSaveProfile = async (e: React.FormEvent) => {
    e.preventDefault();
    setProfileMsg("");
    const res = await fetch(`${apiBase}/api/student/profile`, {
      method: "PUT",
      headers,
      body: JSON.stringify(profile),
    });
    if (res.ok) setProfileMsg("Profile & settings saved.");
    else setProfileMsg("Failed to save profile.");
  };

  return (
    <div style={{ display: "flex", minHeight: "100vh", background: "#F5F0FB", color: "#4B2878", fontFamily: "Times New Roman, Times, serif" }}>
      <aside style={{ width: "250px", background: "#4B2878", color: "#FFFFFF", display: "flex", flexDirection: "column", flexShrink: 0 }}>
        <div style={{ padding: "18px 16px", borderBottom: "1px solid rgba(255,255,255,0.12)" }}>
          <div style={{ fontWeight: 700, fontSize: "15px" }}>Q-Cancer Academy</div>
          <div style={{ fontSize: "11px", color: "#8B5CC7" }}>Student Learning Ecosystem</div>
        </div>
        <nav style={{ flex: 1, overflowY: "auto", padding: "10px 8px" }}>
          {NAV_GROUPS.map((g) => (
            <div key={g.group} style={{ marginBottom: "12px" }}>
              <div style={{ fontSize: "10px", fontWeight: 700, color: "#94A3B8", padding: "4px 12px", letterSpacing: "0.06em" }}>{g.group}</div>
              {g.items.map((item) => (
                <button
                  key={item.id}
                  onClick={() => { setActiveNav(item.id); setSelectedCourse(null); }}
                  style={{
                    width: "100%",
                    textAlign: "left",
                    padding: "8px 12px",
                    marginBottom: "2px",
                    borderRadius: "6px",
                    border: "none",
                    cursor: "pointer",
                    fontSize: "13px",
                    background: activeNav === item.id ? "#7041A6" : "transparent",
                    color: activeNav === item.id ? "#FFFFFF" : "#CBD5E1",
                  }}
                >
                  {item.label}
                </button>
              ))}
            </div>
          ))}
        </nav>
        <div style={{ padding: "12px", borderTop: "1px solid rgba(255,255,255,0.12)" }}>
          <div style={{ fontSize: "12px", color: "#CBD5E1", marginBottom: "8px" }}>{userName || userEmail}</div>
          <button onClick={onLogout} style={{ width: "100%", padding: "7px", borderRadius: "6px", border: "1px solid rgba(255,255,255,0.25)", background: "transparent", color: "#fff", cursor: "pointer", fontSize: "12px" }}>
            Sign Out
          </button>
        </div>
      </aside>

      <div style={{ flex: 1, display: "flex", flexDirection: "column", minWidth: 0 }}>
        <header style={{ background: "#FFFFFF", borderBottom: "1px solid #E8DFF0", padding: "14px 24px", display: "flex", justifyContent: "space-between", alignItems: "center", gap: "12px", flexWrap: "wrap" }}>
          <h1 style={{ margin: 0, fontSize: "19px", fontWeight: 700, color: "#4B2878" }}>
            {activeNav.replace("-", " ").toUpperCase()}
          </h1>
          <input
            value={searchQuery}
            onChange={(e) => { setSearchQuery(e.target.value); setActiveNav("courses"); }}
            placeholder="Search 10 scientific courses..."
            style={{ padding: "7px 12px", borderRadius: "6px", border: "1px solid #CBD5E1", width: "240px", fontSize: "13px" }}
          />
        </header>

        <main style={{ padding: "24px", flex: 1 }}>
          {activeNav === "dashboard" && (
            <div>
              <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fit, minmax(180px, 1fr))", gap: "16px", marginBottom: "20px" }}>
                <div style={{ background: "#fff", border: "1px solid #E8DFF0", borderRadius: "10px", padding: "16px" }}>
                  <div style={{ fontSize: "12px", color: "#64748B" }}>Overall Progress</div>
                  <div style={{ fontSize: "26px", fontWeight: 700, color: "#7041A6" }}>{dashboard?.overall_progress ?? 0}%</div>
                </div>
                <div style={{ background: "#fff", border: "1px solid #E8DFF0", borderRadius: "10px", padding: "16px" }}>
                  <div style={{ fontSize: "12px", color: "#64748B" }}>Enrolled Courses</div>
                  <div style={{ fontSize: "26px", fontWeight: 700, color: "#4B2878" }}>{dashboard?.enrolled_count ?? 0}</div>
                </div>
                <div style={{ background: "#fff", border: "1px solid #E8DFF0", borderRadius: "10px", padding: "16px" }}>
                  <div style={{ fontSize: "12px", color: "#64748B" }}>Pending Assignments</div>
                  <div style={{ fontSize: "26px", fontWeight: 700, color: "#8064CC" }}>{dashboard?.pending_assignments ?? 0}</div>
                </div>
                <div style={{ background: "#fff", border: "1px solid #E8DFF0", borderRadius: "10px", padding: "16px" }}>
                  <div style={{ fontSize: "12px", color: "#64748B" }}>Certificates Earned</div>
                  <div style={{ fontSize: "26px", fontWeight: 700, color: "#259B75" }}>{dashboard?.certificates?.length ?? 0}</div>
                </div>
              </div>
              <div style={{ background: "#fff", border: "1px solid #E8DFF0", borderRadius: "10px", padding: "20px" }}>
                <h2 style={{ margin: "0 0 10px", fontSize: "16px" }}>Continue Learning</h2>
                {courses.filter((c) => c.enrolled).map((c) => (
                  <div key={c.id} style={{ display: "flex", justifyContent: "space-between", alignItems: "center", padding: "10px 0", borderBottom: "1px solid #F1F5F9" }}>
                    <div>
                      <strong>{c.title}</strong>
                      <div style={{ fontSize: "12px", color: "#64748B" }}>{c.category} · {c.progress}% complete</div>
                    </div>
                    <button onClick={() => { setSelectedCourse(c); setActiveLessonIdx(0); setActiveNav("courses"); }} style={{ padding: "6px 12px", background: "#7041A6", color: "#fff", border: "none", borderRadius: "6px", cursor: "pointer", fontSize: "12px" }}>
                      Open Course
                    </button>
                  </div>
                ))}
              </div>
            </div>
          )}

          {activeNav === "courses" && !selectedCourse && (
            <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fit, minmax(300px, 1fr))", gap: "16px" }}>
              {filteredCourses.map((c) => (
                <div key={c.id} style={{ background: "#fff", border: "1px solid #E8DFF0", borderRadius: "10px", padding: "18px", display: "flex", flexDirection: "column", justifyContent: "space-between" }}>
                  <div>
                    <div style={{ fontSize: "11px", fontWeight: 700, color: "#8B5CC7" }}>{c.category} · {c.level}</div>
                    <h3 style={{ margin: "6px 0", fontSize: "16px" }}>{c.title}</h3>
                    <p style={{ fontSize: "13px", color: "#475569", margin: "0 0 10px" }}>{c.description}</p>
                    <div style={{ fontSize: "12px", color: "#64748B" }}>Instructor: {c.instructor} · {c.duration} · Progress: {c.progress}%</div>
                  </div>
                  <div style={{ marginTop: "14px", display: "flex", gap: "8px" }}>
                    {!c.enrolled ? (
                      <button onClick={() => handleEnroll(c.id)} style={{ padding: "7px 12px", background: "#259B75", color: "#fff", border: "none", borderRadius: "6px", cursor: "pointer", fontSize: "12px" }}>
                        Enroll
                      </button>
                    ) : (
                      <button onClick={() => { setSelectedCourse(c); setActiveLessonIdx(0); }} style={{ padding: "7px 12px", background: "#7041A6", color: "#fff", border: "none", borderRadius: "6px", cursor: "pointer", fontSize: "12px" }}>
                        Open Player
                      </button>
                    )}
                  </div>
                </div>
              ))}
            </div>
          )}

          {activeNav === "courses" && selectedCourse && (() => {
            const lesson = selectedCourse.lessons[activeLessonIdx];
            const isCompleted = (selectedCourse.completed_lessons || []).includes(lesson?.id);
            return (
              <div style={{ display: "grid", gridTemplateColumns: "260px 1fr", gap: "20px" }}>
                <div style={{ background: "#fff", border: "1px solid #E8DFF0", borderRadius: "10px", padding: "14px", height: "fit-content", maxHeight: "75vh", overflowY: "auto" }}>
                  <button onClick={() => setSelectedCourse(null)} style={{ marginBottom: "10px", background: "none", border: "none", color: "#7041A6", cursor: "pointer", fontSize: "12px", padding: 0 }}>
                    ← All Courses
                  </button>
                  <div style={{ fontWeight: 700, fontSize: "13px", marginBottom: "10px" }}>{selectedCourse.title}</div>
                  {selectedCourse.lessons.map((l: any, idx: number) => {
                    const done = (selectedCourse.completed_lessons || []).includes(l.id);
                    return (
                      <button
                        key={l.id}
                        onClick={() => { setActiveLessonIdx(idx); setSelectedCheckOpt(""); }}
                        style={{
                          width: "100%", textAlign: "left", padding: "7px 8px", marginBottom: "3px", borderRadius: "6px", border: "none", cursor: "pointer", fontSize: "12px",
                          background: idx === activeLessonIdx ? "#E9DDF8" : "transparent",
                          color: idx === activeLessonIdx ? "#7041A6" : "#334155",
                          fontWeight: idx === activeLessonIdx ? 600 : 400,
                        }}
                      >
                        {done ? "✓ " : ""}{l.module ? `M${l.module}: ` : ""}{l.title}
                      </button>
                    );
                  })}
                </div>

                <div style={{ background: "#fff", border: "1px solid #E8DFF0", borderRadius: "10px", padding: "24px" }}>
                  {lesson && (
                    <div>
                      <div style={{ fontSize: "12px", color: "#64748B", marginBottom: "4px" }}>
                        {selectedCourse.title} / {lesson.module_title || "Module"} / Lesson {activeLessonIdx + 1} of {selectedCourse.lessons.length}
                        {lesson.duration_min ? ` · ${lesson.duration_min} min` : ""}
                      </div>
                      <h2 style={{ margin: "0 0 12px", color: "#4B2878" }}>{lesson.title}</h2>

                      {lesson.objectives && (
                        <div style={{ padding: "10px 14px", background: "#F8FAFC", borderRadius: "8px", marginBottom: "14px", fontSize: "13px" }}>
                          <strong>Learning Objectives:</strong>
                          <ul style={{ margin: "4px 0 0", paddingLeft: "18px" }}>
                            {lesson.objectives.map((o: string, i: number) => <li key={i}>{o}</li>)}
                          </ul>
                        </div>
                      )}

                      <div style={{ fontSize: "14px", lineHeight: 1.7, whiteSpace: "pre-line", color: "#1E293B" }}>{lesson.content}</div>

                      {lesson.diagram_type && <ScientificDiagram type={lesson.diagram_type} caption={lesson.diagram_caption} />}
                      {lesson.sim_id && <MolecularBioSimulator simId={lesson.sim_id} />}

                      {lesson.examples && (
                        <div style={{ fontSize: "13px", color: "#475569", margin: "10px 0" }}>
                          <strong>Example:</strong> {lesson.examples}
                        </div>
                      )}

                      <div style={{ padding: "14px", background: "#F8FAFC", borderRadius: "8px", border: "1px solid #E8DFF0", margin: "16px 0", fontSize: "13px" }}>
                        <strong>Knowledge Check:</strong> {lesson.check_q}
                        {lesson.check_options ? (
                          <div style={{ marginTop: "8px" }}>
                            {lesson.check_options.map((opt: string) => (
                              <label key={opt} style={{ display: "block", marginBottom: "4px", cursor: "pointer" }}>
                                <input type="radio" name={lesson.id} checked={selectedCheckOpt === opt} onChange={() => setSelectedCheckOpt(opt)} /> {opt}
                              </label>
                            ))}
                            {selectedCheckOpt && (
                              <div style={{ marginTop: "6px", color: selectedCheckOpt === lesson.check_a ? "#259B75" : "#DC2626", fontWeight: 600 }}>
                                {selectedCheckOpt === lesson.check_a ? "Correct! " : "Not quite. "}
                                {lesson.check_explanation || `Answer: ${lesson.check_a}`}
                              </div>
                            )}
                          </div>
                        ) : (
                          <div style={{ color: "#259B75", marginTop: "4px" }}>Answer: {lesson.check_a}</div>
                        )}
                      </div>

                      {lesson.further_reading && (
                        <div style={{ fontSize: "12px", color: "#64748B", marginBottom: "14px" }}>
                          <strong>Further Reading:</strong> {lesson.further_reading}
                        </div>
                      )}

                      <div style={{ display: "flex", gap: "10px", flexWrap: "wrap" }}>
                        {activeLessonIdx > 0 && (
                          <button onClick={() => { setActiveLessonIdx(activeLessonIdx - 1); setSelectedCheckOpt(""); }} style={{ padding: "8px 14px", background: "#E8DFF0", color: "#4B2878", border: "none", borderRadius: "6px", cursor: "pointer", fontSize: "13px" }}>
                            ← Previous
                          </button>
                        )}
                        <button onClick={() => handleCompleteLesson(lesson.id)} style={{ padding: "8px 14px", background: isCompleted ? "#15803D" : "#259B75", color: "#fff", border: "none", borderRadius: "6px", cursor: "pointer", fontSize: "13px" }}>
                          {isCompleted ? "✓ Completed" : "Mark Lesson Complete"}
                        </button>
                        {activeLessonIdx + 1 < selectedCourse.lessons.length && (
                          <button onClick={() => { setActiveLessonIdx(activeLessonIdx + 1); setSelectedCheckOpt(""); }} style={{ padding: "8px 14px", background: "#7041A6", color: "#fff", border: "none", borderRadius: "6px", cursor: "pointer", fontSize: "13px" }}>
                            Next Lesson →
                          </button>
                        )}
                      </div>
                    </div>
                  )}
                </div>
              </div>
            );
          })()}

          {activeNav === "labs" && (
            <InteractiveLabs datasets={datasets} />
          )}

          {activeNav === "research-explorer" && (
            <ResearchExplorer apiBase={apiBase} datasets={datasets} />
          )}

          {activeNav === "assignments" && (
            <div style={{ display: "flex", flexDirection: "column", gap: "14px" }}>
              {assignments.map((a) => (
                <div key={a.id} style={{ background: "#fff", border: "1px solid #E8DFF0", borderRadius: "10px", padding: "18px" }}>
                  <div style={{ fontWeight: 700 }}>{a.title} ({a.course_id})</div>
                  <div style={{ fontSize: "12px", color: "#64748B", marginBottom: "8px" }}>Faculty: {a.faculty} · Due: {a.due_date}</div>
                  <p style={{ fontSize: "13px" }}>{a.description}</p>
                  <textarea value={asgText[a.id] || ""} onChange={(e) => setAsgText({ ...asgText, [a.id]: e.target.value })} placeholder="Write your submission..." rows={2} style={{ width: "100%", padding: "8px", borderRadius: "6px", border: "1px solid #CBD5E1", boxSizing: "border-box" }} />
                  <button onClick={() => handleSubmitAssignment(a.id)} style={{ marginTop: "8px", padding: "7px 14px", background: "#7041A6", color: "#fff", border: "none", borderRadius: "6px", cursor: "pointer", fontSize: "12px" }}>
                    Submit Assignment
                  </button>
                </div>
              ))}
              {submissions.length > 0 && (
                <div style={{ background: "#fff", border: "1px solid #E8DFF0", borderRadius: "10px", padding: "16px", fontSize: "13px" }}>
                  <strong>Submission History:</strong> {submissions.length} submitted.
                </div>
              )}
            </div>
          )}

          {activeNav === "assessments" && (
            <div style={{ background: "#fff", border: "1px solid #E8DFF0", borderRadius: "10px", padding: "20px" }}>
              <h2 style={{ margin: "0 0 12px", fontSize: "16px" }}>Assessments &amp; QR-Code Tests</h2>
              <div style={{ display: "flex", gap: "8px", marginBottom: "16px" }}>
                <input value={qrInput} onChange={(e) => setQrInput(e.target.value)} placeholder="Enter QR code (e.g. QCANCER-METH-101)" style={{ padding: "8px", borderRadius: "6px", border: "1px solid #CBD5E1", width: "260px" }} />
                <button onClick={handleAccessQR} style={{ padding: "8px 14px", background: "#8064CC", color: "#fff", border: "none", borderRadius: "6px", cursor: "pointer" }}>
                  Open QR Assessment
                </button>
              </div>
              {asmMsg && <div style={{ marginBottom: "12px", color: "#259B75", fontWeight: 600, fontSize: "13px" }}>{asmMsg}</div>}
              {!activeAssessment ? (
                assessments.map((a) => (
                  <div key={a.id} style={{ padding: "10px", border: "1px solid #E8DFF0", borderRadius: "8px", marginBottom: "8px", display: "flex", justifyContent: "space-between", alignItems: "center" }}>
                    <div><strong>{a.title}</strong> ({a.duration_min} min)</div>
                    <button onClick={() => { setActiveAssessment(a); setAnswers({}); }} style={{ padding: "6px 12px", background: "#7041A6", color: "#fff", border: "none", borderRadius: "6px", cursor: "pointer", fontSize: "12px" }}>
                      Start Quiz
                    </button>
                  </div>
                ))
              ) : (
                <div>
                  <h3>{activeAssessment.title}</h3>
                  {activeAssessment.questions.map((q: any) => (
                    <div key={q.id} style={{ marginBottom: "12px" }}>
                      <div style={{ fontWeight: 600, fontSize: "13px", marginBottom: "4px" }}>{q.prompt}</div>
                      {q.options.map((opt: string) => (
                        <label key={opt} style={{ display: "block", fontSize: "13px" }}>
                          <input type="radio" name={q.id} checked={answers[q.id] === opt} onChange={() => setAnswers({ ...answers, [q.id]: opt })} /> {opt}
                        </label>
                      ))}
                    </div>
                  ))}
                  <button onClick={handleSubmitAssessment} style={{ padding: "8px 16px", background: "#259B75", color: "#fff", border: "none", borderRadius: "6px", cursor: "pointer" }}>
                    Submit Answers
                  </button>
                </div>
              )}
            </div>
          )}

          {activeNav === "projects" && (
            <div style={{ display: "flex", flexDirection: "column", gap: "14px" }}>
              {projects.map((p) => (
                <div key={p.id} style={{ background: "#fff", border: "1px solid #E8DFF0", borderRadius: "10px", padding: "18px" }}>
                  <div style={{ fontWeight: 700 }}>{p.title} <span style={{ fontSize: "11px", color: "#8B5CC7" }}>({p.type})</span></div>
                  <p style={{ fontSize: "13px", color: "#475569" }}>{p.objective}</p>
                  <input value={projText[p.id] || ""} onChange={(e) => setProjText({ ...projText, [p.id]: e.target.value })} placeholder="Project findings summary..." style={{ width: "100%", padding: "8px", borderRadius: "6px", border: "1px solid #CBD5E1", boxSizing: "border-box" }} />
                  <button onClick={() => handleSubmitProject(p.id)} style={{ marginTop: "8px", padding: "7px 14px", background: "#7041A6", color: "#fff", border: "none", borderRadius: "6px", cursor: "pointer", fontSize: "12px" }}>
                    Submit Project
                  </button>
                </div>
              ))}
              {projSubs.length > 0 && <div style={{ fontSize: "13px", color: "#259B75" }}>Submitted projects: {projSubs.length}</div>}
            </div>
          )}

          {activeNav === "results" && (
            <div style={{ background: "#fff", border: "1px solid #E8DFF0", borderRadius: "10px", padding: "20px" }}>
              <h2 style={{ margin: "0 0 12px", fontSize: "16px" }}>My Assessment Results</h2>
              {results.length === 0 ? <div style={{ fontSize: "13px", color: "#64748B" }}>No assessments completed yet.</div> : results.map((r, i) => (
                <div key={i} style={{ padding: "8px 0", borderBottom: "1px solid #F1F5F9", fontSize: "13px" }}>
                  <strong>{r.title}</strong> — Score: {r.score}% ({r.correct}/{r.total})
                </div>
              ))}
            </div>
          )}

          {activeNav === "certificates" && (
            <div style={{ background: "#fff", border: "1px solid #E8DFF0", borderRadius: "10px", padding: "20px" }}>
              <h2 style={{ margin: "0 0 12px", fontSize: "16px" }}>Earned Certificates</h2>
              {(!dashboard?.certificates || dashboard.certificates.length === 0) ? (
                <div style={{ fontSize: "13px", color: "#64748B" }}>Complete all lessons in a course to earn a verified certificate.</div>
              ) : (
                dashboard.certificates.map((c: any) => (
                  <div key={c.id} style={{ padding: "12px", border: "1px solid #259B75", borderRadius: "8px", marginBottom: "8px", fontSize: "13px" }}>
                    <strong>{c.course_title}</strong> — Certificate ID: <code>{c.id}</code> (Issued: {c.issued_at})
                  </div>
                ))
              )}
            </div>
          )}

          {activeNav === "assistant" && (
            <div style={{ background: "#fff", border: "1px solid #E8DFF0", borderRadius: "10px", padding: "20px" }}>
              <h2 style={{ margin: "0 0 12px", fontSize: "16px" }}>AI Course Learning Assistant</h2>
              <form onSubmit={handleAskAssistant} style={{ display: "flex", gap: "8px", marginBottom: "12px" }}>
                <input value={aiQuestion} onChange={(e) => setAiQuestion(e.target.value)} placeholder="Ask about DNA methylation, cfDNA, QSVM, VQC..." style={{ flex: 1, padding: "8px", borderRadius: "6px", border: "1px solid #CBD5E1" }} />
                <button type="submit" style={{ padding: "8px 16px", background: "#7041A6", color: "#fff", border: "none", borderRadius: "6px", cursor: "pointer" }}>
                  Ask
                </button>
              </form>
              {aiAnswer && <div style={{ padding: "12px", background: "#F8FAFC", borderRadius: "8px", fontSize: "13px" }}>{aiAnswer}</div>}
            </div>
          )}

          {activeNav === "profile" && (
            <form onSubmit={handleSaveProfile} style={{ background: "#fff", border: "1px solid #E8DFF0", borderRadius: "10px", padding: "20px", maxWidth: "540px", fontSize: "13px" }}>
              <h2 style={{ margin: "0 0 14px", fontSize: "16px" }}>Editable Student Profile &amp; Settings</h2>
              <label style={{ display: "block", marginBottom: "4px", color: "#64748B" }}>Full Name</label>
              <input value={profile.full_name || ""} onChange={(e) => setProfile({ ...profile, full_name: e.target.value })} style={{ width: "100%", padding: "8px", marginBottom: "10px", borderRadius: "6px", border: "1px solid #CBD5E1", boxSizing: "border-box" }} />
              <label style={{ display: "block", marginBottom: "4px", color: "#64748B" }}>Institution</label>
              <input value={profile.institution || ""} onChange={(e) => setProfile({ ...profile, institution: e.target.value })} placeholder="University / College" style={{ width: "100%", padding: "8px", marginBottom: "10px", borderRadius: "6px", border: "1px solid #CBD5E1", boxSizing: "border-box" }} />
              <label style={{ display: "block", marginBottom: "4px", color: "#64748B" }}>Department</label>
              <input value={profile.department || ""} onChange={(e) => setProfile({ ...profile, department: e.target.value })} placeholder="Department" style={{ width: "100%", padding: "8px", marginBottom: "10px", borderRadius: "6px", border: "1px solid #CBD5E1", boxSizing: "border-box" }} />
              <label style={{ display: "block", marginBottom: "4px", color: "#64748B" }}>Degree &amp; Academic Year</label>
              <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: "8px", marginBottom: "10px" }}>
                <input value={profile.degree || ""} onChange={(e) => setProfile({ ...profile, degree: e.target.value })} placeholder="e.g. MSc Bioinformatics" style={{ padding: "8px", borderRadius: "6px", border: "1px solid #CBD5E1" }} />
                <input value={profile.academic_year || ""} onChange={(e) => setProfile({ ...profile, academic_year: e.target.value })} placeholder="e.g. Year 2" style={{ padding: "8px", borderRadius: "6px", border: "1px solid #CBD5E1" }} />
              </div>
              <label style={{ display: "block", marginBottom: "4px", color: "#64748B" }}>Learning Interests</label>
              <input value={profile.interests || ""} onChange={(e) => setProfile({ ...profile, interests: e.target.value })} placeholder="DNA methylation, QML, cfDNA..." style={{ width: "100%", padding: "8px", marginBottom: "10px", borderRadius: "6px", border: "1px solid #CBD5E1", boxSizing: "border-box" }} />
              <label style={{ display: "flex", alignItems: "center", gap: "8px", marginBottom: "14px", cursor: "pointer" }}>
                <input type="checkbox" checked={!!profile.email_notifications} onChange={(e) => setProfile({ ...profile, email_notifications: e.target.checked })} />
                Receive course &amp; assessment notifications
              </label>
              <button type="submit" style={{ padding: "9px 16px", background: "#7041A6", color: "#fff", border: "none", borderRadius: "6px", fontWeight: 600, cursor: "pointer" }}>
                Save Profile &amp; Settings
              </button>
              {profileMsg && <div style={{ marginTop: "8px", color: "#259B75", fontWeight: 600 }}>{profileMsg}</div>}
            </form>
          )}
        </main>
      </div>
    </div>
  );
};

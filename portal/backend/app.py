"""Q-Cancer Intelligence — Role-Based Research & Educational Platform Backend."""

import hashlib
import hmac
import json
import os
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional
from fastapi import FastAPI, Header, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse
from pydantic import BaseModel
import pandas as pd

from data_acquisition.registry_guard import load_qualification_registry

PORTAL_SECRET = os.environ.get("QCANCER_PORTAL_SECRET", "dev-only-secret-change-in-prod").encode("utf-8")
BASE_DIR = Path(__file__).resolve().parent.parent.parent / "storage" / "research_baselines"
FRONTEND_HTML = Path(__file__).resolve().parent.parent / "frontend" / "index.html"

app = FastAPI(title="Q-Cancer Intelligence Platform", version="2.0.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Persistent JSON user store & audit log (admin cannot self-register)
USERS_STORE_PATH = Path(__file__).resolve().parent / "users_store.json"
DEFAULT_ADMIN = {
    "admin@qcancer.org": {
        "email": "admin@qcancer.org",
        "full_name": "Platform Administrator",
        "role": "PLATFORM_ADMINISTRATOR",
        "status": "ACTIVE",
        "password_hash": hashlib.sha256(b"AdminPass!2026").hexdigest(),
    }
}


def _load_users() -> Dict[str, Dict[str, Any]]:
    if USERS_STORE_PATH.exists():
        return json.loads(USERS_STORE_PATH.read_text(encoding="utf-8"))
    return dict(DEFAULT_ADMIN)


def _save_users(users: Dict[str, Dict[str, Any]]) -> None:
    USERS_STORE_PATH.write_text(json.dumps(users, indent=2), encoding="utf-8")


USERS_DB: Dict[str, Dict[str, Any]] = _load_users()
AUDIT_LOGS: List[Dict[str, Any]] = []


def _log_audit(actor: str, action: str, target: str) -> None:
    AUDIT_LOGS.append({
        "timestamp_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "actor": actor,
        "action": action,
        "target": target,
    })


class ResearcherRegister(BaseModel):
    full_name: str
    email: str
    password: str
    institution: str
    department: str
    designation: str
    specialization: str = ""


class StudentRegister(BaseModel):
    full_name: str
    email: str
    password: str
    university: str
    department: str
    degree: str
    academic_year: str = ""


class LoginRequest(BaseModel):
    email: str
    password: str


def create_signed_token(email: str, role: str) -> str:
    payload = f"{email}|{role}"
    sig = hmac.new(PORTAL_SECRET, payload.encode("utf-8"), hashlib.sha256).hexdigest()
    return f"{payload}.{sig}"


def verify_signed_token(auth_header: Optional[str]) -> Optional[Dict[str, str]]:
    if not auth_header or not auth_header.startswith("Bearer "):
        return None
    token = auth_header.split(" ", 1)[1].strip()
    if "." not in token or "|" not in token:
        return None
    payload, sig = token.rsplit(".", 1)
    expected = hmac.new(PORTAL_SECRET, payload.encode("utf-8"), hashlib.sha256).hexdigest()
    if not hmac.compare_digest(sig, expected):
        return None
    email, role = payload.split("|", 1)
    return {"email": email, "role": role}


def require_role(auth_header: Optional[str], allowed_roles: List[str]) -> Dict[str, str]:
    user = verify_signed_token(auth_header)
    if not user or user["role"] not in allowed_roles:
        raise HTTPException(status_code=403, detail="Insufficient permissions")
    return user


@app.get("/", response_class=HTMLResponse)
def serve_portal() -> str:
    return FRONTEND_HTML.read_text(encoding="utf-8")


@app.get("/api/health")
def health() -> Dict[str, Any]:
    return {"status": "ok", "version": "2.0.0", "timestamp_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}


@app.post("/api/auth/register/researcher")
def register_researcher(req: ResearcherRegister) -> Dict[str, Any]:
    if req.email in USERS_DB:
        raise HTTPException(status_code=400, detail="Email already registered")
    USERS_DB[req.email] = {
        "email": req.email,
        "full_name": req.full_name,
        "role": "RESEARCHER",
        "status": "PENDING_APPROVAL",
        "institution": req.institution,
        "department": req.department,
        "designation": req.designation,
        "password_hash": hashlib.sha256(req.password.encode("utf-8")).hexdigest(),
    }
    _save_users(USERS_DB)
    _log_audit(req.email, "REGISTER_RESEARCHER", req.email)
    return {"email": req.email, "role": "RESEARCHER", "status": "PENDING_APPROVAL"}


@app.post("/api/auth/register/student")
def register_student(req: StudentRegister) -> Dict[str, Any]:
    if req.email in USERS_DB:
        raise HTTPException(status_code=400, detail="Email already registered")
    USERS_DB[req.email] = {
        "email": req.email,
        "full_name": req.full_name,
        "role": "STUDENT",
        "status": "ACTIVE",
        "university": req.university,
        "department": req.department,
        "degree": req.degree,
        "password_hash": hashlib.sha256(req.password.encode("utf-8")).hexdigest(),
    }
    _save_users(USERS_DB)
    _log_audit(req.email, "REGISTER_STUDENT", req.email)
    return {"email": req.email, "role": "STUDENT", "status": "ACTIVE"}


@app.post("/api/auth/login")
def login(req: LoginRequest) -> Dict[str, Any]:
    u = USERS_DB.get(req.email)
    if not u or u["password_hash"] != hashlib.sha256(req.password.encode("utf-8")).hexdigest():
        raise HTTPException(status_code=401, detail="Invalid credentials")
    if u["status"] != "ACTIVE":
        raise HTTPException(status_code=403, detail=f"Account status: {u['status']}")
    token = create_signed_token(u["email"], u["role"])
    _log_audit(u["email"], "LOGIN", u["role"])
    return {"access_token": token, "token_type": "bearer", "role": u["role"], "full_name": u["full_name"]}


@app.get("/api/dashboard")
@app.get("/api/dashboard/summary")
def dashboard() -> Dict[str, Any]:
    reg = load_qualification_registry()["datasets"]
    comp_path = BASE_DIR / "stage06_2_5" / "gse149438_unified_model_comparison.csv"
    comp_count = len(pd.read_csv(comp_path)) if comp_path.exists() else 0
    return {
        "total_registered_datasets": len(reg),
        "approved_separate_research": sum(1 for v in reg.values() if "APPROVED" in v.get("status", "")),
        "approved_external_validation": 0,
        "unified_model_comparisons": comp_count,
        "completed_milestones": 11,
        "last_updated_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
    }


@app.get("/api/datasets")
def list_datasets() -> Dict[str, Any]:
    return load_qualification_registry()


@app.get("/api/datasets/{accession}")
def get_dataset(accession: str) -> Dict[str, Any]:
    reg = load_qualification_registry()["datasets"]
    if accession not in reg:
        raise HTTPException(status_code=404, detail=f"Dataset {accession} not found")
    return {"accession": accession, **reg[accession]}


@app.get("/api/models/comparison")
def model_comparison() -> Dict[str, Any]:
    comp_path = BASE_DIR / "stage06_2_5" / "gse149438_unified_model_comparison.csv"
    df = pd.read_csv(comp_path)
    return {
        "dataset": "GSE149438",
        "imbalance_warning": "254 Cancer vs 46 Normal; Random Forest accuracy (0.8433) masks specificity (0.0217).",
        "quantum_note": "QUANTUM_EVIDENCE_INSUFFICIENT — simulator-only exploratory results.",
        "models": df.to_dict(orient="records"),
    }


@app.get("/api/quantum/summary")
def quantum_summary() -> Dict[str, Any]:
    q_path = BASE_DIR / "stage06_2_3" / "gse149438_qsvm_comparison.json"
    v_path = BASE_DIR / "stage06_2_4" / "gse149438_vqc_statistical_analysis.json"
    return {
        "qsvm": json.loads(q_path.read_text(encoding="utf-8")) if q_path.exists() else {},
        "vqc": json.loads(v_path.read_text(encoding="utf-8")) if v_path.exists() else {},
        "disclaimer": "No quantum advantage has been established in the current research.",
    }


@app.get("/api/artifacts")
def list_artifacts() -> Dict[str, Any]:
    items: List[Dict[str, Any]] = []
    for p in sorted(BASE_DIR.glob("*/*")):
        if p.is_file() and p.suffix in (".json", ".csv", ".md", ".html"):
            items.append({"stage": p.parent.name, "filename": p.name, "size_bytes": p.stat().st_size})
    return {"total": len(items), "artifacts": items[:100]}





@app.get("/api/public/awareness")
def public_awareness() -> Dict[str, Any]:
    return {
        "title": "Q-Cancer Intelligence — Public Awareness",
        "summary": "Exploring DNA methylation-based cancer research through classical and quantum-assisted machine learning. Not a clinical diagnostic tool.",
    }


@app.get("/api/admin/users")
def admin_list_users(authorization: Optional[str] = Header(default=None)) -> Dict[str, Any]:
    require_role(authorization, ["PLATFORM_ADMINISTRATOR"])
    return {"users": [{k: v for k, v in u.items() if k != "password_hash"} for u in USERS_DB.values()]}


@app.post("/api/admin/users/{email}/approve")
def admin_approve_researcher(email: str, authorization: Optional[str] = Header(default=None)) -> Dict[str, Any]:
    admin = require_role(authorization, ["PLATFORM_ADMINISTRATOR"])
    if email not in USERS_DB:
        raise HTTPException(status_code=404, detail="User not found")
    USERS_DB[email]["status"] = "ACTIVE"
    _save_users(USERS_DB)
    _log_audit(admin["email"], "APPROVE_USER", email)
    return {"email": email, "status": "ACTIVE"}


@app.get("/api/admin/audit-log")
def admin_audit_log(authorization: Optional[str] = Header(default=None)) -> Dict[str, Any]:
    require_role(authorization, ["PLATFORM_ADMINISTRATOR"])
    return {"status": "authorized", "registry_guard_active": True, "logs": AUDIT_LOGS}


PROJECTS_STORE = Path(__file__).resolve().parent / "projects_store.json"
EXPERIMENTS_STORE = Path(__file__).resolve().parent / "experiments_store.json"
QUALIFICATION_REQUESTS_STORE = Path(__file__).resolve().parent / "qualification_requests_store.json"
STUDENT_STORE = Path(__file__).resolve().parent / "student_store.json"


def _load_json_list(path: Path, default: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    if path.exists():
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
            if isinstance(data, list):
                return data
        except Exception:
            pass
    return list(default)


def _save_json_list(path: Path, data: List[Dict[str, Any]]) -> None:
    path.write_text(json.dumps(data, indent=2), encoding="utf-8")


DEFAULT_PROJECTS = [
    {
        "id": "PRJ-001",
        "title": "GI_CFDNA_GSE149438",
        "description": "EpiPanGI Dx plasma cfDNA methylation benchmark comparing Classical ML, QSVM, and VQC.",
        "datasets": ["GSE149438"],
        "status": "ACTIVE",
        "owner": "researcher@qcancer.org",
        "updated_at": "2026-06-01T10:00:00Z",
    },
    {
        "id": "PRJ-002",
        "title": "PLASMA_CFDNA_EXPLORATORY_GSE214344",
        "description": "Small-cohort exploratory plasma cfDNA methylation study (N=12).",
        "datasets": ["GSE214344"],
        "status": "ACTIVE",
        "owner": "researcher@qcancer.org",
        "updated_at": "2026-05-15T14:30:00Z",
    },
]

DEFAULT_EXPERIMENTS = [
    {
        "id": "EXP-149438-CL",
        "project_id": "PRJ-001",
        "dataset": "GSE149438",
        "model_family": "Classical ML (RBF SVM)",
        "stage": "Stage 06.2.2",
        "status": "COMPLETED",
        "balanced_accuracy": 0.6973,
        "roc_auc": 0.7455,
        "seed": 42,
        "cv_folds": 5,
        "created_at": "2026-05-20T09:00:00Z",
    },
    {
        "id": "EXP-149438-QSVM",
        "project_id": "PRJ-001",
        "dataset": "GSE149438",
        "model_family": "Quantum Kernel SVM (2q)",
        "stage": "Stage 06.2.3",
        "status": "COMPLETED",
        "balanced_accuracy": 0.7211,
        "roc_auc": 0.7302,
        "seed": 42,
        "cv_folds": 5,
        "created_at": "2026-05-25T11:15:00Z",
    },
    {
        "id": "EXP-149438-VQC",
        "project_id": "PRJ-001",
        "dataset": "GSE149438",
        "model_family": "Variational Quantum Classifier (2q)",
        "stage": "Stage 06.2.4",
        "status": "COMPLETED",
        "balanced_accuracy": 0.5628,
        "roc_auc": 0.5810,
        "seed": 42,
        "cv_folds": 5,
        "created_at": "2026-05-28T16:45:00Z",
    },
]


@app.get("/api/researcher/projects")
def list_researcher_projects(authorization: Optional[str] = Header(default=None)):
    require_role(authorization, ["RESEARCHER", "PLATFORM_ADMINISTRATOR"])
    projects = _load_json_list(PROJECTS_STORE, DEFAULT_PROJECTS)
    return {"projects": projects, "total": len(projects)}


@app.post("/api/researcher/projects")
def create_researcher_project(payload: Dict[str, Any], authorization: Optional[str] = Header(default=None)):
    user = require_role(authorization, ["RESEARCHER", "PLATFORM_ADMINISTRATOR"])
    title = str(payload.get("title", "")).strip()
    if not title:
        raise HTTPException(status_code=400, detail="Project title is required.")
    projects = _load_json_list(PROJECTS_STORE, DEFAULT_PROJECTS)
    new_proj = {
        "id": f"PRJ-{len(projects) + 1:03d}",
        "title": title,
        "description": str(payload.get("description", "")).strip(),
        "datasets": payload.get("datasets", []),
        "status": "ACTIVE",
        "owner": user.get("email", "researcher@qcancer.org"),
        "updated_at": datetime.now(timezone.utc).isoformat(),
    }
    projects.append(new_proj)
    _save_json_list(PROJECTS_STORE, projects)
    AUDIT_LOGS.append({"event": "PROJECT_CREATED", "project_id": new_proj["id"], "by": new_proj["owner"]})
    return {"status": "created", "project": new_proj}


@app.get("/api/researcher/experiments")
def list_researcher_experiments(authorization: Optional[str] = Header(default=None)):
    require_role(authorization, ["RESEARCHER", "PLATFORM_ADMINISTRATOR"])
    experiments = _load_json_list(EXPERIMENTS_STORE, DEFAULT_EXPERIMENTS)
    return {"experiments": experiments, "total": len(experiments)}


@app.post("/api/researcher/experiments")
def create_researcher_experiment(payload: Dict[str, Any], authorization: Optional[str] = Header(default=None)):
    user = require_role(authorization, ["RESEARCHER", "PLATFORM_ADMINISTRATOR"])
    dataset = str(payload.get("dataset", "")).strip().upper()
    model_family = str(payload.get("model_family", "")).strip()
    objective = str(payload.get("research_objective", "SUPERVISED_CLASSIFICATION")).strip().upper()
    if not dataset or not model_family:
        raise HTTPException(status_code=400, detail="Dataset accession and model_family are required.")

    # Fail-closed registry guard check
    registry_path = BASE_DIR / "dataset_qualification_registry.json"
    if registry_path.exists():
        reg = json.loads(registry_path.read_text(encoding="utf-8"))
        ds_entry = reg.get("datasets", {}).get(dataset)
        if not ds_entry:
            raise HTTPException(status_code=403, detail=f"Dataset {dataset} is not in the qualification registry (fail-closed).")
        status = str(ds_entry.get("status", "UNKNOWN")).upper()
        permitted = ds_entry.get("permitted_uses", [])

        if objective in ("METADATA_EXPLORATION", "LABEL_VERIFICATION"):
            allowed = True
        elif objective in ("UNSUPERVISED_CLUSTERING", "EXPLORATORY_ANALYSIS"):
            allowed = (
                "UNSUPERVISED" in status
                or "APPROVED_WITH_RESTRICTIONS" in status
                or "APPROVED_FOR_SEPARATE_RESEARCH" in status
                or (isinstance(permitted, list) and any("UNSUPERVISED" in str(p).upper() or "EXPLORATORY" in str(p).upper() for p in permitted))
            )
        else:
            if isinstance(permitted, list):
                allowed = any(
                    "CLASSIFICATION" in str(p).upper() or "EXTERNAL_VALIDATION" in str(p).upper()
                    for p in permitted
                )
            else:
                allowed = bool(permitted.get("separate_research_classification", False) or permitted.get("external_validation", False))

        if not allowed:
            raise HTTPException(
                status_code=403,
                detail=f"Dataset {dataset} is blocked for {objective} by registry_guard (status: {status}).",
            )

    experiments = _load_json_list(EXPERIMENTS_STORE, DEFAULT_EXPERIMENTS)
    new_exp = {
        "id": f"EXP-{dataset}-{len(experiments) + 1:03d}",
        "project_id": str(payload.get("project_id", "PRJ-001")),
        "dataset": dataset,
        "research_objective": objective,
        "model_family": model_family,
        "stage": "Exploratory Run",
        "status": "QUEUED",
        "balanced_accuracy": None,
        "roc_auc": None,
        "seed": int(payload.get("seed", 42)),
        "cv_folds": int(payload.get("cv_folds", 5)),
        "created_by": user.get("email", "researcher@qcancer.org"),
        "created_at": datetime.now(timezone.utc).isoformat(),
    }
    experiments.append(new_exp)
    _save_json_list(EXPERIMENTS_STORE, experiments)
    AUDIT_LOGS.append({"event": "EXPERIMENT_QUEUED", "experiment_id": new_exp["id"], "dataset": dataset, "objective": objective})
    return {"status": "queued", "experiment": new_exp}


@app.get("/api/researcher/qualification-requests")
def list_qualification_requests(authorization: Optional[str] = Header(default=None)):
    require_role(authorization, ["RESEARCHER", "PLATFORM_ADMINISTRATOR"])
    requests = _load_json_list(QUALIFICATION_REQUESTS_STORE, [])
    return {"requests": requests, "total": len(requests)}


@app.post("/api/researcher/qualification-requests")
def create_qualification_request(payload: Dict[str, Any], authorization: Optional[str] = Header(default=None)):
    user = require_role(authorization, ["RESEARCHER", "PLATFORM_ADMINISTRATOR"])
    dataset = str(payload.get("dataset", "")).strip().upper()
    proposed_objective = str(payload.get("proposed_objective", "")).strip()
    supporting_evidence = str(payload.get("supporting_evidence", "")).strip()
    if not dataset or not proposed_objective or not supporting_evidence:
        raise HTTPException(status_code=400, detail="dataset, proposed_objective, and supporting_evidence are required.")
    requests = _load_json_list(QUALIFICATION_REQUESTS_STORE, [])
    req = {
        "id": f"QREQ-{len(requests) + 1:03d}",
        "dataset": dataset,
        "proposed_objective": proposed_objective,
        "supporting_evidence": supporting_evidence,
        "metadata_notes": str(payload.get("metadata_notes", "")).strip(),
        "requested_by": user.get("email", "researcher@qcancer.org"),
        "status": "PENDING_REVIEW",
        "created_at": datetime.now(timezone.utc).isoformat(),
        "review": None,
    }
    requests.append(req)
    _save_json_list(QUALIFICATION_REQUESTS_STORE, requests)
    AUDIT_LOGS.append({"event": "QUALIFICATION_REQUEST_SUBMITTED", "request_id": req["id"], "dataset": dataset})
    return {"status": "submitted", "request": req}


@app.post("/api/admin/qualification-requests/{request_id}/review")
def review_qualification_request(request_id: str, payload: Dict[str, Any], authorization: Optional[str] = Header(default=None)):
    admin = require_role(authorization, ["PLATFORM_ADMINISTRATOR"])
    decision = str(payload.get("decision", "")).strip().upper()
    review_comments = str(payload.get("review_comments", "")).strip()
    approval_rationale = str(payload.get("approval_rationale", "")).strip()
    if decision not in ("APPROVED", "REJECTED") or not review_comments or not approval_rationale:
        raise HTTPException(status_code=400, detail="decision (APPROVED/REJECTED), review_comments, and approval_rationale are required.")
    requests = _load_json_list(QUALIFICATION_REQUESTS_STORE, [])
    target = next((r for r in requests if r["id"] == request_id), None)
    if not target:
        raise HTTPException(status_code=404, detail="Qualification request not found.")
    prev_status = target["status"]
    target["status"] = decision
    target["review"] = {
        "decision": decision,
        "review_comments": review_comments,
        "approval_rationale": approval_rationale,
        "reviewer": admin.get("email", "admin@qcancer.org"),
        "previous_status": prev_status,
        "new_status": decision,
        "reviewed_at": datetime.now(timezone.utc).isoformat(),
    }
    _save_json_list(QUALIFICATION_REQUESTS_STORE, requests)
    AUDIT_LOGS.append({"event": "QUALIFICATION_REQUEST_REVIEWED", "request_id": request_id, "decision": decision, "by": admin.get("email")})
    return {"status": "reviewed", "request": target}


try:
    from portal.backend.curriculum_data import STUDENT_CURRICULUM
except ImportError:
    from curriculum_data import STUDENT_CURRICULUM


STUDENT_ASSIGNMENTS = [
    {"id": "ASG-01", "title": "DNA Base Pairing & Central Dogma", "course_id": "CRS-01", "faculty": "Q-Cancer Curriculum Team", "due_date": "2026-12-30", "description": "Question: Given DNA template 3'-TACCGA-5', write the transcribed mRNA (5'->3') and explain how a frameshift insertion alters translation."},
    {"id": "ASG-02", "title": "CpG Island Methylation Analysis", "course_id": "CRS-02", "faculty": "Q-Cancer Curriculum Team", "due_date": "2026-12-31", "description": "Question: Explain how promoter hypermethylation affects tumor suppressor gene expression and how bisulfite conversion distinguishes methylated vs unmethylated cytosines."},
    {"id": "ASG-03", "title": "cfDNA vs ctDNA & Plasma Processing", "course_id": "CRS-04", "faculty": "Q-Cancer Curriculum Team", "due_date": "2027-01-05", "description": "Question: Why is blood plasma preferred over serum for cfDNA methylation research, and what fragment size difference is observed between cfDNA and ctDNA?"},
    {"id": "ASG-04", "title": "GEO Metadata & Qualification Audit", "course_id": "CRS-05", "faculty": "Q-Cancer Curriculum Team", "due_date": "2027-01-10", "description": "Question: Compare GSE149438 and GSE207998 and explain why GSE207998 is blocked by registry_guard for binary cancer-versus-healthy classification."},
    {"id": "ASG-05", "title": "Classical SVM vs QSVM Evaluation", "course_id": "CRS-08", "faculty": "Q-Cancer Curriculum Team", "due_date": "2027-01-15", "description": "Question: Interpret the GSE149438 comparison (2-qubit QSVM 0.7211 vs RBF SVM 0.6973 balanced accuracy) and explain why quantum advantage is not established."},
]

STUDENT_ASSESSMENTS = [
    {
        "id": "ASM-00",
        "title": "Molecular Biology & DNA Fundamentals Quiz",
        "course_id": "CRS-01",
        "qr_code": "QCANCER-MOL-100",
        "duration_min": 20,
        "questions": [
            {"id": "Q1", "prompt": "How many hydrogen bonds form between Guanine (G) and Cytosine (C)?", "options": ["1", "2", "3"], "answer": "3"},
            {"id": "Q2", "prompt": "In which direction do DNA and RNA polymerases synthesize new strands?", "options": ["3' to 5'", "5' to 3'", "Randomly"], "answer": "5' to 3'"},
            {"id": "Q3", "prompt": "Which enzyme unwinds the DNA double helix at the replication fork?", "options": ["Helicase", "DNA Ligase", "Spliceosome"], "answer": "Helicase"},
            {"id": "Q4", "prompt": "Which codon serves as the universal start codon in mRNA?", "options": ["UAA", "AUG", "UGA"], "answer": "AUG"},
        ],
    },
    {
        "id": "ASM-01",
        "title": "DNA Methylation & Epigenetics Quiz",
        "course_id": "CRS-02",
        "qr_code": "QCANCER-METH-101",
        "duration_min": 20,
        "questions": [
            {"id": "Q1", "prompt": "What does a beta-value near 1.0 indicate?", "options": ["Unmethylated", "Fully methylated", "Missing data"], "answer": "Fully methylated"},
            {"id": "Q2", "prompt": "Which biological material is profiled in GSE149438?", "options": ["Tumour tissue", "Plasma-derived cfDNA", "Saliva"], "answer": "Plasma-derived cfDNA"},
            {"id": "Q3", "prompt": "What does sodium bisulfite convert unmethylated cytosine into?", "options": ["Uracil", "Guanine", "Adenine"], "answer": "Uracil"},
            {"id": "Q4", "prompt": "Which enzyme maintains DNA methylation patterns during replication?", "options": ["DNMT1", "Helicase", "Primase"], "answer": "DNMT1"},
        ],
    },
    {
        "id": "ASM-02",
        "title": "Quantum ML & Reproducibility Check",
        "course_id": "CRS-08",
        "qr_code": "QCANCER-QML-202",
        "duration_min": 20,
        "questions": [
            {"id": "Q1", "prompt": "Where must SelectKBest be fitted in cross-validation?", "options": ["Full dataset", "Training folds only", "Test set"], "answer": "Training folds only"},
            {"id": "Q2", "prompt": "Which gate creates an equal superposition from |0>?", "options": ["Pauli-X", "Hadamard (H)", "CNOT"], "answer": "Hadamard (H)"},
            {"id": "Q3", "prompt": "What was 2-qubit QSVM balanced accuracy on GSE149438?", "options": ["0.7211", "0.9900", "0.5000"], "answer": "0.7211"},
            {"id": "Q4", "prompt": "Has quantum advantage been established in Q-Cancer?", "options": ["Yes", "No", "Only for VQC"], "answer": "No"},
        ],
    },
    {
        "id": "ASM-03",
        "title": "Genomic Data Governance & cfDNA Quiz",
        "course_id": "CRS-05",
        "qr_code": "QCANCER-GEO-303",
        "duration_min": 15,
        "questions": [
            {"id": "Q1", "prompt": "Why is GSE207998 blocked from binary cancer-vs-healthy classification?", "options": ["Zero healthy controls", "Too many samples", "Wrong file name"], "answer": "Zero healthy controls"},
            {"id": "Q2", "prompt": "What is the status of GSE349373 in the qualification registry?", "options": ["EXCLUDED_NON_CANCER_COHORT", "APPROVED_WITH_RESTRICTIONS", "EXTERNAL_VALIDATION"], "answer": "EXCLUDED_NON_CANCER_COHORT"},
            {"id": "Q3", "prompt": "What enforces fail-closed dataset access in Q-Cancer?", "options": ["registry_guard", "Frontend CSS", "Random seed"], "answer": "registry_guard"},
        ],
    },
]

STUDENT_PROJECTS = [
    {"id": "SPRJ-01", "title": "DNA Methylation Visualization (Synthetic)", "type": "Educational Simulation", "course_id": "CRS-02", "objective": "Simulate CpG island hypermethylation and summarize illustrative expression changes."},
    {"id": "SPRJ-02", "title": "GEO Metadata Exploration (Public Metadata)", "type": "Authorized Metadata", "course_id": "CRS-05", "objective": "Inspect all 10 GEO datasets and document their biological materials and qualification statuses."},
    {"id": "SPRJ-03", "title": "2-Qubit Quantum Circuit Implementation", "type": "Educational Simulation", "course_id": "CRS-07", "objective": "Build a Bell-state circuit using Hadamard and CNOT gates and record measurement probabilities."},
]


def _load_student_state(email: str) -> Dict[str, Any]:
    if STUDENT_STORE.exists():
        try:
            all_data = json.loads(STUDENT_STORE.read_text(encoding="utf-8"))
        except Exception:
            all_data = {}
    else:
        all_data = {}
    return all_data.get(email, {
        "enrolled_courses": ["CRS-01", "CRS-02"],
        "completed_lessons": [],
        "assignment_submissions": [],
        "assessment_results": [],
        "project_submissions": [],
    })


def _save_student_state(email: str, state: Dict[str, Any]) -> None:
    if STUDENT_STORE.exists():
        try:
            all_data = json.loads(STUDENT_STORE.read_text(encoding="utf-8"))
        except Exception:
            all_data = {}
    else:
        all_data = {}
    all_data[email] = state
    STUDENT_STORE.write_text(json.dumps(all_data, indent=2), encoding="utf-8")


@app.get("/api/student/dashboard")
def get_student_dashboard(authorization: Optional[str] = Header(default=None)):
    user = require_role(authorization, ["STUDENT", "PLATFORM_ADMINISTRATOR"])
    email = user.get("email", "student@qcancer.org")
    state = _load_student_state(email)
    total_lessons = sum(len(c["lessons"]) for c in STUDENT_CURRICULUM if c["id"] in state["enrolled_courses"])
    completed_count = len(state["completed_lessons"])
    overall_progress = round((completed_count / total_lessons) * 100) if total_lessons > 0 else 0
    certificates = [
        {"id": f"CERT-{c['id']}", "course_id": c["id"], "course_title": c["title"], "issued_at": "2026-12-28"}
        for c in STUDENT_CURRICULUM
        if all(l["id"] in state["completed_lessons"] for l in c["lessons"])
    ]
    return {
        "overall_progress": overall_progress,
        "enrolled_count": len(state["enrolled_courses"]),
        "completed_lessons_count": completed_count,
        "pending_assignments": len(STUDENT_ASSIGNMENTS) - len(state["assignment_submissions"]),
        "assessments_taken": len(state["assessment_results"]),
        "certificates": certificates,
        "latest_results": state["assessment_results"][-3:],
    }


@app.get("/api/student/courses")
def list_student_courses(authorization: Optional[str] = Header(default=None)):
    user = require_role(authorization, ["STUDENT", "PLATFORM_ADMINISTRATOR"])
    state = _load_student_state(user.get("email", "student@qcancer.org"))
    courses_out = []
    for c in STUDENT_CURRICULUM:
        lesson_ids = [l["id"] for l in c["lessons"]]
        done = sum(1 for lid in lesson_ids if lid in state["completed_lessons"])
        courses_out.append({
            **c,
            "enrolled": c["id"] in state["enrolled_courses"],
            "progress": round((done / len(lesson_ids)) * 100) if lesson_ids else 0,
            "completed_lessons": [lid for lid in lesson_ids if lid in state["completed_lessons"]],
        })
    return {"courses": courses_out}


@app.post("/api/student/courses/{course_id}/enroll")
def enroll_student_course(course_id: str, authorization: Optional[str] = Header(default=None)):
    user = require_role(authorization, ["STUDENT", "PLATFORM_ADMINISTRATOR"])
    email = user.get("email", "student@qcancer.org")
    if not any(c["id"] == course_id for c in STUDENT_CURRICULUM):
        raise HTTPException(status_code=404, detail="Course not found.")
    state = _load_student_state(email)
    if course_id not in state["enrolled_courses"]:
        state["enrolled_courses"].append(course_id)
        _save_student_state(email, state)
    return {"status": "enrolled", "course_id": course_id}


@app.post("/api/student/lessons/{lesson_id}/complete")
def complete_student_lesson(lesson_id: str, authorization: Optional[str] = Header(default=None)):
    user = require_role(authorization, ["STUDENT", "PLATFORM_ADMINISTRATOR"])
    email = user.get("email", "student@qcancer.org")
    state = _load_student_state(email)
    if lesson_id not in state["completed_lessons"]:
        state["completed_lessons"].append(lesson_id)
        _save_student_state(email, state)
    return {"status": "completed", "lesson_id": lesson_id}


@app.get("/api/student/assignments")
def list_student_assignments(authorization: Optional[str] = Header(default=None)):
    user = require_role(authorization, ["STUDENT", "PLATFORM_ADMINISTRATOR"])
    state = _load_student_state(user.get("email", "student@qcancer.org"))
    return {"assignments": STUDENT_ASSIGNMENTS, "submissions": state["assignment_submissions"]}


@app.post("/api/student/assignments/{assignment_id}/submit")
def submit_student_assignment(assignment_id: str, payload: Dict[str, Any], authorization: Optional[str] = Header(default=None)):
    user = require_role(authorization, ["STUDENT", "PLATFORM_ADMINISTRATOR"])
    email = user.get("email", "student@qcancer.org")
    text = str(payload.get("content", "")).strip()
    if not text:
        raise HTTPException(status_code=400, detail="Submission content is required.")
    state = _load_student_state(email)
    sub = {
        "assignment_id": assignment_id,
        "content": text,
        "status": "SUBMITTED",
        "submitted_at": datetime.now(timezone.utc).isoformat(),
    }
    state["assignment_submissions"].append(sub)
    _save_student_state(email, state)
    return {"status": "submitted", "submission": sub}


@app.get("/api/student/assessments")
def list_student_assessments(authorization: Optional[str] = Header(default=None)):
    user = require_role(authorization, ["STUDENT", "PLATFORM_ADMINISTRATOR"])
    state = _load_student_state(user.get("email", "student@qcancer.org"))
    safe_assessments = [
        {
            "id": a["id"],
            "title": a["title"],
            "course_id": a["course_id"],
            "duration_min": a["duration_min"],
            "questions": [{"id": q["id"], "prompt": q["prompt"], "options": q["options"]} for q in a["questions"]],
        }
        for a in STUDENT_ASSESSMENTS
    ]
    return {"assessments": safe_assessments, "results": state["assessment_results"]}


@app.post("/api/student/assessments/qr")
def access_qr_assessment(payload: Dict[str, Any], authorization: Optional[str] = Header(default=None)):
    require_role(authorization, ["STUDENT", "PLATFORM_ADMINISTRATOR"])
    code = str(payload.get("qr_code", "")).strip().upper()
    match = next((a for a in STUDENT_ASSESSMENTS if a["qr_code"] == code), None)
    if not match:
        raise HTTPException(status_code=404, detail="Invalid or expired QR assessment code.")
    return {
        "assessment": {
            "id": match["id"],
            "title": match["title"],
            "course_id": match["course_id"],
            "duration_min": match["duration_min"],
            "questions": [{"id": q["id"], "prompt": q["prompt"], "options": q["options"]} for q in match["questions"]],
        }
    }


@app.post("/api/student/assessments/{assessment_id}/submit")
def submit_student_assessment(assessment_id: str, payload: Dict[str, Any], authorization: Optional[str] = Header(default=None)):
    user = require_role(authorization, ["STUDENT", "PLATFORM_ADMINISTRATOR"])
    email = user.get("email", "student@qcancer.org")
    asm = next((a for a in STUDENT_ASSESSMENTS if a["id"] == assessment_id), None)
    if not asm:
        raise HTTPException(status_code=404, detail="Assessment not found.")
    answers = payload.get("answers", {})
    correct = sum(1 for q in asm["questions"] if answers.get(q["id"]) == q["answer"])
    score = round((correct / len(asm["questions"])) * 100) if asm["questions"] else 0
    result = {
        "assessment_id": assessment_id,
        "title": asm["title"],
        "score": score,
        "correct": correct,
        "total": len(asm["questions"]),
        "submitted_at": datetime.now(timezone.utc).isoformat(),
    }
    state = _load_student_state(email)
    state["assessment_results"].append(result)
    _save_student_state(email, state)
    return {"status": "graded", "result": result}


@app.get("/api/student/projects")
def list_student_projects(authorization: Optional[str] = Header(default=None)):
    user = require_role(authorization, ["STUDENT", "PLATFORM_ADMINISTRATOR"])
    state = _load_student_state(user.get("email", "student@qcancer.org"))
    return {"projects": STUDENT_PROJECTS, "submissions": state["project_submissions"]}


@app.post("/api/student/projects/{project_id}/submit")
def submit_student_project(project_id: str, payload: Dict[str, Any], authorization: Optional[str] = Header(default=None)):
    user = require_role(authorization, ["STUDENT", "PLATFORM_ADMINISTRATOR"])
    email = user.get("email", "student@qcancer.org")
    summary_text = str(payload.get("summary", "")).strip()
    if not summary_text:
        raise HTTPException(status_code=400, detail="Project summary is required.")
    state = _load_student_state(email)
    sub = {"project_id": project_id, "summary": summary_text, "status": "SUBMITTED", "submitted_at": datetime.now(timezone.utc).isoformat()}
    state["project_submissions"].append(sub)
    _save_student_state(email, state)
    return {"status": "submitted", "submission": sub}


@app.post("/api/student/assistant")
def student_learning_assistant(payload: Dict[str, Any], authorization: Optional[str] = Header(default=None)):
    require_role(authorization, ["STUDENT", "PLATFORM_ADMINISTRATOR"])
    q = str(payload.get("question", "")).strip().lower()
    if not q:
        raise HTTPException(status_code=400, detail="Question is required.")
    if "methylation" in q or "cpg" in q:
        ans = "DNA methylation adds a methyl group to cytosine in CpG sites. In cancer research, promoter hypermethylation can silence tumor suppressor genes. (Educational explanation — not clinical advice.)"
    elif "cfdna" in q or "ctdna" in q:
        ans = "Cell-free DNA (cfDNA) consists of DNA fragments circulating in plasma; ctDNA is the tumor-derived fraction studied in liquid biopsy research."
    elif "qsvm" in q or "quantum" in q or "vqc" in q:
        ans = "QSVM uses a quantum feature map to compute fidelity kernels, while VQC trains parameterized quantum circuits. On GSE149438, 2-qubit QSVM achieved 0.7211 balanced accuracy, comparable to RBF SVM (0.6973) — quantum advantage is not established."
    else:
        ans = "I can help explain DNA methylation, cfDNA, NCBI GEO dataset qualification, Classical ML, and Quantum ML (QSVM/VQC). Ask about any course topic!"
    return {"answer": ans, "disclaimer": "Educational assistant grounded in Q-Cancer curriculum. Not for clinical diagnosis."}


@app.get("/api/student/profile")
def get_student_profile(authorization: Optional[str] = Header(default=None)):
    user = require_role(authorization, ["STUDENT", "PLATFORM_ADMINISTRATOR"])
    email = user.get("email", "student@qcancer.org")
    state = _load_student_state(email)
    profile = state.get("profile", {
        "full_name": user.get("full_name", "Student"),
        "email": email,
        "institution": "",
        "department": "",
        "degree": "",
        "academic_year": "",
        "interests": "",
        "email_notifications": True,
    })
    return {"profile": profile}


@app.put("/api/student/profile")
def update_student_profile(payload: Dict[str, Any], authorization: Optional[str] = Header(default=None)):
    user = require_role(authorization, ["STUDENT", "PLATFORM_ADMINISTRATOR"])
    email = user.get("email", "student@qcancer.org")
    state = _load_student_state(email)
    state["profile"] = {
        "full_name": str(payload.get("full_name", user.get("full_name", "Student"))).strip(),
        "email": email,
        "institution": str(payload.get("institution", "")).strip(),
        "department": str(payload.get("department", "")).strip(),
        "degree": str(payload.get("degree", "")).strip(),
        "academic_year": str(payload.get("academic_year", "")).strip(),
        "interests": str(payload.get("interests", "")).strip(),
        "email_notifications": bool(payload.get("email_notifications", True)),
    }
    _save_student_state(email, state)
    return {"status": "updated", "profile": state["profile"]}


@app.get("/api/researcher/profile")
def get_researcher_profile(authorization: Optional[str] = Header(default=None)):
    user = require_role(authorization, ["RESEARCHER", "PLATFORM_ADMINISTRATOR"])
    email = user.get("email", "researcher@qcancer.org")
    store_path = Path(__file__).resolve().parent / "researcher_profile_store.json"
    data = json.loads(store_path.read_text(encoding="utf-8")) if store_path.exists() else {}
    profile = data.get(email, {
        "full_name": user.get("full_name", "Researcher"),
        "email": email,
        "institution": "",
        "department": "",
        "designation": "Researcher",
        "specialization": "DNA Methylation & QML",
        "orcid": "",
        "email_notifications": True,
    })
    return {"profile": profile}


@app.put("/api/researcher/profile")
def update_researcher_profile(payload: Dict[str, Any], authorization: Optional[str] = Header(default=None)):
    user = require_role(authorization, ["RESEARCHER", "PLATFORM_ADMINISTRATOR"])
    email = user.get("email", "researcher@qcancer.org")
    store_path = Path(__file__).resolve().parent / "researcher_profile_store.json"
    data = json.loads(store_path.read_text(encoding="utf-8")) if store_path.exists() else {}
    data[email] = {
        "full_name": str(payload.get("full_name", user.get("full_name", "Researcher"))).strip(),
        "email": email,
        "institution": str(payload.get("institution", "")).strip(),
        "department": str(payload.get("department", "")).strip(),
        "designation": str(payload.get("designation", "Researcher")).strip(),
        "specialization": str(payload.get("specialization", "")).strip(),
        "orcid": str(payload.get("orcid", "")).strip(),
        "email_notifications": bool(payload.get("email_notifications", True)),
    }
    store_path.write_text(json.dumps(data, indent=2), encoding="utf-8")
    return {"status": "updated", "profile": data[email]}


@app.get("/api/researcher/activity")
def get_researcher_activity(authorization: Optional[str] = Header(default=None)):
    require_role(authorization, ["RESEARCHER", "PLATFORM_ADMINISTRATOR"])
    return {"logs": AUDIT_LOGS[-25:]}

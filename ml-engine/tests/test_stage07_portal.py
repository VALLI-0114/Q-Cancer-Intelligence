"""Unit & API tests for Stage 07/10+ Role-Based Q-Cancer Research Portal."""

import sys
from pathlib import Path
from fastapi.testclient import TestClient

PORTAL_DIR = Path(__file__).resolve().parent.parent.parent / "portal" / "backend"
sys.path.insert(0, str(PORTAL_DIR))
from app import app  # noqa: E402

client = TestClient(app)


def test_role_based_registration_approval_and_rbac():
    # 1. Public endpoints
    assert client.get("/api/health").status_code == 200
    assert client.get("/api/public/awareness").status_code == 200

    # 2. Student self-registration -> immediate ACTIVE + access to student courses, blocked from admin
    s_reg = client.post("/api/auth/register/student", json={
        "full_name": "Test Student", "email": "stu@uni.edu", "password": "pw",
        "university": "Uni", "department": "Bio", "degree": "MSc",
    })
    assert s_reg.status_code == 200 and s_reg.json()["status"] == "ACTIVE"
    s_tok = client.post("/api/auth/login", json={"email": "stu@uni.edu", "password": "pw"}).json()["access_token"]
    assert client.get("/api/student/courses", headers={"Authorization": f"Bearer {s_tok}"}).status_code == 200
    assert client.get("/api/admin/audit-log", headers={"Authorization": f"Bearer {s_tok}"}).status_code == 403

    # 3. Researcher self-registration -> PENDING_APPROVAL until admin approves
    r_reg = client.post("/api/auth/register/researcher", json={
        "full_name": "Dr. Res", "email": "res@inst.edu", "password": "pw",
        "institution": "Inst", "department": "Genomics", "designation": "PI",
    })
    assert r_reg.status_code == 200 and r_reg.json()["status"] == "PENDING_APPROVAL"
    assert client.post("/api/auth/login", json={"email": "res@inst.edu", "password": "pw"}).status_code == 403

    # 4. Admin login & approval
    a_tok = client.post("/api/auth/login", json={"email": "admin@qcancer.org", "password": "AdminPass!2026"}).json()["access_token"]
    assert client.post("/api/admin/users/res@inst.edu/approve", headers={"Authorization": f"Bearer {a_tok}"}).status_code == 200
    assert client.post("/api/auth/login", json={"email": "res@inst.edu", "password": "pw"}).status_code == 200


def test_researcher_projects_and_experiments_registry_guard():
    login = client.post("/api/auth/login", json={"email": "admin@qcancer.org", "password": "AdminPass!2026"})
    assert login.status_code == 200
    headers = {"Authorization": f"Bearer {login.json()['access_token']}"}

    # List projects & create a project
    assert client.get("/api/researcher/projects", headers=headers).status_code == 200
    p_res = client.post("/api/researcher/projects", json={"title": "Test Project", "datasets": ["GSE149438"]}, headers=headers)
    assert p_res.status_code == 200
    assert p_res.json()["project"]["title"] == "Test Project"

    # Allowed dataset GSE149438 should queue
    ok_exp = client.post("/api/researcher/experiments", json={"dataset": "GSE149438", "model_family": "RBF SVM"}, headers=headers)
    assert ok_exp.status_code == 200

    # Blocked dataset GSE207998 (no healthy controls) must be rejected fail-closed for supervised classification
    blocked_exp = client.post("/api/researcher/experiments", json={"dataset": "GSE207998", "research_objective": "SUPERVISED_CLASSIFICATION", "model_family": "RBF SVM"}, headers=headers)
    assert blocked_exp.status_code == 403

    # GSE207998 IS permitted for UNSUPERVISED_CLUSTERING
    unsup_exp = client.post("/api/researcher/experiments", json={"dataset": "GSE207998", "research_objective": "UNSUPERVISED_CLUSTERING", "model_family": "PCA + K-Means Clustering"}, headers=headers)
    assert unsup_exp.status_code == 200

    # Qualification request & admin review workflow
    q_res = client.post("/api/researcher/qualification-requests", json={"dataset": "GSE122126", "proposed_objective": "SUPERVISED_CLASSIFICATION", "supporting_evidence": "PMID 12345"}, headers=headers)
    assert q_res.status_code == 200
    req_id = q_res.json()["request"]["id"]
    rev_res = client.post(f"/api/admin/qualification-requests/{req_id}/review", json={"decision": "REJECTED", "review_comments": "Insufficient GSM evidence", "approval_rationale": "Fail-closed policy"}, headers=headers)
    assert rev_res.status_code == 200
    assert rev_res.json()["request"]["status"] == "REJECTED"

    # Activity log endpoint
    assert client.get("/api/researcher/activity", headers=headers).status_code == 200

    # Challenge Alignment & Cost Feasibility
    ca = client.get("/api/researcher/challenge-alignment", headers=headers)
    assert ca.status_code == 200 and len(ca.json()["workstreams"]) == 7
    cf = client.post("/api/researcher/cost-feasibility", json={"n_samples": 100, "collection_cost": 10, "extraction_cost": 20, "assay_cost": 100, "compute_cost": 5}, headers=headers)
    assert cf.status_code == 200 and cf.json()["cost_per_sample"] == 135.0

    # Research Validation Engine
    ve = client.get("/api/researcher/validation-engine", headers=headers)
    assert ve.status_code == 200 and len(ve.json()["pillars"]) == 6
    ver = client.get("/api/researcher/validation-engine/report", headers=headers)
    assert ver.status_code == 200 and ver.json()["classical_vs_quantum"]["qsvm_2q_bal_acc"] == 0.7211

    # Reproducibility & Orchestration (registry_guard enforced)
    assert client.get("/api/researcher/reproducibility/manifests", headers=headers).status_code == 200
    assert client.post("/api/researcher/reproducibility/orchestrate", json={"dataset": "GSE207998", "objective": "SUPERVISED_CLASSIFICATION"}, headers=headers).status_code == 403
    orch_ok = client.post("/api/researcher/reproducibility/orchestrate", json={"dataset": "GSE149438", "objective": "SUPERVISED_CLASSIFICATION", "model": "RBF SVM", "seed": 42}, headers=headers)
    assert orch_ok.status_code == 200 and orch_ok.json()["manifest"]["immutable"] is True
    assert orch_ok.json()["fold_evidence"]["fold_evidence_status"] == "PENDING_REAL_EXECUTION"

    # Statistical comparison endpoint
    stat = client.get("/api/researcher/statistical-comparison", headers=headers)
    assert stat.status_code == 200 and stat.json()["quantum_advantage_established"] is False

    # Research Sample Detection Runner (template, valid CSV, missing features, cleanup)
    tmpl = client.get("/api/researcher/detection/template", headers=headers)
    assert tmpl.status_code == 200 and tmpl.json()["feature_count"] == 115
    up = client.post("/api/researcher/detection/upload", json={"filename": "test.csv", "csv_text": tmpl.json()["csv_content"]}, headers=headers)
    assert up.status_code == 200
    aid = up.json()["analysis_id"]
    val = client.post("/api/researcher/detection/validate", json={"analysis_id": aid}, headers=headers)
    assert val.status_code == 200 and val.json()["validation"]["state"] == "VALID"
    assert client.post("/api/researcher/detection/preprocess", json={"analysis_id": aid}, headers=headers).status_code == 200
    run_res = client.post("/api/researcher/detection/run", json={"analysis_id": aid}, headers=headers)
    assert run_res.status_code == 200 and run_res.json()["results"]["rbf_svm"]["status"] == "COMPLETED"
    assert run_res.json()["results"]["qsvm_2q"]["status"] == "COMPLETED"
    assert client.delete(f"/api/researcher/detection/{aid}", headers=headers).status_code == 200

    # Automated 1-click detection pipeline
    auto = client.post("/api/researcher/detection/auto-run", json={"filename": "auto.csv", "csv_text": tmpl.json()["csv_content"]}, headers=headers)
    assert auto.status_code == 200 and auto.json()["validation"]["state"] == "VALID"

    # Invalid CSV (missing features)
    bad_up = client.post("/api/researcher/detection/upload", json={"filename": "bad.csv", "csv_text": "sample_id,bin_001\nS1,0.5\n"}, headers=headers)
    bad_val = client.post("/api/researcher/detection/validate", json={"analysis_id": bad_up.json()["analysis_id"]}, headers=headers)
    assert bad_val.json()["validation"]["state"] == "INCOMPATIBLE"


def test_security_rbac_and_concurrency():
    # Unauthenticated access blocked
    assert client.get("/api/researcher/validation-engine").status_code in (401, 403)
    assert client.get("/api/admin/users").status_code in (401, 403)

    # Concurrent read requests under load
    from concurrent.futures import ThreadPoolExecutor
    login = client.post("/api/auth/login", json={"email": "admin@qcancer.org", "password": "AdminPass!2026"})
    headers = {"Authorization": f"Bearer {login.json()['access_token']}"}
    with ThreadPoolExecutor(max_workers=6) as pool:
        results = list(pool.map(lambda _: client.get("/api/researcher/statistical-comparison", headers=headers).status_code, range(12)))
    assert all(code == 200 for code in results)


def test_student_learning_ecosystem_end_to_end():
    login = client.post("/api/auth/login", json={"email": "admin@qcancer.org", "password": "AdminPass!2026"})
    assert login.status_code == 200
    headers = {"Authorization": f"Bearer {login.json()['access_token']}"}

    # Dashboard & 10 courses (each with 8 chapters / 24 lessons = 240 total)
    assert client.get("/api/student/dashboard", headers=headers).status_code == 200
    courses = client.get("/api/student/courses", headers=headers)
    assert courses.status_code == 200 and len(courses.json()["courses"]) == 10
    total_lessons = sum(len(c["lessons"]) for c in courses.json()["courses"])
    assert total_lessons == 240

    # Enroll & complete lesson
    assert client.post("/api/student/courses/CRS-03/enroll", headers=headers).status_code == 200
    assert client.post("/api/student/lessons/L-03-1/complete", headers=headers).status_code == 200

    # QR assessment access & auto-grading
    qr = client.post("/api/student/assessments/qr", json={"qr_code": "QCANCER-METH-101"}, headers=headers)
    assert qr.status_code == 200
    asm_id = qr.json()["assessment"]["id"]
    sub = client.post(f"/api/student/assessments/{asm_id}/submit", json={"answers": {"Q1": "Fully methylated", "Q2": "Plasma-derived cfDNA", "Q3": "Uracil", "Q4": "DNMT1"}}, headers=headers)
    assert sub.status_code == 200 and sub.json()["result"]["score"] == 100

    # Editable Student Profile & Settings
    prof = client.put("/api/student/profile", json={"full_name": "Updated Student", "institution": "Q-Cancer Univ", "email_notifications": True}, headers=headers)
    assert prof.status_code == 200 and prof.json()["profile"]["institution"] == "Q-Cancer Univ"

    # AI Learning Assistant
    ai = client.post("/api/student/assistant", json={"question": "What is DNA methylation?"}, headers=headers)
    assert ai.status_code == 200 and "CpG" in ai.json()["answer"]

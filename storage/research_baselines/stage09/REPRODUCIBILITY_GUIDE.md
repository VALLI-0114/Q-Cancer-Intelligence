# Q-Cancer Intelligence — Reproducibility Guide

- **Python:** `3.10.9` | **Qiskit:** `2.5.2` (Statevector simulator) | **Random Seed:** `42` (robustness seeds `7`, `99`)
- **Run All Tests:** `cd q-cancer-intelligence/ml-engine && python -m pytest tests -v` (`56/56` passing)
- **Launch Research Portal:** `uvicorn portal.backend.app:app --reload` (from `q-cancer-intelligence/`)

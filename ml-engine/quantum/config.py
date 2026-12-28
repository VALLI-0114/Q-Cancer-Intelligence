"""Configuration for Stage 04 Exploratory QSVM Benchmarks."""

from dataclasses import dataclass, field
from typing import List


@dataclass
class QuantumExperimentConfig:
    """Reproducible configuration for Stage 04 QSVM experiments."""

    seed: int = 42
    n_splits: int = 5
    qubit_counts: List[int] = field(default_factory=lambda: [2, 4, 6, 8])
    reduction_methods: List[str] = field(default_factory=lambda: ["pca", "selectkbest"])
    circuit_types: List[str] = field(default_factory=lambda: ["basic_angle", "entangling_angle"])
    svm_c: float = 1.0
    backend_name: str = "qiskit.quantum_info.Statevector (exact noiseless simulator)"

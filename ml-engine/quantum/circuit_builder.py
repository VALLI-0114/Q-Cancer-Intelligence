"""Circuit builder and resource metadata extractor."""

from typing import Any, Dict
from qiskit import QuantumCircuit
from .feature_encoding import build_angle_encoding_circuit


def get_circuit_and_resources(n_qubits: int, circuit_type: str = "basic_angle") -> Dict[str, Any]:
    """Build circuit and return its resource profile."""
    entangling = circuit_type == "entangling_angle"
    qc: QuantumCircuit = build_angle_encoding_circuit(n_qubits, entangling=entangling)
    return {
        "circuit": qc,
        "n_qubits": n_qubits,
        "circuit_type": circuit_type,
        "depth": qc.depth(),
        "num_parameters": qc.num_parameters,
        "gate_counts": dict(qc.count_ops()),
        "entanglement": "linear" if entangling and n_qubits > 1 else "none",
    }

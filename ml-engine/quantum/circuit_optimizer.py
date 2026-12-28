"""Quantum circuit optimization and gate/depth resource comparison."""

from typing import Any, Dict, List
from qiskit import QuantumCircuit, transpile
from qiskit.circuit import ParameterVector


def compare_circuit_optimizations(n_qubits: int = 4) -> List[Dict[str, Any]]:
    """Compare basic, linear-entangling, ring-entangling, and level-3 transpiled circuits."""
    configs = []
    for name, ent in (("basic_angle", "none"), ("entangling_linear", "linear"), ("entangling_ring", "ring")):
        p = ParameterVector("x", n_qubits)
        qc = QuantumCircuit(n_qubits)
        for i in range(n_qubits):
            qc.ry(p[i], i)
        if ent in ("linear", "ring") and n_qubits > 1:
            for i in range(n_qubits - 1):
                qc.cx(i, i + 1)
            if ent == "ring" and n_qubits > 2:
                qc.cx(n_qubits - 1, 0)
            for i in range(n_qubits):
                qc.rz(p[i], i)
        opt_qc = transpile(qc, optimization_level=3)
        ops = dict(opt_qc.count_ops())
        configs.append({
            "circuit_name": name,
            "n_qubits": n_qubits,
            "depth": opt_qc.depth(),
            "total_gates": sum(ops.values()),
            "two_qubit_gates": ops.get("cx", 0),
            "num_parameters": opt_qc.num_parameters,
        })
    return configs

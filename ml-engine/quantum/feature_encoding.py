"""Quantum feature encoding circuits (basic angle & entangling angle)."""

from qiskit import QuantumCircuit
from qiskit.circuit import ParameterVector


def build_angle_encoding_circuit(n_qubits: int, entangling: bool = False) -> QuantumCircuit:
    """Create a parameterized angle-encoding QuantumCircuit with optional linear CX entanglement."""
    params = ParameterVector("x", n_qubits)
    qc = QuantumCircuit(n_qubits)
    for i in range(n_qubits):
        qc.ry(params[i], i)
    if entangling and n_qubits > 1:
        for i in range(n_qubits - 1):
            qc.cx(i, i + 1)
        for i in range(n_qubits):
            qc.rz(params[i], i)
    return qc

"""Real quantum hardware feasibility assessment (simulation vs hardware)."""

from typing import Any, Dict


def generate_hardware_feasibility_report() -> Dict[str, Any]:
    """Produce a simulation-based hardware feasibility assessment."""
    return {
        "real_hardware_executed": False,
        "simulation_backend": "qiskit.quantum_info.Statevector (noiseless) + Kraus noise model",
        "feasible_qubits": "2 to 8 qubits (compatible with current NISQ devices)",
        "kernel_evaluations_per_fold": {
            "GSE148663_N32": "325 train-train + 150 val-train = ~475 fidelity circuits/fold",
            "GSE214344_N12": "45 train-train + 27 val-train = ~72 fidelity circuits/fold",
        },
        "bottlenecks": [
            "O(N^2) circuit executions for fidelity kernel scales poorly for larger cohorts.",
            "Two-qubit CX gate errors and readout noise degrade kernel off-diagonal contrast.",
        ],
    }

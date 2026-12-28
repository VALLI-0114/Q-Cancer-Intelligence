"""Quantum environment validation and dependency reporting."""

import platform
import sys
from typing import Any, Dict
import numpy as np
import qiskit
import scipy
import sklearn


def validate_quantum_environment() -> Dict[str, Any]:
    """Check installed Qiskit & scientific stack versions and simulator availability."""
    from qiskit.quantum_info import Statevector

    sv_ok = Statevector is not None
    return {
        "python_version": sys.version.split()[0],
        "os": platform.platform(),
        "qiskit_version": qiskit.__version__,
        "numpy_version": np.__version__,
        "scipy_version": scipy.__version__,
        "scikit_learn_version": sklearn.__version__,
        "statevector_simulator_available": sv_ok,
        "supported_operations": ["RX", "RY", "RZ", "CX", "Statevector_fidelity"],
        "real_quantum_hardware_used": False,
        "reproducibility_seed": 42,
    }

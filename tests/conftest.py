
from pathlib import Path
import importlib.util
import sys

import matplotlib
import pytest


matplotlib.use("Agg")

PROJECT = Path(__file__).resolve().parents[1]
ANALYSIS = PROJECT / "analysis"


def load_module(filename, module_name):
    """Load an existing scientific phase without running main()."""

    path = ANALYSIS / filename

    if not path.is_file():
        raise FileNotFoundError(path)

    spec = importlib.util.spec_from_file_location(
        module_name,
        path,
    )

    module = importlib.util.module_from_spec(spec)

    sys.modules[module_name] = module

    spec.loader.exec_module(module)

    return module


@pytest.fixture(scope="session")
def project_root():
    return PROJECT


@pytest.fixture(scope="session")
def radial():
    return load_module(
        "03_permeability_radial_benchmark.py",
        "geothermal_phase03",
    )


@pytest.fixture(scope="session")
def solver():
    return load_module(
        "04_finite_volume_radial_solver.py",
        "geothermal_phase04",
    )


@pytest.fixture(scope="session")
def thermal():
    return load_module(
        "07_geothermal_thermal_performance.py",
        "geothermal_phase07",
    )


@pytest.fixture(scope="session")
def economic():
    return load_module(
        "08_techno_economic_assessment.py",
        "geothermal_phase08",
    )


@pytest.fixture(scope="session")
def uncertainty():
    return load_module(
        "09_global_sensitivity_uncertainty.py",
        "geothermal_phase09",
    )

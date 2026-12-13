"""Canonical modules (core.*, policy.*) must not import deprecated modules.

Run in a subprocess so that modules already imported by other tests do not hide the warning.
"""

import subprocess
import sys

CANONICAL_MODULES = [
    "openfisca_survey_manager.core.dataset",
    "openfisca_survey_manager.core.input_data",
    "openfisca_survey_manager.core.survey",
    "openfisca_survey_manager.core.table",
    "openfisca_survey_manager.policy.aggregates",
    "openfisca_survey_manager.policy.calibration",
    "openfisca_survey_manager.policy.calmar",
    "openfisca_survey_manager.policy.coicop",
    "openfisca_survey_manager.policy.legislation_asof",
    "openfisca_survey_manager.policy.matching",
    "openfisca_survey_manager.policy.simulation_builder",
    "openfisca_survey_manager.policy.simulations",
    "openfisca_survey_manager.policy.statshelpers",
    "openfisca_survey_manager.policy.variables",
]


def test_canonical_modules_import_without_deprecation_warning():
    code = "\n".join(
        [
            "import warnings",
            "warnings.filterwarnings('error', message='.*openfisca_survey_manager', category=DeprecationWarning)",
        ]
        + [f"import {module}" for module in CANONICAL_MODULES]
    )
    result = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True)
    assert result.returncode == 0, result.stderr[-2000:]


def test_utils_load_table_is_core_dataset_load_table():
    import warnings

    from openfisca_survey_manager.core.dataset import load_table

    with warnings.catch_warnings():
        warnings.simplefilter("ignore", DeprecationWarning)
        from openfisca_survey_manager.utils import load_table as legacy_load_table

    assert legacy_load_table is load_table

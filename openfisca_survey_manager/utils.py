"""Deprecated utilities: re-exports from policy.legislation_asof and core.dataset (load_table)."""

import logging
import warnings

from openfisca_survey_manager.core.dataset import (  # noqa: F401 (SurveyCollection: backward compatibility)
    SurveyCollection,
    load_table,
)
from openfisca_survey_manager.policy.legislation_asof import (
    asof,
    do_nothing,
    inflate_parameter_leaf,
    inflate_parameters,
    parameters_asof,
    variables_asof,
)

log = logging.getLogger(__name__)

warnings.warn(
    "openfisca_survey_manager.utils is deprecated for legislation helpers and will be removed in a future "
    "version. Prefer: from openfisca_survey_manager.policy.legislation_asof import ...",
    DeprecationWarning,
    stacklevel=2,
)

__all__ = [
    "asof",
    "do_nothing",
    "inflate_parameter_leaf",
    "inflate_parameters",
    "load_table",
    "parameters_asof",
    "variables_asof",
]

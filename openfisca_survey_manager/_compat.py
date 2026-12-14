"""Compatibility machinery of OpenFisca-Survey-Manager 7.0.

OpenFisca-Survey-Manager 7.0 contains no implementation: its code moved to
OpenFisca-Data-Manager (``openfisca_data_manager``) and OpenFisca-Policy (``openfisca_policy``).
Every module path that existed in 6.7.1 is kept as a thin *forwarding module*:

- the module object is a real module (so it can be imported, carry its own ``__name__`` and emit a
  ``DeprecationWarning`` naming the exact replacement import);
- attribute *reads* are resolved lazily on the new module (PEP 562 ``__getattr__``), so
  ``old.X is new.X`` and later changes made on the new module are visible through the old path;
- attribute *writes and deletions* of forwarded names are applied to the new module, so
  ``monkeypatch.setattr("openfisca_survey_manager.paths.default_config_files_directory", ...)`` or
  ``mock.patch("openfisca_survey_manager.policy.simulations.some_function")`` patch the code that
  really runs.

Warnings: leaf modules warn once when imported; packages (``core``, ``policy``, ...) and the package
root warn when a forwarded name is read, so that importing ``openfisca_survey_manager.core.survey``
does not also warn for its parent packages.

The mapping below is the single source of truth of the shim.
"""

from __future__ import annotations

import importlib
import pkgutil
import sys
import types
import warnings
from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional

MIGRATION_URL = "https://github.com/openfisca/openfisca-policy/blob/main/docs/migrate-from-survey-manager.md"
PACKAGE = "openfisca_survey_manager"
DM = "openfisca_data_manager"
POL = "openfisca_policy"

# Value of 6.7.1 ``configuration.paths.openfisca_survey_manager_location``: the directory that contains the
# ``openfisca_survey_manager`` package (site-packages or the repository root).
SURVEY_MANAGER_LOCATION = Path(__file__).resolve().parent.parent


@dataclass(frozen=True)
class Spec:
    """Forwarding rule of one 6.7.1 module.

    target: new module whose public names are all forwarded (``None``: only ``symbols``).
    symbols: explicit ``name -> "module:attribute"`` forwards (checked before ``target``).
    all: ``__all__`` of 6.7.1 when it was a literal list (``None``: computed from the target).
    hints: ``name -> (replacement import, note)`` for names whose new name or value differs.
    replacement: replacement shown in the module-level warning (default: computed).
    """

    target: Optional[str]
    symbols: dict = field(default_factory=dict)
    all: Optional[tuple] = None
    hints: dict = field(default_factory=dict)
    replacement: Optional[str] = None


_LEGISLATION = (
    "asof",
    "do_nothing",
    "inflate_parameter_leaf",
    "inflate_parameters",
    "parameters_asof",
    "variables_asof",
)
_PATHS = (
    "config_ini",
    "default_config_files_directory",
    "is_in_ci",
    "openfisca_survey_manager_location",
    "private_run_with_data",
    "test_config_files_directory",
)
_LOCATION = {"openfisca_survey_manager_location": f"{PACKAGE}._compat:SURVEY_MANAGER_LOCATION"}
_LOCATION_HINT = {
    "openfisca_survey_manager_location": (
        "from openfisca_data_manager.config.paths import openfisca_data_manager_location",
        "it locates the openfisca_data_manager package, not openfisca_survey_manager",
    )
}
_WEIGHTS = {
    "Calibration": f"{POL}.calibration:Calibration",
    "calmar": f"{POL}.calmar:calmar",
    "check_calmar": f"{POL}.calmar:check_calmar",
}
_SIMULATIONS_ALL = (
    "SecretViolationError",
    "Simulation",
    "adaptative_calculate_variable",
    "assert_variables_in_same_entity",
    "compute_aggregate",
    "compute_pivot_table",
    "compute_quantiles",
    "compute_winners_losers",
    "create_data_frame_by_entity",
    "get_words",
    "inflate",
    "init_entity_data",
    "init_simulation",
    "init_variable_in_entity",
    "new_from_tax_benefit_system",
    "print_memory_usage",
    "set_weight_variable_by_entity",
    "summarize_variable",
)

SPECS = {
    # Package root (6.7.1 exported the exceptions; <= 5.x also exported the configuration globals).
    "": Spec(
        DM,
        symbols={name: f"{DM}.config.paths:{name}" for name in _PATHS if name != "openfisca_survey_manager_location"},
        all=("SurveyConfigError", "SurveyIOError", "SurveyManagerError"),
    ),
    # --- data side -------------------------------------------------------------------------------
    "config": Spec(f"{DM}.config.models", all=("Config",)),
    "config_files_templates": Spec(f"{DM}.config_files_templates"),
    "configuration": Spec(f"{DM}.config", symbols=dict(_LOCATION), all=("Config",) + _PATHS, hints=_LOCATION_HINT),
    "configuration.models": Spec(f"{DM}.config.models"),
    "configuration.paths": Spec(f"{DM}.config.paths", symbols=dict(_LOCATION), hints=_LOCATION_HINT),
    "paths": Spec(f"{DM}.config.paths", symbols=dict(_LOCATION), all=_PATHS, hints=_LOCATION_HINT),
    "core": Spec(f"{DM}.core", all=("NoMoreDataError", "Survey", "SurveyCollection", "Table")),
    "core.dataset": Spec(f"{DM}.core.dataset"),
    "core.input_data": Spec(f"{DM}.core.input_data"),
    "core.survey": Spec(f"{DM}.core.survey"),
    "core.table": Spec(f"{DM}.core.table"),
    "exceptions": Spec(f"{DM}.exceptions"),
    "google_colab": Spec(
        None,
        symbols={
            "config_files_directory": f"{DM}.config.paths:default_config_files_directory",
            "configparser": "configparser:",
            "logging": "logging:",
            "Path": "pathlib:Path",
        },
        replacement=(
            "no replacement in the new packages: write raw_data.ini yourself in "
            "`openfisca_data_manager.config.paths.default_config_files_directory`"
        ),
    ),
    # Path of OpenFisca-Survey-Manager <= 5.x, kept for old builders (set_table_in_survey only).
    "input_dataframe_generator": Spec(
        None,
        symbols={"set_table_in_survey": f"{DM}.core.input_data:set_table_in_survey"},
        all=("set_table_in_survey",),
    ),
    "io": Spec(f"{DM}.io", all=("read_sas", "read_spss", "read_dbf")),
    "io.hdf": Spec(f"{DM}.io.hdf"),
    "io.readers": Spec(f"{DM}.io.readers"),
    "io.writers": Spec(f"{DM}.io.writers", all=("write_table_to_hdf5", "write_table_to_parquet")),
    "processing": Spec(
        f"{DM}.processing",
        symbols=dict(_WEIGHTS),
        all=("Calibration", "calmar", "check_calmar", "clean_data_frame", "harmonize_data_frame_columns"),
    ),
    "processing.cleaning": Spec(f"{DM}.processing.cleaning"),
    "processing.harmonization": Spec(f"{DM}.processing.harmonization"),
    "read_dbf": Spec(f"{DM}.io.readers", all=("read_dbf",)),
    "read_sas": Spec(f"{DM}.io.readers", all=("read_sas",)),
    "read_spss": Spec(f"{DM}.io.readers", all=("read_spss",)),
    "scripts": Spec(f"{DM}.scripts"),
    "scripts.build_collection": Spec(f"{DM}.scripts.build_collection"),
    "survey_collections": Spec(f"{DM}.core.dataset", all=("SurveyCollection",)),
    # surveys.SurveyCollection: re-exported by OpenFisca-Survey-Manager <= 5.x.
    "surveys": Spec(
        f"{DM}.core.survey",
        symbols={"SurveyCollection": f"{DM}.core.dataset:SurveyCollection"},
        all=("NoMoreDataError", "Survey"),
    ),
    "tables": Spec(f"{DM}.core.table", all=("Table",)),
    "temporary": Spec(f"{DM}.temporary"),
    # --- policy side -----------------------------------------------------------------------------
    "policy": Spec(
        POL, all=("AbstractAggregates", "SimulationBuilder") + _SIMULATIONS_ALL + ("diagnose_variable_mismatch",)
    ),
    "policy.aggregates": Spec(f"{POL}.aggregates"),
    "policy.calibration": Spec(f"{POL}.calibration"),
    "policy.calmar": Spec(f"{POL}.calmar"),
    "policy.coicop": Spec(f"{POL}.coicop"),
    "policy.legislation_asof": Spec(f"{POL}.legislation_asof"),
    "policy.matching": Spec(f"{POL}.matching"),
    "policy.scenarios": Spec(f"{POL}.scenarios", all=("AbstractSurveyScenario", "ReformScenario")),
    "policy.scenarios.abstract_scenario": Spec(f"{POL}.scenarios.abstract_scenario"),
    "policy.scenarios.reform_scenario": Spec(f"{POL}.scenarios.reform_scenario"),
    "policy.simulation_builder": Spec(f"{POL}.simulation_builder"),
    "policy.simulations": Spec(f"{POL}.simulations"),
    "policy.statshelpers": Spec(f"{POL}.statshelpers"),
    "policy.variables": Spec(f"{POL}.variables"),
    "aggregates": Spec(f"{POL}.aggregates", all=("AbstractAggregates",)),
    "calibration": Spec(f"{POL}.calibration", all=("Calibration",)),
    "calmar": Spec(f"{POL}.calmar", all=("calmar", "check_calmar")),
    "coicop": Spec(f"{POL}.coicop"),
    "common": Spec(f"{POL}.legislation_asof", all=_LEGISLATION),
    "matching": Spec(f"{POL}.matching"),
    "processing.weights": Spec(None, symbols=dict(_WEIGHTS), all=("Calibration", "calmar", "check_calmar")),
    "processing.weights.calibration": Spec(f"{POL}.calibration"),
    "processing.weights.calmar": Spec(f"{POL}.calmar"),
    "scenarios": Spec(f"{POL}.scenarios", all=("AbstractSurveyScenario", "ReformScenario")),
    "scenarios.abstract_scenario": Spec(f"{POL}.scenarios.abstract_scenario", all=("AbstractSurveyScenario",)),
    "scenarios.reform_scenario": Spec(f"{POL}.scenarios.reform_scenario", all=("ReformScenario",)),
    "simulation_builder": Spec(f"{POL}.simulation_builder", all=("SimulationBuilder", "diagnose_variable_mismatch")),
    "simulations": Spec(f"{POL}.simulations", all=_SIMULATIONS_ALL),
    "statshelpers": Spec(f"{POL}.statshelpers"),
    "variables": Spec(f"{POL}.variables"),
    "utils": Spec(
        f"{POL}.legislation_asof",
        symbols={
            "load_table": f"{DM}.core.dataset:load_table",
            "SurveyCollection": f"{DM}.core.dataset:SurveyCollection",
        },
        all=_LEGISLATION[:4] + ("load_table",) + _LEGISLATION[4:],
    ),
}


# Names that 6.7.1 modules held incidentally (imports, module-level helpers) and that the new modules no
# longer define. They are resolved after the target so that ``getattr(old_module, name)`` keeps working.
_FALLBACKS = {
    "openfisca_survey_manager_location": f"{PACKAGE}._compat:SURVEY_MANAGER_LOCATION",
    "import_module": "importlib:import_module",
    "warnings": "warnings:",
    "pd": "pandas:",
    "periods": "openfisca_core.periods:",
}
# 6.7.1 module-level values that the new modules dropped, per module; they were part of the computed
# ``__all__`` of the 6.7.1 root shims (``coicop``, ``matching``), so they are kept in ``__all__`` too.
_LOCATION_REFERENCE = f"{PACKAGE}._compat:SURVEY_MANAGER_LOCATION"
_MODULE_EXTRAS = {
    "coicop": {"openfisca_survey_manager_location": _LOCATION_REFERENCE},
    "policy.coicop": {"openfisca_survey_manager_location": _LOCATION_REFERENCE},
    # 6.7.1 policy/matching.py: ``config_files_directory = Path(openfisca_survey_manager_location)``.
    "matching": {
        "openfisca_survey_manager_location": _LOCATION_REFERENCE,
        "config_files_directory": _LOCATION_REFERENCE,
    },
    "policy.matching": {
        "openfisca_survey_manager_location": _LOCATION_REFERENCE,
        "config_files_directory": _LOCATION_REFERENCE,
    },
}


def _relative(module_name: str) -> str:
    return module_name[len(PACKAGE) + 1 :] if module_name != PACKAGE else ""


def _resolve_reference(reference: str) -> object:
    module_name, _, attribute = reference.partition(":")
    module = importlib.import_module(module_name)
    return getattr(module, attribute) if attribute else module


class _Forwarder:
    """Name resolution of one forwarding module (kept out of the module namespace)."""

    def __init__(self, module_name: str, spec: Spec, is_package: bool) -> None:
        self.module_name = module_name
        self.spec = spec
        self.is_package = is_package
        self._submodules = None
        self.warned = set()  # names already reported by a package (one warning per name and process)

    def target(self) -> Optional[types.ModuleType]:
        return importlib.import_module(self.spec.target) if self.spec.target else None

    def submodules(self, module: types.ModuleType) -> frozenset:
        if self._submodules is None:
            path = getattr(module, "__path__", None) or []
            self._submodules = frozenset(
                info.name for info in pkgutil.iter_modules(path) if not info.name.startswith("_")
            )
        return self._submodules

    def home(self, name: str) -> Optional[tuple]:
        """Return ``(new_module, new_attribute)`` providing ``name``, or ``None``."""
        if name in self.spec.symbols:
            module_name, _, attribute = self.spec.symbols[name].partition(":")
            return module_name, attribute
        target = self.target()
        if target is not None and hasattr(target, name):
            return self.spec.target, name
        reference = _MODULE_EXTRAS.get(_relative(self.module_name), {}).get(name) or _FALLBACKS.get(name)
        if reference is not None:
            module_name, _, attribute = reference.partition(":")
            return module_name, attribute
        return None

    def public_names(self) -> list:
        names = set(self.spec.symbols) | set(_MODULE_EXTRAS.get(_relative(self.module_name), {}))
        target = self.target()
        if target is not None:
            names.update(name for name in dir(target) if not name.startswith("_"))
        return sorted(names)

    def hint(self, name: str) -> str:
        """Replacement import of ``name`` (without the note of ``Spec.hints``)."""
        if name in self.spec.hints:
            return self.spec.hints[name][0]
        home = self.home(name)
        if home is None:
            return "no replacement"
        module_name, attribute = home
        if not attribute:
            return f"import {module_name}"
        if isinstance(getattr(importlib.import_module(module_name), attribute, None), types.ModuleType):
            return f"import {module_name}.{attribute}"
        return f"from {module_name} import {attribute}"

    def module_replacement(self) -> str:
        if self.spec.replacement:
            return self.spec.replacement
        if self.spec.all is None:
            return f"`{self.spec.target}` (same names, e.g. `from {self.spec.target} import ...`)"
        by_module = {}
        for name in self.spec.all:
            hint = self.hint(name)
            if hint.startswith("from ") and " import " in hint:
                module_name, attribute = hint[5:].split(" import ")
                by_module.setdefault(module_name, []).append(attribute)
            else:
                by_module.setdefault(hint, [])
        parts = [
            f"from {module} import {', '.join(sorted(names))}" if names else module
            for module, names in by_module.items()
        ]
        notes = "".join(f" ({name}: {self.spec.hints[name][1]})" for name in self.spec.all if name in self.spec.hints)
        return "`" + "` and `".join(parts) + "`" + notes

    def name_replacement(self, name: str) -> str:
        note = f" ({self.spec.hints[name][1]})" if name in self.spec.hints else ""
        return f"`{self.hint(name)}`{note}"

    def warn(self, message: str, stacklevel: int) -> None:
        warnings.warn(f"{message}. See {MIGRATION_URL}", DeprecationWarning, stacklevel=stacklevel + 1)


def _read(module: types.ModuleType, forwarder: _Forwarder, name: str) -> object:
    home = forwarder.home(name)
    if home is None:
        raise AttributeError(f"module {module.__name__!r} has no attribute {name!r}")
    value = _resolve_reference(f"{home[0]}:{home[1]}")
    if forwarder.is_package and name not in forwarder.warned:
        forwarder.warned.add(name)
        # stacklevel: warn() -> _read() -> __get__/__getattr__ -> caller.
        forwarder.warn(f"{module.__name__}.{name} is deprecated; use {forwarder.name_replacement(name)}", stacklevel=3)
    return value


def _write_home(forwarder: _Forwarder, name: str) -> Optional[tuple]:
    home = forwarder.home(name)
    if home is None:
        # Unknown name: the old module is an alias of its target.
        return (forwarder.spec.target, name) if forwarder.spec.target else None
    if not home[1] or home[0] == __name__:
        return None
    return home


class _ForwardedAttribute:
    """Data descriptor forwarding one name of a forwarding module to its new home.

    Being a *data* descriptor matters: ``monkeypatch.setattr``/``undo`` and ``mock.patch`` then read the
    current value and restore it with ``setattr`` (forwarded), instead of deleting a non-existent
    ``__dict__`` entry.
    """

    def __init__(self, name: str) -> None:
        self.name = name

    def __get__(self, module, owner=None):
        if module is None:
            return self
        return _read(module, module.__dict__["__forwarder__"], self.name)

    def __set__(self, module, value) -> None:
        home = _write_home(module.__dict__["__forwarder__"], self.name)
        if home is None:
            module.__dict__[self.name] = value
        else:
            setattr(importlib.import_module(home[0]), home[1], value)

    def __delete__(self, module) -> None:
        home = _write_home(module.__dict__["__forwarder__"], self.name)
        if home is None:
            del module.__dict__[self.name]
        else:
            delattr(importlib.import_module(home[0]), home[1])


class ForwardingModule(types.ModuleType):
    """Base module type of every OpenFisca-Survey-Manager 7.0 module (see the module docstring).

    Each shim module gets its own subclass holding one ``_ForwardedAttribute`` per name known when it is
    installed; ``__getattr__`` covers ``__all__``, lazily imported submodules and fallbacks.
    """

    def __getattr__(self, name: str) -> object:
        forwarder = self.__dict__.get("__forwarder__")
        if forwarder is None or (name.startswith("__") and name != "__all__"):
            raise AttributeError(f"module {self.__name__!r} has no attribute {name!r}")
        if name == "__all__":
            return forwarder.public_names()
        if forwarder.is_package and name in forwarder.submodules(self):
            return importlib.import_module(f"{self.__name__}.{name}")
        return _read(self, forwarder, name)

    def __dir__(self) -> list:
        forwarder = self.__dict__.get("__forwarder__")
        names = set(self.__dict__)
        if forwarder is not None:
            names.update(forwarder.public_names())
            if forwarder.is_package:
                names.update(forwarder.submodules(self))
        return sorted(names)

    def _forwarded_home(self, name: str, value: object = None) -> Optional[tuple]:
        forwarder = self.__dict__.get("__forwarder__")
        if forwarder is None or name.startswith("__") or name in self.__dict__:
            return None
        # Submodule binding done by the import system must stay local.
        if isinstance(value, types.ModuleType) and value.__name__.startswith(f"{PACKAGE}."):
            return None
        if forwarder.is_package and name in forwarder.submodules(self):
            return None
        return _write_home(forwarder, name)

    def __setattr__(self, name: str, value: object) -> None:
        home = self._forwarded_home(name, value)
        if home is None:
            super().__setattr__(name, value)
        else:
            setattr(importlib.import_module(home[0]), home[1], value)

    def __delattr__(self, name: str) -> None:
        home = self._forwarded_home(name)
        if home is None:
            super().__delattr__(name)
        else:
            delattr(importlib.import_module(home[0]), home[1])


def install(module_name: str) -> None:
    """Turn the calling module into a forwarding module. Call it first in every shim module."""
    module = sys.modules[module_name]
    relative = _relative(module_name)
    spec = SPECS[relative]
    is_package = hasattr(module, "__path__")
    forwarder = _Forwarder(module_name, spec, is_package)
    module.__dict__["__forwarder__"] = forwarder
    if spec.all is not None:
        module.__dict__["__all__"] = list(spec.all)
    submodules = forwarder.submodules(module) if is_package else frozenset()
    attributes = {
        name: _ForwardedAttribute(name)
        for name in forwarder.public_names()
        if name not in submodules and name not in module.__dict__
    }
    module.__class__ = type(f"ForwardingModule[{module_name}]", (ForwardingModule,), attributes)
    if not is_package:
        # stacklevel: warn() -> install() -> shim module body -> importer.
        forwarder.warn(f"{module_name} is deprecated; use {forwarder.module_replacement()}", stacklevel=3)

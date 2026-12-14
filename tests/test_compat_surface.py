"""OpenFisca-Survey-Manager 7.0 keeps the whole public import surface of 6.7.1.

``tests/data/surface_6_7_1.json`` is generated from the 6.7.1 sources (origin/master ee9be11) by
``tools/freeze_surface.py``: for every importable module, its ``__all__`` and every public name of its
namespace (kind, defining module, qualified name). The expected new home of each object is computed here
from the *defining* module recorded in 6.7.1, independently of the shim mapping (``_compat.SPECS``).
"""

import importlib
import json
import subprocess
import sys
import types
import warnings
from pathlib import Path

import pytest

from openfisca_survey_manager import _compat

SURFACE = json.loads((Path(__file__).parent / "data" / "surface_6_7_1.json").read_text())["modules"]

# Test helpers of 6.7.1 (``tests`` package, needs openfisca_country_template): not shipped in 7.0.
NOT_SHIPPED = {"openfisca_survey_manager.tests.input_dataframe_generator"}
MODULES = sorted(name for name in SURFACE if name not in NOT_SHIPPED)
PACKAGES = {name for name in MODULES if SURFACE[name]["package"]}

# Where the code defined in a 6.7.1 module lives now (longest prefix wins).
NEW_HOME_OF_DEFINING_MODULE = {
    "openfisca_survey_manager.policy": "openfisca_policy",
    "openfisca_survey_manager.configuration": "openfisca_data_manager.config",
    "openfisca_survey_manager.core": "openfisca_data_manager.core",
    "openfisca_survey_manager.io": "openfisca_data_manager.io",
    "openfisca_survey_manager.processing.cleaning": "openfisca_data_manager.processing.cleaning",
    "openfisca_survey_manager.processing.harmonization": "openfisca_data_manager.processing.harmonization",
    "openfisca_survey_manager.exceptions": "openfisca_data_manager.exceptions",
    "openfisca_survey_manager.scripts": "openfisca_data_manager.scripts",
    "openfisca_survey_manager.temporary": "openfisca_data_manager.temporary",
    # utils.load_table was defined in utils.py in 6.7.1.
    "openfisca_survey_manager.utils": "openfisca_data_manager.core.dataset",
    # google_colab.create_raw_data_ini was not ported: kept in the shim.
    "openfisca_survey_manager.google_colab": "openfisca_survey_manager.google_colab",
}

# Module-level values whose 7.0 value intentionally differs from 6.7.1 (documented in the README).
VALUES_THAT_DIFFER = {
    "openfisca_survey_manager_location",  # shim location (same meaning), not the data manager location
    "config_files_directory",  # policy.matching: derived from the location above
    "test_config_files_directory",  # data manager: generated temporary directory, no test data
    "config_ini",  # rendered from the data manager template
    "file",  # leaked loop variable of configuration/paths.py
    "legislation_directory",  # policy.coicop: assets moved to openfisca_policy/assets
}


def new_home(defining_module):
    for prefix in sorted(NEW_HOME_OF_DEFINING_MODULE, key=len, reverse=True):
        if defining_module == prefix or defining_module.startswith(prefix + "."):
            return NEW_HOME_OF_DEFINING_MODULE[prefix] + defining_module[len(prefix) :]
    raise AssertionError(f"no new home for {defining_module}")


def resolve_qualname(module_name, qualname):
    value = importlib.import_module(module_name)
    for part in qualname.split("."):
        value = getattr(value, part)
    return value


def reset_package_warnings():
    for name in PACKAGES:
        module = sys.modules.get(name)
        forwarder = module.__dict__.get("__forwarder__") if module is not None else None
        if forwarder is not None:
            forwarder.warned.clear()


@pytest.fixture(autouse=True)
def _ignore_deprecations():
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", DeprecationWarning)
        yield


def test_surface_size():
    names = sum(len(SURFACE[module]["names"]) for module in MODULES)
    assert len(MODULES) == 61
    assert names == 657


@pytest.mark.parametrize("module_name", MODULES)
def test_every_public_name_resolves_to_the_new_object(module_name):
    module = importlib.import_module(module_name)
    failures = []
    for name, info in SURFACE[module_name]["names"].items():
        try:
            value = getattr(module, name)
        except AttributeError:
            failures.append(f"{name}: missing")
            continue
        if name in module.__dict__:
            continue  # implemented in the shim itself (google_colab)
        if info["kind"] == "module":
            assert isinstance(value, types.ModuleType), name
            if info["target"].startswith("openfisca_survey_manager."):
                assert value.__name__ == info["target"], name  # the 7.0 shim submodule
            else:
                assert value is importlib.import_module(info["target"]), name
        elif info["kind"] in ("class", "function") and info["defined_in"]:
            defining = info["defined_in"]
            if defining.startswith("openfisca_survey_manager"):
                expected = resolve_qualname(new_home(defining), info["qualname"])
                if value is not expected:
                    failures.append(f"{name}: {value!r} is not {new_home(defining)}.{info['qualname']}")
        elif name not in VALUES_THAT_DIFFER:
            # Module-level value (path, flag, logger): same value as the new module that defines it now.
            forwarder = module.__dict__["__forwarder__"]
            home = forwarder.home(name)
            assert home is not None, name
            assert value is getattr(importlib.import_module(home[0]), home[1]), name
    assert not failures, failures


@pytest.mark.parametrize("module_name", [m for m in MODULES if SURFACE[m]["all"] is not None])
def test_all_and_star_import(module_name):
    module = importlib.import_module(module_name)
    assert set(SURFACE[module_name]["all"]) <= set(module.__all__)
    namespace = {}
    exec(f"from {module_name} import *", namespace)  # noqa: S102
    assert set(SURFACE[module_name]["all"]) <= set(namespace)


@pytest.mark.parametrize("module_name", [m for m in MODULES if m not in PACKAGES])
def test_leaf_modules_warn_on_import_with_replacement(module_name):
    sys.modules.pop(module_name, None)
    with pytest.warns(DeprecationWarning) as record:
        importlib.import_module(module_name)
    messages = [str(w.message) for w in record if module_name in str(w.message)]
    assert messages, [str(w.message) for w in record]
    message = messages[0]
    assert f"{module_name} is deprecated; use " in message
    assert _compat.MIGRATION_URL in message
    assert "openfisca_data_manager" in message or "openfisca_policy" in message


@pytest.mark.parametrize(
    "module_name",
    sorted(m for m in PACKAGES if SURFACE[m]["all"]),
)
def test_packages_warn_on_access_with_exact_replacement(module_name):
    module = importlib.import_module(module_name)
    reset_package_warnings()
    name = SURFACE[module_name]["all"][0]
    with pytest.warns(DeprecationWarning, match=rf"{module_name}\.{name} is deprecated; use `from openfisca_"):
        getattr(module, name)


def test_package_warns_once_per_name():
    import openfisca_survey_manager.core as core

    reset_package_warnings()
    with warnings.catch_warnings(record=True) as record:
        warnings.simplefilter("always")
        from openfisca_survey_manager.core import Survey  # noqa: F401

        core.Survey  # noqa: B018
    assert len([w for w in record if "core.Survey" in str(w.message)]) == 1


def test_importing_a_submodule_does_not_warn_for_parent_packages():
    sys.modules.pop("openfisca_survey_manager.core.survey", None)
    with warnings.catch_warnings(record=True) as record:
        warnings.simplefilter("always")
        importlib.import_module("openfisca_survey_manager.core.survey")
    messages = [str(w.message) for w in record if issubclass(w.category, DeprecationWarning)]
    assert len(messages) == 1, messages
    assert messages[0].startswith("openfisca_survey_manager.core.survey is deprecated")


def test_package_submodule_attributes_are_the_shim_submodules():
    import openfisca_data_manager.core as new_core

    import openfisca_survey_manager.core as core
    import openfisca_survey_manager.core.survey as survey

    assert core.survey is survey
    assert new_core.survey.__name__ == "openfisca_data_manager.core.survey"  # not overwritten by the shim


def test_writes_are_forwarded_to_the_new_module(monkeypatch):
    import openfisca_data_manager.config.paths as new_paths

    import openfisca_survey_manager.configuration.paths as configuration_paths
    import openfisca_survey_manager.paths as paths

    original = new_paths.default_config_files_directory
    monkeypatch.setattr(paths, "default_config_files_directory", "/tmp/elsewhere")
    assert new_paths.default_config_files_directory == "/tmp/elsewhere"
    assert configuration_paths.default_config_files_directory == "/tmp/elsewhere"
    monkeypatch.undo()
    assert new_paths.default_config_files_directory == original
    assert "default_config_files_directory" not in paths.__dict__


def test_mock_patch_through_the_old_path_patches_the_running_code():
    from unittest import mock

    import openfisca_policy.simulations as new_simulations

    original = new_simulations.compute_aggregate
    with mock.patch("openfisca_survey_manager.policy.simulations.compute_aggregate") as patched:
        assert new_simulations.compute_aggregate is patched
    assert new_simulations.compute_aggregate is original


def test_isinstance_across_old_and_new_paths():
    from openfisca_data_manager.core.dataset import SurveyCollection as NewSurveyCollection

    from openfisca_survey_manager.survey_collections import SurveyCollection

    assert isinstance(NewSurveyCollection(name="c"), SurveyCollection)


def test_utils_can_be_imported_first():
    """6.7.1 raised a circular ImportError when ``utils`` was the first module imported."""
    code = "from openfisca_survey_manager.utils import asof, load_table; print('ok')"
    completed = subprocess.run([sys.executable, "-W", "ignore", "-c", code], capture_output=True, text=True)
    assert completed.stdout.strip() == "ok", completed.stderr


def test_every_module_imports_in_a_fresh_interpreter():
    code = "import importlib, sys\nfor name in sys.argv[1:]:\n    importlib.import_module(name)\nprint('ok')"
    completed = subprocess.run(
        [sys.executable, "-W", "error::DeprecationWarning:openfisca_data_manager", "-c", code, *MODULES],
        capture_output=True,
        text=True,
    )
    assert completed.stdout.strip() == "ok", completed.stderr[-2000:]


def test_legacy_input_dataframe_generator_path():
    from openfisca_data_manager.core.input_data import set_table_in_survey as new

    from openfisca_survey_manager.input_dataframe_generator import set_table_in_survey

    assert set_table_in_survey is new


def test_root_package_and_legacy_root_globals():
    import openfisca_data_manager
    import openfisca_data_manager.config.paths as new_paths

    import openfisca_survey_manager

    assert openfisca_survey_manager.SurveyManagerError is openfisca_data_manager.SurveyManagerError
    assert openfisca_survey_manager.default_config_files_directory == new_paths.default_config_files_directory


def test_openfisca_survey_manager_location_keeps_its_meaning():
    from openfisca_survey_manager.paths import openfisca_survey_manager_location

    assert (Path(openfisca_survey_manager_location) / "openfisca_survey_manager" / "__init__.py").exists()


def test_create_raw_data_ini(tmp_path, monkeypatch):
    import openfisca_data_manager.config.paths as new_paths

    from openfisca_survey_manager.google_colab import create_raw_data_ini

    monkeypatch.setattr(new_paths, "default_config_files_directory", str(tmp_path))
    create_raw_data_ini({"collection": {"survey_2020": "/data/survey_2020"}})
    assert "survey_2020 = /data/survey_2020" in (tmp_path / "raw_data.ini").read_text()


def test_build_collection_console_script():
    from importlib.metadata import entry_points

    scripts = [ep for ep in entry_points(group="console_scripts") if ep.name == "build-collection"]
    assert [ep.value for ep in scripts] == ["openfisca_data_manager.scripts.build_collection:main"]
    assert (Path(sys.executable).parent / "build-collection").exists()


def test_config_files_templates_are_shipped():
    import openfisca_survey_manager.config_files_templates as templates

    directory = Path(templates.__file__).parent
    assert (directory / "config_template.ini").exists()
    assert (directory / "raw_data_template.ini").exists()

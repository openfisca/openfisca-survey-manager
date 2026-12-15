"""Freeze the public import surface of OpenFisca-Survey-Manager 6.7.1.

Run with an interpreter where OpenFisca-Survey-Manager 6.7.1 (origin/master, ee9be11) is
importable, from a directory containing its source tree:

    python tools/freeze_surface.py /path/to/sm-6.7.1-source > openfisca_survey_manager/tests/data/surface_6_7_1.json

Each module is imported in a fresh subprocess so that the DeprecationWarning emitted at import
time in 6.7.1 is observed reliably.
"""

import json
import subprocess
import sys
from pathlib import Path

PROBE = r"""
import importlib, inspect, json, sys, types, warnings
name = sys.argv[1]
for pre in sys.argv[2:]:
    importlib.import_module(pre)
with warnings.catch_warnings(record=True) as caught:
    warnings.simplefilter("always")
    module = importlib.import_module(name)
deprecated = any(
    issubclass(w.category, DeprecationWarning) and "openfisca_survey_manager" in str(w.message)
    for w in caught
)
names = {}
for attr in sorted(dir(module)):
    if attr.startswith("_"):
        continue
    value = getattr(module, attr)
    if isinstance(value, types.ModuleType):
        names[attr] = {"kind": "module", "target": value.__name__}
        continue
    kind = "class" if inspect.isclass(value) else "function" if callable(value) else "value"
    defining = getattr(value, "__module__", None) if kind != "value" else None
    names[attr] = {"kind": kind, "defined_in": defining, "qualname": getattr(value, "__qualname__", None)}
print(json.dumps({
    "package": hasattr(module, "__path__"),
    "deprecated_in_6_7_1": deprecated,
    "all": list(module.__all__) if hasattr(module, "__all__") else None,
    "names": names,
}))
"""


def module_names(source: Path) -> list:
    package = source / "openfisca_survey_manager"
    result = []
    for path in sorted(package.rglob("*.py")):
        relative = path.relative_to(source).with_suffix("")
        parts = list(relative.parts)
        if "tests" in parts and parts[-1] != "input_dataframe_generator":
            continue
        if parts[-1] == "__init__":
            parts = parts[:-1]
        result.append(".".join(parts))
    return result


def main() -> None:
    source = Path(sys.argv[1]).resolve()
    surface = {}
    for name in module_names(source):
        completed = subprocess.run(
            [sys.executable, "-c", PROBE, name], capture_output=True, text=True, cwd=source, check=False
        )
        first_import_error = None
        if completed.returncode != 0:
            # 6.7.1 bug: some modules (utils) only import after openfisca_survey_manager.policy.
            first_import_error = completed.stderr.strip().splitlines()[-1]
            completed = subprocess.run(
                [sys.executable, "-c", PROBE, name, "openfisca_survey_manager.policy"],
                capture_output=True,
                text=True,
                cwd=source,
                check=True,
            )
        surface[name] = json.loads(completed.stdout.strip().splitlines()[-1])
        if first_import_error:
            surface[name]["first_import_error_in_6_7_1"] = first_import_error
    json.dump(
        {"source": "OpenFisca-Survey-Manager 6.7.1 (origin/master ee9be11)", "modules": surface},
        sys.stdout,
        indent=1,
        sort_keys=True,
    )
    sys.stdout.write("\n")


if __name__ == "__main__":
    main()

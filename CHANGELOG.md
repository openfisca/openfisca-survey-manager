# Changelog

# 7.0.0

* Major change (compatibility release, no code)
  - OpenFisca-Survey-Manager is split into [OpenFisca-Data-Manager](https://github.com/openfisca/openfisca-data-manager) (`openfisca_data_manager`: configuration, `core`, `io`, `processing`, `scripts`, `temporary`, exceptions) and [OpenFisca-Policy](https://github.com/openfisca/openfisca-policy) (`openfisca_policy`: aggregates, calibration, CALMAR, COICOP, legislation as-of helpers, matching, scenarios, simulation builder, simulations, statistics helpers, variables).
  - 7.0.0 depends on both packages and keeps **every import path of 6.7.1** (61 modules, 657 public names; frozen in `tests/data/surface_6_7_1.json`), canonical (`core.*`, `io.*`, `configuration.*`, `processing.*`, `common`, `policy.*`) and legacy (`surveys`, `survey_collections`, `tables`, `paths`, `config`, `read_sas`, `calibration`, `calmar`, `utils`, `statshelpers`, `scenarios.*`, …). Each old name *is* the new object (`isinstance`, identity and pickling keep working); attribute writes through an old module (`monkeypatch.setattr`, `mock.patch`) are applied to the new module.
  - Every old path emits a `DeprecationWarning` naming the exact replacement import (leaf modules when imported, packages when one of their names is read). Use `migrate-imports` (OpenFisca-Policy) to rewrite imports. Guide: https://github.com/openfisca/openfisca-policy/blob/main/docs/migrate-from-survey-manager.md
  - `openfisca_survey_manager.input_dataframe_generator.set_table_in_survey` (path of 5.x, removed in 6.3) is available again, forwarding to `openfisca_data_manager.core.input_data`.
  - `openfisca_survey_manager.utils` can now be imported first (6.7.1 raised a circular `ImportError`).
  - The `build-collection` console script is now provided by OpenFisca-Data-Manager (same name and options).
  - Extras: `matching` → `OpenFisca-Policy[matching]`, `sas` → `OpenFisca-Data-Manager[sas]`; `casd` and `dev` kept.
  - Behaviour differences: see the "Version 7.0" section of the README (logger names, test configuration directory, removed test helpers and COICOP assets location).

# 6.7.1

* Bug fix (no API change)
  - Cap `pyarrow < 26.0.0`: pyarrow 26 requires NumPy 2 at import time (undeclared in its metadata), which breaks installs with NumPy 1.26 still allowed by our `numpy` range (e.g. with OpenFisca-Core < 44.6).

# 6.7.0

* Technical improvement
  - Allow OpenFisca-Core 45 and 46 (`openfisca-core >=44.6.0, < 47.0.0`) and recent pyarrow (`< 27.0.0`, security fixes in 23.0.1+). Lock file refreshed.

# 6.6.2

* Bug fix (no API change)
  - **core.input_data**: new public home for `set_table_in_survey`, moved from `tests.input_dataframe_generator`. The root-level `input_dataframe_generator` module was removed in 6.3 and the function only survived under `tests/`, whose `__init__` requires `openfisca_country_template` — making it unusable by downstream data pipelines that register their produced tables in a collection. Re-exported from `tests.input_dataframe_generator` for backward compatibility.

# 6.6.1

* Bug fix (no API change)
  - **core.dataset**: `SurveyCollection.dump` now serializes with `default=str` (so `pathlib.Path` values in table metadata — e.g. `parquet_file` set by `set_table_in_survey` — become strings instead of raising) and writes the collection JSON **atomically** (same-directory temp file + `os.replace`). Previously, a `TypeError` raised mid-`json.dump` left a **truncated** collection file on disk, and every subsequent load of the collection failed with `JSONDecodeError`. Regression tests added.

# 6.6.0

* Performance
  - **policy.statshelpers**: Replace `weightedcalcs.wquantiles` with pure NumPy implementation for faster weighted quantiles and better dependency footprint.

# 6.5.0

* Typing (no breaking API changes)
  - **core**: Type hints on `core.table` (Table), `core.survey` (Survey, NoMoreDataError), `core.dataset` (SurveyCollection); `TYPE_CHECKING` for circular refs; class attributes with defaults where needed
  - **io**: Type hints on `io.readers` (read_sas, read_spss, read_dbf with `Optional[list[str]]` for cols); `io.writers` and `io.hdf` already typed
  - **processing**: Type hints on `processing.cleaning`, `processing.harmonization`, `processing.weights.calmar` (linear, logit, calmar, check_calmar, etc.), `processing.weights.calibration` (Calibration class and methods)
  - **policy**: Add `policy` package; type hints on policy modules (coicop, matching, statshelpers, variables, calmar, calibration, scenarios, simulations, aggregates); `py.typed` marker

* Refactor and deprecations
  - **policy package**: Move `coicop`, `matching`, `statshelpers`, `variables` to `policy/`; move `calmar`, `calibration` to `policy/`; move `scenarios` to `policy/`; root placeholders re-export with `DeprecationWarning`
  - **matching**: NND hot deck in pure Python (pandas + numpy), no R dependency for default path
  - **Removal**: `stata_files_to_data_frames` removed
  - **Tests**: `input_dataframe_generator` moved to `tests/`


# 6.4.0

* Refactor (no breaking API changes)
  - **io/hdf**: Extract HDF5 write logic into `io.hdf` (`write_table_to_hdf5`); `io.writers` re-exports for compatibility
  - **processing/harmonization**: Add `harmonize_data_frame_columns` (lowercase, rename ident); used in `Survey.get_values`; export from `processing`
  - **core**: Add `core.table`, `core.survey`, `core.dataset` (Table, Survey, NoMoreDataError, SurveyCollection); root `tables.py`, `surveys.py`, `survey_collections.py` re-export for compatibility
  - **Logging**: Extend to all modules — add logger to `configuration.models`, `google_colab`, `statshelpers`; fix typo "folloging" → "following" in `core.table`

# 6.3.1

* Technical changes
  - **processing/cleaning**: Move `clean_data_frame` to `processing/cleaning.py`; `tables` imports from `processing.cleaning`
  - **io/writers**: Add `write_table_to_hdf5`, `write_table_to_parquet` in `io/writers.py`; `Table.save_data_frame_to_hdf5` / `save_data_frame_to_parquet` delegate to these helpers
  - **configuration**: Move `Config` to `configuration/models.py`, paths and resolution to `configuration/paths.py`; legacy `config.py` and `paths.py` re-export for compatibility

# 6.3.0

* New structure and cleanup (refactor, no breaking API changes)
  - **io/readers**: Centralize `read_sas`, `read_spss`, `read_dbf` in `io.readers`; legacy modules re-export for compatibility
  - **common/misc**: Extract shared helpers from `utils` (inflate_parameters, asof, parameters_asof, variables_asof, etc.); `utils` keeps `load_table` and re-exports
  - **processing/weights**: Move calibration and CALMAR into `processing.weights` (calmar, Calibration); root `calibration.py` and `calmar.py` re-export for compatibility
  - **Exceptions**: Add `SurveyManagerError`, `SurveyConfigError`, `SurveyIOError`; replace generic ValueError/Exception in survey_collections, tables, surveys, simulations, simulation_builder, scenarios, calmar
  - **Logging**: Replace `print()` with structured logging in matching, calmar, scenarios, scripts/build_collection, simulations
  - **Tests**: Add `test_summarize_variable_log_output` to assert log content formerly checked by doctest; doctest example still runs (output now via logging)

# 6.2.0 [#376](https://github.com/openfisca/openfisca-survey-manager/pull/376)

* New features
  - Add `--parquet` CLI option to `build-collection` command for parquet output format
  - Add `--categorical-strategy` CLI option to `build-collection` command with three strategies:
    - `unique_labels` (default): Makes value labels unique by adding code suffix (e.g., "Label (code)")
    - `codes`: Uses numeric codes as categories
    - `skip`: No categorical conversion (fallback behavior)
  - Improve handling of Stata files with non-unique value labels by implementing configurable strategies

* Technical changes
  - Remove `encoding` parameter from `pandas.read_stata()` calls for pandas 2.0+ compatibility
  - Add deprecation warning for HDF5 format (will no longer be the default in future versions)
  - Convert object dtype columns with mixed types to string before saving to parquet to prevent ArrowTypeError
  - Fix extraction of `categorical_strategy` parameter before calling reader for non-stata formats

# 6.1.8

# 6.1.8 [#377](https://github.com/openfisca/openfisca-survey-manager/pull/377)

* Technical changes
  - Re-indent some code lines in simulation.

# 6.1.7 [#375](https://github.com/openfisca/openfisca-survey-manager/pull/375)

* Technical changes
  - Do a double inclusion to check id variables are correct in calibration

# 6.1.6

* Technical changes
  - Fix calibration assertion bug: correct inclusion check for id_variable vs id_variable_link (was comparing None == None)
  - Fix typo in error message: "shoud" → "should" in survey_collections
  - Fix typo in error message: "Incorect" → "Incorrect" in abstract_scenario
  - CI: make Coveralls step non-blocking (continue-on-error) so the job does not fail when Coveralls API returns 422

# 6.1.5 [#366](https://github.com/openfisca/openfisca-survey-manager/pull/366)

* Security
  - Bump urllib3 from 2.5.0 to 2.6.3 in /app
  - Fixes high-severity security vulnerabilities:
    - CVE-2026-21441: Fixed decompression-bomb safeguards bypass when HTTP redirects were followed
    - CVE-2025-66471: Fixed improper handling of highly compressed HTTP content (decompression bombs)
    - CVE-2025-66418: Fixed potential DoS attack via unlimited Content-Encoding header links

# 6.1.4 [#364](https://github.com/openfisca/openfisca-survey-manager/pull/364)

* Documentation
  - Update README with modern dev instructions:
    - Mention support for Python 3.9, 3.10, 3.11
    - Replace legacy `make` commands with `uv` workflow instructions
    - Add ruff usage instructions

# 6.1.3

* Technical changes
  - Modernize type annotations: replace List/Dict with list/dict, fix Optional types, remove explicit object inheritance


# 6.1.2

* Technical changes
  - Enable ruff rules UP (pyupgrade), RUF, and PLE
  - Modernize type annotations: replace List/Dict with list/dict, fix Optional types, remove explicit object inheritance
  - Convert string formatting from .format() and % to f-strings
  - Fix line length violations (E501): split long lines to comply with 119 character limit
  - Apply ruff rules RUF, PLE and other modernizations
  - Modernize test suite with `tmp_path` fixtures

# 6.1.1

* Technical changes
  - Enable Ruff `E501` (Line too long) rule.
  - Fix 51 line length violations across the codebase.

# 6.1.0

* Technical changes
  - Fix `SurveyCollection` state leakage between tests by moving attributes to instance level.
  - Improve robustness of `set_table_in_survey` with configuration fallbacks.
  - Fix `PTH123` linting errors by using `Path.open()`.
  - Modernize `test_surveys.py` for better test isolation.

# 6.0.0 [#360](https://github.com/openfisca/openfisca-survey-manager/pull/360)

* Technical changes
  - Refactor codebase to use `pathlib` instead of `os.path` and `shutil`.
  - Add type hints and docstrings to `simulations.py` and other core modules.
  - Standardize configuration in `pyproject.toml`.
  - Fix Ruff lint errors across the codebase.
  - Boost test coverage to 73.27% (added `test_coverage_boost.py`).
  - Adjusted coverage threshold to 70%.
  - Verified stability of the CI pipeline.


### 5.0.1

* Technical changes
  - Fix CI deploy step for master branch pushes/merges:
    - Add master branch condition to deploy job to prevent failures on other branches
    - Install required build libraries and dependencies
    - Add conditional build step if release cache is not found
    - Improve cache restore-keys for better fallback behavior

# 5.0.0 [#353](https://github.com/openfisca/openfisca-survey-manager/pull/353)

* Technical changes
  - Update `openfisca-core` dependency from `>=43.0.0, <45.0.0` to `>=44.0.0, <45.0.0`
  - Align NumPy versioning strategy with `openfisca-core` using environment markers:
    - `numpy >=1.24.2, <2.0; python_version < "3.11"`
    - `numpy >=1.26.0, <=3.0; python_version <= "3.12"`
    - `numpy >=2.1.0, <=3.0; python_version >= "3.13"`
  - Fix NumPy 2.x compatibility issues:
    - Replace `dtype=np.floating` with `dtype=float` in `abstract_scenario.py`
    - Remove `np.floating` type check in `simulations.py`
  - Align CI Python versions with `openfisca-core`:
    - Use specific patch versions: `3.10.11` and `3.12.10`
    - Follow `openfisca-core` CI strategy for consistency

## 4.1.0

* Technical changes
  - Disable Dependabot activity.

### 4.0.1 [#341](https://github.com/openfisca/openfisca-survey-manager/pull/341)

* Allow OpenFisca-Core 44.x.x

# 4.0.0 [#345](https://github.com/openfisca/openfisca-survey-manager/pull/345)

* New features
  - enhance the aggregates table by adding "winners/losers/neutral" categories. The changes include fixing typos (e.g., "looser" to "loser" thus a major version bump), addressing linting issues, correcting indentation and formatting, and improving doctests.

### 3.2.7 [#344](https://github.com/openfisca/openfisca-survey-manager/pull/344)

* Technical changes
- Use ruff and isort instead of flake8 and autopep8.

### 3.2.6 [#343](https://github.com/openfisca/openfisca-survey-manager/pull/343)

* Technical changes
  - Remove sas7dbat dependency

### 3.2.5 [#324](https://github.com/openfisca/openfisca-survey-manager/pull/324)

* New features
  - Introduce the possibility to use calmar on variables changed with expressions.

### 3.2.4 [#341](https://github.com/openfisca/openfisca-survey-manager/pull/341)

* Technical changes
  - Add message to make debugging easier

### 3.2.3 [#340](https://github.com/openfisca/openfisca-survey-manager/pull/340)

* New features
  - Update the build_raw_coicop_nomenclature function, to make it work with latest panda version in the environment
  - Add a argument year (1998 or 2016) to the function.

### 3.2.2 [#339](https://github.com/openfisca/openfisca-survey-manager/pull/339)

* New features
  - Allows for the use of the 2016 coicop nomenclature instead of the 1998 one.
  - Uses the 2016 one by default but its still possible to choose for the old one
* Technical changes
  - Within the assets folder I created the COICOP folder which contains all the 1998 and 2016 nomenclature files in two separate folders.

## 3.2.0 [#338](https://github.com/openfisca/openfisca-survey-manager/pull/338)

* Technical changes
  - Decrease verbosity.
  - Anticipate deprecation in `fillna` and `map` `pandas.DataFrame` methods.
  - Fix `compute_aggregate` to handle correctly the case when no weight is defined.

## 3.1.0 [#337](https://github.com/openfisca/openfisca-survey-manager/pull/337)

* Technical changes
  - Add variability across variable `housing_occupancy_status` in the input dataframe to the test scenario.

### 3.0.7 [#334](https://github.com/openfisca/openfisca-survey-manager/pull/334)

* Technical changes
  - Fix incomplete enum generation.

### 3.0.6 [#336](https://github.com/openfisca/openfisca-survey-manager/pull/336)

* Technical changes
  - Fix `test_scenario` to use correct `SurveyScenario` class.

### 3.0.5 [#335](https://github.com/openfisca/openfisca-survey-manager/pull/335)

* Technical changes
  - Add Python 3.11 to tested versions.

### 3.0.4 [#326](https://github.com/openfisca/openfisca-survey-manager/pull/326)

* Technical changes
  - Fix get_values of Survey class.

### 3.0.3 [#329](https://github.com/openfisca/openfisca-survey-manager/pull/329)

* Technical changes
  - Fix dependencies to be able to install package with uv

### 3.0.2 [#328](https://github.com/openfisca/openfisca-survey-manager/pull/328)

* Technical changes
  - Fix categorical dtype check when initialising a Simulation.

### 3.0.1 [#322](https://github.com/openfisca/openfisca-survey-manager/pull/322)

* Technical changes
  - Fix build.

# 3.0.0 [#320](https://github.com/openfisca/openfisca-survey-manager/pull/320)

* Technical changes
  - Migrate config to `pyproject.toml`.
  - Comment out conda build.
  - Add a `openfisa_survey_manager.paths` module to store paths (breaking change).

### 2.3.5 [#319](https://github.com/openfisca/openfisca-survey-manager/pull/319)

* Technical changes
  - Fix the conda build by moving the Numpy pinning to `install_requires`.
  - Add a conda build step in CI to inform the dev about a problem before merging.

### 2.3.4 [#317](https://github.com/openfisca/openfisca-survey-manager/pull/317)

* Technical changes
  - add `"numpy >=1.24.2, <2.0"` in setup.py to solve conda build

### 2.3.3 [#316](https://github.com/openfisca/openfisca-survey-manager/pull/315)

* Technical changes
  - Solve an issue caused by #299 when there is a target_entity_count without variables of the same entity.
  - Correct the CHANGELOG which had two errors.


### 2.3.2 [#315](https://github.com/openfisca/openfisca-survey-manager/pull/315)

* Technical changes
  - Transform input arrays of Enums variables in EnumArray type to improve computation speed due to changes in Openfisca-core 42

### 2.3.1 [#300](https://github.com/openfisca/openfisca-survey-manager/pull/300)

* New features
  - Add a new distance function method, the hyperbolic sinus. It allows to cap the weight ratio with a one dimensionnal parametring, and with less computation issues than with the logit method.
  - It is described in Calmar 2 documentation

## 2.3.0 [#299](https://github.com/openfisca/openfisca-survey-manager/pull/299)

* New features
  - Allows for calibration of variables defined in two different entities ; it requires that one is included in the other (ex : individuals and fiscal household : each individual is in only one fiscal household). To use it, a variable identifying in the smaller entity the identifier of the larger one is needed (the name must be given in parameter "id_variable_link").
  - Reshape the input of calmar and calibration (with dicts more than dataframes to allow several entities)
  - Adapt the tests
The idea comes from Insee's Calmar 2 documentation.

### 2.2.7 [#311](https://github.com/openfisca/openfisca-survey-manager/pull/311)

* Bug fix
  - Fix filepath and table fetcher when using parquet format.

### 2.2.6 [#308](https://github.com/openfisca/openfisca-survey-manager/pull/308)

* Minor change.
  - Update OpenFisca-Core to 43.0.0

### 2.2.5 [#305](https://github.com/openfisca/openfisca-survey-manager/pull/305)

* Minor change.
  - Add docstrings and types to some tests.

### 2.2.4 [#304](https://github.com/openfisca/openfisca-survey-manager/pull/304)

* Minor change.
  - Add docstrings and types to some tests.

### 2.2.3 [#297](https://github.com/openfisca/openfisca-survey-manager/pull/297)

* Minor change.
  - Update configarser to 8.0.0

### 2.2.2 [#302](https://github.com/openfisca/openfisca-survey-manager/pull/302)

* Minor change.
  - Update OpenFisca-Core to 42.0.0

### 2.2.1 [#298](https://github.com/openfisca/openfisca-survey-manager/pull/298)

* For `compute_aggregate`, replace the warning by an assert when `weighted = True` (the default) and no weight is defined for the variable. Before, a warning was displayed and the aggregate was computed using uniform weights.

## 2.2.0 [#295](https://github.com/openfisca/openfisca-survey-manager/pull/295)

* Improve support for parquet file format :
      - If a parquet file is provided to build-collection it will be cleaned an added to the collection as a parquet file.
      - If the option `keep_original_parquet_file` is passed the parquet file is kept and added to the collection as is as is.

## 2.1.0 [#277](https://github.com/openfisca/openfisca-survey-manager/pull/277)

* New features
  - Support parquet file format :
      - if a parquet file is provided to build-collection it won't be converted in HDF5 but added to the collection as is.
      - It is possible to provide a folder containing many files : each files will be used as a separate table.
  - Run a simulation on a part of the input datasets (for the moment it works only for two entities simulations) :
      - With a batch size option
      - With a filter_by option

### 2.0.10 [#285](https://github.com/openfisca/openfisca-survey-manager/pull/285)

* Technical changes
- Some arguments for calibration were not consistently named.

### 2.0.9 [#294](https://github.com/openfisca/openfisca-survey-manager/pull/294)

* Technical changes
  - Add config files directory option in `set_table_in_survey`

### 2.0.8 [#292](https://github.com/openfisca/openfisca-survey-manager/pull/292)

* Technical change
  - With the security enforcement of PyPi, we have to use token instead of login/password.

### 2.0.7 [#293](https://github.com/openfisca/openfisca-survey-manager/pull/293)

* Technical changes
  - Improve correction done in https://github.com/openfisca/openfisca-survey-manager/pull/286/files

### 2.0.6 [#291](https://github.com/openfisca/openfisca-survey-manager/pull/291)

* Technical changes
  - Fix the script check-version-and-changelog.sh to fix issue #288
  - Upgrade CI actions

### 2.0.5 [#286](https://github.com/openfisca/openfisca-survey-manager/pull/286)

* New features
  - Allows sub-annual weighted aggregates in compute_aggregate when the weights are annual.

### 2.0.4 [#283](https://github.com/openfisca/openfisca-survey-manager/pull/283)

- Correction function compute_pivot_tables in ReformScenario

### 2.0.3 [#282](https://github.com/openfisca/openfisca-survey-manager/pull/282)

- Correction typo error in create_data_frame_by_entity

### 2.0.2 [#280](https://github.com/openfisca/openfisca-survey-manager/pull/280)

- Add a try/except for the tests config in openfisca_survey_manager/__init__.py

### 2.0.1 [#279](https://github.com/openfisca/openfisca-survey-manager/pull/279)

#### Technical changes

- Fix names of ids columns when the merge option is True in create_data_frame_by_entity.

# 2.0.O [#273](https://github.com/openfisca/openfisca-survey-manager/pull/273)

#### Breaking changes

This is a major refactoring of the `AbstractSurveyScenario` object and affects other related objects.

- Refactor `AbstractSurveyScenario`
- Create `ReformScenario`
- Monkey patch `openfiscca_core.simulations.Simulation` and `openfisca_core.simulations.simulation_builder.SimulationBuilder`.
- Adapt `AbstractAggregates` accordingly

#### Rationale

The main goal was to separate the different steps to produce an impact analysis on survey or administrative data
and to create a more flexible tools to deal with different use case.
To do so, we performed the following changes:
- Create a generic `AbstractSurveyScenario` that can hande as many simulations as needed.
- Move to the appropriate (lower) level the methods to load the data or perform some calculation, mainly:
  - Monkey patch the `Simulation` objects to deal all loading and calculation using `pandas` that are not available in the original `openfisca_core.simulations.Simulation` object which rely solely on `numpy` (and will not change anytime soon for good reason)
  - Monkey patch the `SimulationBuilder` to add the needed methods to init the simulation from tabular data.
- Create a `ReformScenario` that retains the main characteristics of the old `AbstractSurveyScenario`
- Adapt `AbstractAggregates` to these new scenarios. Might need more refactoring to be more generic, but works with actual use case mainly `openfisca-france-data`.

#### Migration

- Users of `AbstractSurveyScebario` should use `ReformScenario`.
- Use attribute `period` instead of `year`.
- The generic simulation initialisation from survey data goes through the method `Simulation.new_from_tax_benefit_system` with a data dict argument with new keys as `collection`, `id_variable_by_entity_key`, `role_variable_by_entity_key`, `used_as_input_variables` to mimic at the simulation level what was done before this PR at the scenario level.

### 1.1.9 [#274](https://github.com/openfisca/openfisca-survey-manager/pull/274)

* Technical changes
  - Adapt config files location to private Ci-runs of LexImpact (hack like everything dealing with config files location definition).

### 1.1.8 [#272](https://github.com/openfisca/openfisca-survey-manager/pull/272)

* Technical changes
  - Use `openfisca-core` version >= 41.0.3.

### 1.1.7 [#271](https://github.com/openfisca/openfisca-survey-manager/pull/271)

* Technical changes
  - Set pandas dependency to version >= 2.0.3, <3.0.

### 1.1.5 [#265](https://github.com/openfisca/openfisca-survey-manager/pull/265)

* Technical changes
  - Use `find_namespace_packages` and instead of `find_packages` in `setup.py`

### 1.1.4 [#264](https://github.com/openfisca/openfisca-survey-manager/pull/264)

* Technical changes
  - Change importlib metadata import to work with all Python version

### 1.1.3 [#263](https://github.com/openfisca/openfisca-survey-manager/pull/263)

* Technical changes
  - Use importlib instead of pkg_resources to avoid deprecation warnings

### 1.1.2 [#262](https://github.com/openfisca/openfisca-survey-manager/pull/262)

* Technical changes
  - Remove old `CircleCI` continuous integration configuration
  - Set `README` CI badge to current `GitHub Actions` CI

### 1.1.1 [#261](https://github.com/openfisca/openfisca-survey-manager/pull/261)

* Technical changes
  - Fix `Conda build` step in `publish-to-conda` GitHub Actions job
    - Define `OpenFisca-Survey-Manager` package dependencies once for `PyPI` and `conda`
      - Use `setup.py` general requirement and extra requirements for `conda` package
      - Adapt `tables` library name to `pytables` for `conda`
  - Build `conda` package from repository sources instead of `PyPI` .tar.gz

## 1.1.0 [#260](https://github.com/openfisca/openfisca-survey-manager/pull/260)

* New features
- Add options in inflate_parameters and inflate_parameter_leaf:
  - `start_update_instant` : Instant of the year when the inflation should start, if different from January 1st
  - `round_ndigits` : number of digits in the rounded result
- Adjustment of inflate_parameters to use it with parameter leaf

### 1.0.2 [#259](https://github.com/openfisca/openfisca-survey-manager/pull/259)

* Technical changes
  - A parameter `config_files_directory` exist but it is not used evrywhere, this PR generalize it.
  - Add tests using this parameter.

### 1.0.1 [#257](https://github.com/openfisca/openfisca-survey-manager/pull/257)

* Technical changes
  - In GitHub Actions workflow, fixes the `check-for-functional-changes` → **`deploy`** → `publish-to-conda` jobs sequence
    - Fix the activation of the `deploy` job by fixing how it gets `check-for-functional-changes` output status
    - Allow the activation of `publish-to-conda` job that needs the `deploy` job
  - Add conda configuration files to non functional files for CI

# 1.0.0 [#252](https://github.com/openfisca/openfisca-survey-manager/pull/252)

* Technical improvement
  - Impacted periods: all.
  - Impacted areas: all.
  - Details:
    - Upgrade every dependencies & use their latest versions

### 0.47.2 [#249](https://github.com/openfisca/openfisca-survey-manager/pull/249)

* Technical changes
  - Fix `default_config_directory` for use with `openfisca-france-data` in a CI

### 0.47.1 [#246](https://github.com/openfisca/openfisca-survey-manager/pull/246)

* Bug fix
  - Debug france data ci (fixes 0.47.0)

## 0.47.0 [#245](https://github.com/openfisca/openfisca-survey-manager/pull/245)

* Technical changes
  - Fix `default_config_directory` for use with `openfisca-france-data` in a CI

### 0.46.19 [#244](https://github.com/openfisca/openfisca-survey-manager/pull/244)

* Technical changes
  - Bump to publish package

### 0.46.18 [#243](https://github.com/openfisca/openfisca-survey-manager/pull/243)

* Technical changes
  - Bump to publish package

### 0.46.17 [#242](https://github.com/openfisca/openfisca-survey-manager/pull/242)

* Technical changes
  - Bug fix in `SurveyCollection.load`

### 0.46.16

* CI test

### 0.46.15 [#236](https://github.com/openfisca/openfisca-survey-manager/pull/236)

* Technical changes
  - Put back test in CI
  - Fix coveralls config fot GitHub Actions
  - Add a test for create_data_frame_by_entity
  - Bump Actions and Python version to fix warnings

### 0.46.14 [#234](https://github.com/openfisca/openfisca-survey-manager/pull/234)

* Technical changes
  - Convert every cells of a column to string.

### 0.46.13 [#233](https://github.com/openfisca/openfisca-survey-manager/pull/233)

* Technical changes
  - Correcting the code asking for the period before it's instated
  - Checking the new period assignment

### 0.46.12 [#232](https://github.com/openfisca/openfisca-survey-manager/pull/232)

* Technical changes
  - Deal with Nan in Enum variables

### 0.46.11 [#227](https://github.com/openfisca/openfisca-survey-manager/pull/227)

* Technical changes
  - Add build of a tar.gz
  - Add a make entry for build
  - Move CI from Circle CI to GitHub Action (Except `make test` that run only on CircleCI)

### 0.46.10 [#229](https://github.com/openfisca/openfisca-survey-manager/pull/229)

* Technical changes
  - Add tar.gz to PyPi
  - Add display readme to PyPi

### 0.46.9 [#228](https://github.com/openfisca/openfisca-survey-manager/pull/228)

* Technical changes
  - Refactor tables method to mutualize code
  - Save variables in table survey data

### 0.46.8 [#226](https://github.com/openfisca/openfisca-survey-manager/pull/226)

* Technical changes
  - Add a set seed in `mark_weighted_percentiles`, so that when a survey scenario with a baseline and a reform is run, variables which use this function take the same value for a given entity between the baseline and the reform.

### 0.46.7 [#227](https://github.com/openfisca/openfisca-survey-manager/pull/225)

* Technical changes
  - Handle explicitly SAS related dependecy.

### 0.46.6 [#224](https://github.com/openfisca/openfisca-survey-manager/pull/224)

* Bug fix
  - Using pyreadstat instead of SAS7BDAT which is no more the canonical way to read sas files into pandas dataframes.

### 0.46.5 [#223](https://github.com/openfisca/openfisca-survey-manager/pull/223)

* Bug fix
  - Deal with HDF5 file opening strict policy in build-collection

### 0.46.4 [#219](https://github.com/openfisca/openfisca-survey-manager/pull/219)

* Technical changes
  - Better handling of CategoricalDtype in input data

### 0.46.3 [#217](https://github.com/openfisca/openfisca-survey-manager/pull/217)

* Bug fix
  - Deal with HDF5 file opening strict policy

### 0.46.2 [#214](https://github.com/openfisca/openfisca-survey-manager/pull/214)

* New features
  - Introduce AbsstractSurveyScenario.calculate_series

### 0.46.1 [#211](https://github.com/openfisca/openfisca-survey-manager/pull/211)

* Technical changes
  - Improve dialect detection for csv files

## 0.46 [#210](https://github.com/openfisca/openfisca-survey-manager/pull/210)

* Technical changes
  - Hack to deal with encodings and delimiter not detected by pandas.read_csv

## 0.45 [#143](https://github.com/openfisca/openfisca-survey-manager/pull/143)

* Technical changes
  - In compute_marginal_tax_rate allow for automatic aggregation on group entity when target and varying variables entity are not the same and the varying variable entity is a person one.

### 0.44.2 [#208](https://github.com/openfisca/openfisca-survey-manager/pull/208)

* Bug fix
  - Fix typo.

### 0.44.1 [#207](https://github.com/openfisca/openfisca-survey-manager/pull/207)

* Bug fix
  - Fix aggregates export to html.

## 0.44 [#206](https://github.com/openfisca/openfisca-survey-manager/pull/206)

* New feature
  - Ability to export aggregates to html.

## 0.43 [#135](https://github.com/openfisca/openfisca-survey-manager/pull/135)

* New feature
  - Introduce aggregates.

### 0.42.3 [#189](https://github.com/openfisca/openfisca-survey-manager/pull/189)

* Technical changes
  - Accept categorical columns in input data frames to initialize Enum variables.

### 0.42.2 [#204](https://github.com/openfisca/openfisca-survey-manager/pull/204)

* Technical changes
  - Add on sub-periods when creating a quantile on a larger period

### 0.42.1 [#200](https://github.com/openfisca/openfisca-survey-manager/pull/200)

* Bug fix
  - Let numpy dependence come from openfisca-core

### 0.42.0 [#198](https://github.com/openfisca/openfisca-survey-manager/pull/198)

* New feature
  - Allow to build collections/surveys from csv files

### 0.41.3 [#196](https://github.com/openfisca/openfisca-survey-manager/pull/196)

* Bug fix
  - Enforce HDF store closing when done

### 0.41.2 [#194](https://github.com/openfisca/openfisca-survey-manager/pull/194)

* Bug fix
  - Enforce us of np.array for weights and filters when computing aggregates

### 0.41.1 [#187](https://github.com/openfisca/openfisca-survey-manager/pull/187)

* Update dependencies
### 0.41.0 [#185](https://github.com/openfisca/openfisca-survey-manager/pull/186)

* New features
  - Add a method to compute quantile
  - Extend the computation of marginal tax rate

### 0.40.1 [#185](https://github.com/openfisca/openfisca-survey-manager/pull/185)

* Technical improvement
  - Introduce weighted option in `compute_aggregate` and `compute_pivot_table`
  - Change `weights` to `alternative_weights` in `compute_aggregate` and `compute_pivot_table`

### 0.40.0 [#184](https://github.com/openfisca/openfisca-survey-manager/pull/184)

* Technical improvement
  - Add weights keyword argument to `compute_aggregate` and `compute_pivot_table`

* Improve documentation
  - Use googl style in docstring
  - Add some docstring

### 0.39.1 [#178](https://github.com/openfisca/openfisca-survey-manager/pull/178)

* Bug fix
  - Fix inflate that inflated twice when baseline_simulation == simulation

### 0.39.0 [#170](https://github.com/openfisca/openfisca-survey-manager/pull/170)

- Add statistical helpers to compute top and bottom shares

### 0.38.3 [#XXX](https://github.com/openfisca/openfisca-survey-manager/pull/XXX)

- Fix _set_used_as_input_variables_by_entity

### 0.38.2 [#162](https://github.com/openfisca/openfisca-survey-manager/pull/162)

- Update `pytables` and `numpy` dependencies

### 0.38.1 [#158](https://github.com/openfisca/openfisca-survey-manager/pull/158)

- Clarify documentation on configuration directory and build-collection command

## 0.38.0 [#156](https://github.com/openfisca/openfisca-survey-manager/pull/156)

* New features
  - Introduce `survey_scenario.generate_performance_data(output_dir)`
    - This generates a performance graph and CSV tables containing details about execution times of OpenFisca formulas

### 0.37.3 [#157](https://github.com/openfisca/openfisca-survey-manager/pull/157)

* Technical changes
  - Add `tables` library to default requirements
* Add documentation for users installing, configuring and running the module for the first time

### 0.37.2 [#155](https://github.com/openfisca/openfisca-survey-manager/pull/155)

* Technical changes
  - Improve error mesage in build_collection (fix previous version)

### 0.37.1 [#154](https://github.com/openfisca/openfisca-survey-manager/pull/154)

* Technical changes
  - Improve error mesage in build_collection

## 0.37.0

* Technical changes
  - Add ignorecase argument to Survey.get_values

### 0.36.3 [#152](https://github.com/openfisca/openfisca-survey-manager/pull/152)

* Technical changes
  - Fix asof for `TaxScale`
  - Use `simulation.get_known_periods` instead of `Holder`'s method in `summariaze_variable`

## 0.36.0 [#152](https://github.com/openfisca/openfisca-survey-manager/pull/152)

* Technical changes
  - Create collections directory when it is missing

### 0.35.2 [#150](https://github.com/openfisca/openfisca-survey-manager/pull/150)

* Technical changes
  - Fix assets inclusion

### 0.35.1 [#149](https://github.com/openfisca/openfisca-survey-manager/pull/149)

* Technical changes
  - Fix deprecation in pandas.
  - Fix stripping of coicop categories

## 0.35 [#148](https://github.com/openfisca/openfisca-survey-manager/pull/148)

* Introduce some functions to deal with coicop nomenclature

## 0.34 [#147](https://github.com/openfisca/openfisca-survey-manager/pull/147)

* Better handling of categorical variables

## 0.33 [#145](https://github.com/openfisca/openfisca-survey-manager/pull/145)

* Convert string-like columns to category and save to HDF files in table mode

### 0.32.1 [#144](https://github.com/openfisca/openfisca-survey-manager/pull/144)

* Fix typo (remove quotes) in inflate

## 0.32 [#143](https://github.com/openfisca/openfisca-survey-manager/pull/143)

* Remove python 2 unicode marks `u"` and `u'`.

## 0.31 [#140](https://github.com/openfisca/openfisca-survey-manager/pull/140)

* Group column dropping since DataFrame.drop is expensive.

### 0.30.1 [#137](https://github.com/openfisca/openfisca-survey-manager/pull/137)

* Fix bug in input data loader

## 0.30.0 [#136](https://github.com/openfisca/openfisca-survey-manager/pull/136)

* Adding description
* Adding function documentation.

## 0.29.0 [#134](https://github.com/openfisca/openfisca-survey-manager/pull/134)

* New features
  - Introduce compute_marginal_tax_rate.

## 0.28.0 [#133](https://github.com/openfisca/openfisca-survey-manager/pull/133)

- Fix _set_used_as_input_variables_by_entity
- Add missing custom_input_data_frame before initializing the data
- Fix entity ids setting

## 0.27.0 [#132](https://github.com/openfisca/openfisca-survey-manager/pull/132)

* Technical changes
  - Fix create_data_frame_by_entity
  - Fix some deprecations

## 0.26.0

* New features
  - Neutralized variables are now correctly handled by summarize_variable
  - Extend testing to doctest

## 0.25.0 [#126](https://github.com/openfisca/openfisca-survey-manager/pull/126)

* New features
  - create_data_frame_by_entity is able to handle expressions for filtering (filter_by can be an expression)
  - This allow compute_aggregate and compute_pivot_table to handle expressions as well for filter_by.

* Deprecations
  - Deprecate helper get_entity
  - Deprecate helper get_weights

## 0.24.0 [#127](https://github.com/openfisca/openfisca-survey-manager/pull/127)

* Fix a bug in create_data_frame_by_entity

## 0.23.0 [#124](https://github.com/openfisca/openfisca-survey-manager/pull/124)

* Rename weight_column_name_by_entity to weight_variable_by_entity

## 0.22.0 [#123](https://github.com/openfisca/openfisca-survey-manager/pull/123)

* Add github templates

## 0.21.0 [#122](https://github.com/openfisca/openfisca-survey-manager/pull/122)

* Use SimulationBuilder.join_with_persons to initialize entites

## 0.20.0 [#120](https://github.com/openfisca/openfisca-survey-manager/pull/120)

* Adapt to SimulatioBuilder shipping with openfisa-core v34

### 0.19.1 [#107](https://github.com/openfisca/openfisca-survey-manager/pull/107)

* Fix `set_table_in_survey`

## 0.19.0 [#103](https://github.com/openfisca/openfisca-survey-manager/pull/103)

* Add a `--path PATH` option to `build-collection`

### 0.18.5 [#101](https://github.com/openfisca/openfisca-survey-manager/pull/101)

* Add documentation to `init_from_data`
* Split setters to gain readability

### 0.18.4

* Add badges to help and reassure users/contributors

### 0.18.3

* Update `setup.py` with missing dependencies

### 0.18.2

* Incrementally fixing Calibration

### 0.18.1

* Lower version for pandas dependency

## 0.18.0

* Add a way of creating a raw_data.ini file on Google Colab

### 0.17.5

* Add pyxdg as a core dependency

### 0.17.4

* Fix config.ini initialisation
* Remove ptyhon2 tests

### 0.17.3

* Update MANIFEST.in

### 0.17.2

* Minor change in dependencies to allow more flexibility and use in Binder

### 0.17.1

* Minor Python 2/3 compatibility string issue fixed

## 0.17

* Fix, test and document calmar

### 0.16.5

* Fix asof
* Clean Makefile
* Clean style

### 0.16.4

* Use `simulation.delete_arrays` introduced by openfisca-core version 24.10.0

### 0.16.2, 0.16.3

* Add stata file conversion helper for survey scenarios

### 0.16.1

* Rename test_random_data_generator method to create_randomly_initialized_survey_scenario
* Improve doc tests
* use pytest instead of nosetest

## 0.16.0

* Provide summarize_variable for enums

### 0.15.3

* Fix asof

### 0.15.2

* Test tagging

### 0.15.1

* Remove travis config file

## 0.15.0

* openfisca-survey-manager can be used with both python 2 and 3

### 0.14.2

* Use `simulation.set_input` introduced by openfisca-core version 24.5.0

### 0.14.1

* Use [weightedcalcs](https://github.com/jsvine/weightedcalcs) to compute quantiles

## 0.14.0

* Introduce new tools: `asof` extract from any tax_benefit_system its variables and parameters as of some date

## 0.13.0

* Introduce new option : add the `count_non_zero` value in the `aggfunc` argument of `compute_aggregate`

## 0.12

* Introduce new `SurveyScenario` methods:
  - dump_simulations: dumps the `survey_scenario simulations
  - restore_simulations: retores previously dumped `survey_scenario simulations

### 0.11.1

* Fix travis tests

## 0.11.0

* Add legislation parameters inflator

### 0.10.1

* Cleaner checks for travis use

### 0.10

* Migrate to a new method to pass data to SurveyScenario

### 0.9.10

* Add a difference argument for compute_aggregate (fixes #45)

### 0.9.9

* Add `trace` and `debug` attributes to `AbstractSurveyScenario` to use with `new_simulation`

### 0.9.8

* Create directory for config templates files

### 0.9.7

* Remove unused imports

### 0.9.6

* Add a Quantile class inheriting for Variable

### 0.9.5

* Pandas deprecates the use of sort_index for sort_values
* Numpy [deprecates use of np.float with issubdtype](https://github.com/numpy/numpy/pull/9505)

### 0.9.4

* Fix bug when initialising mono-entity (person-only) TaxBenefitSystem

### 0.9.3

* Fix difference pivot_table computation
* Clarify code (use variable instead of column) and add some doctring

### 0.9.2

* Hack to custom default_config_files_diretory at CASD when using taxipp

## 0.9.0

* Migrate to openfisca-core v20 syntax
* Fix a bug in `create_data_frame_by_entity`

### 0.8.13

* Migrate to openfisca-core v14.1.2 syntax

### 0.8.12

* Fix a bug resulting from pandas [v0.20 pivot_table fix](https://github.com/pandas-dev/pandas/pull/13554)

### 0.8.11

* Decrease logs verbosity by starting using the DEBUG level more often

### 0.8.10

* Fix a bug in `compute_pivot_table` which was no more able to compute non-difference pivot-table

### 0.8.9

* Fix a bug when variables are missing form the tax and benefit system in `create_entity_by_dataframe`

### 0.8.8

* Improve handling of difference option in `create_entity_by_dataframe`

### 0.8.7

* Improve `create_entity_by_dataframe` by adding `expressions` and `merge` options and enhancing `filter_by`

### 0.8.4

* Fix `summarize_variable` when dealing with neutralized variables

### 0.8.3

* Add humanize to dependencies

### 0.8.2

* Fix a bug when `output_cache` is unset

### 0.8.1

* Add automatic push to PyPi

## 0.8.0

* Improve `compute_aggregates` and `compute_pivot_table`

### 0.6.1

* Fix `config_files_directory` default in utils

### 0.6.0

* Adapat to new syntax (progressive elimination of `entity_key_plural`)

### 0.5.2

* Fix path of entry point build-collection
* Add entry point build-collection

### 0.5.1

* Fix tagging

## 0.5

* Create Changelog.md
* Check version and changelog when pushing

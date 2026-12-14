#!/usr/bin/env bash
# Run the test suite of OpenFisca-Survey-Manager 6.7.1 against this compatibility package.
#
#   tools/run_6_7_1_tests.sh /path/to/survey-manager-checkout [python]
#
# The 6.7.1 tests (openfisca_survey_manager/tests and policy/tests, origin/master) are copied next to a
# copy of the shim package in a temporary directory, so the working trees are left untouched.
# Known differences: test_read_sas needs the `sas` extra; test_summarize_variable_log_output
# listens to the `openfisca_survey_manager.policy.simulations` logger (logs now come from
# `openfisca_policy.simulations`).
set -euo pipefail
repository=${1:?survey-manager checkout}
python=${2:-python}
here=$(cd "$(dirname "$0")/.." && pwd)
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
cp -r "$here/openfisca_survey_manager" "$work/"
git -C "$repository" archive origin/master openfisca_survey_manager/tests openfisca_survey_manager/policy/tests | tar -x -C "$work"
cd "$work"
PYTHONPATH="$work" "$python" -m pytest -q --tb=line -p no:warnings -p no:cacheprovider \
  openfisca_survey_manager/tests openfisca_survey_manager/policy/tests

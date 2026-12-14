all: test

uninstall:
	pip freeze | grep -v "^-e" | sed "s/@.*//" | xargs pip uninstall -y

clean:
	rm -rf build dist
	find . -name '*.pyc' -exec rm \{\} \;

deps:
	pip install build twine
	@# TEMPORARY until OpenFisca-Data-Manager and OpenFisca-Policy are on PyPI (remove before releasing 7.0.0).
	pip install "OpenFisca-Data-Manager @ git+https://github.com/openfisca/openfisca-data-manager.git@main" "OpenFisca-Policy @ git+https://github.com/openfisca/openfisca-policy.git@main"

install: deps
	@# Install OpenFisca-Survey-Manager for development.
	@# `make install` installs the editable version of OpenFisca-Survey-Manager.
	@# This allows contributors to test as they code.
	pip install --editable .[dev]

build: clean deps
	@# Install OpenFisca-Survey-Manager for deployment and publishing.
	@# `make build` allows us to be be sure tests are run against the packaged version
	@# of OpenFisca-Survey-Manager, the same we put in the hands of users and reusers.
	python -m build
	pip uninstall --yes OpenFisca-Survey-Manager
	find dist -name "*.whl" -exec pip install {}[dev] \;

check-syntax-errors:
	python -m compileall -q .

format-style:
	ruff check --select I --fix .
	ruff format .

check-style:
	ruff check .

test: clean check-syntax-errors check-style
	pytest

freeze-surface:
	@# Regenerate tests/data/surface_6_7_1.json; needs a Python where OpenFisca-Survey-Manager 6.7.1 is importable
	@# and its source tree in $(SM_6_7_1_SOURCE) (see tools/freeze_surface.py).
	python tools/freeze_surface.py $(SM_6_7_1_SOURCE) > tests/data/surface_6_7_1.json

# Testing and Validation

## Initial release verification

Local verification performed on 28 December 2026
using Windows and Python 3.14.2.

| Metric | Result |
|---|---:|
| Automated tests passed | 261 of 261 |
| Analytical benchmarks included | 28 |
| Scientific modules | 10 |
| Executable statements | 752 |
| Covered statements | 751 |
| Calculated statement coverage | 99.87% |
| Configured coverage target | 95% |

The coverage tool displayed 99% in its integer summary.

## Reproduce the tests

```console
python -m pytest
python -m pytest --cov=astra_x_core --cov-report=term-missing -q
python -m ruff check src tests automation examples
```

## Continuous integration

The repository configures verification across Windows and Ubuntu
with Python 3.11, 3.12, 3.13 and 3.14.

## Source and wheel verification on the main branch

From a clean checkout with development dependencies installed, use a fresh
output directory (the checks expect one wheel and one source archive):

```console
python -m build --outdir dist/review
python -m twine check --strict dist/review/*
python tests/package_smoke.py dist/review
```

The smoke check inspects source archive contents and installs the wheel
without dependencies in a temporary isolated environment. It checks public
module imports, metadata, dependency integrity and analytical benchmarks.
CI also runs the reproducible photometry example. These checks do not
publish a package or modify an existing release.

## Distribution verification

The initial wheel and source distribution were published on PyPI,
TestPyPI and GitHub Releases. Installation and imports were
verified locally.

!!! warning "Verification is not scientific certification"
    Passing tests and high statement coverage do not establish
    scientific correctness, complete branch coverage, independent
    observational validation or suitability for operational missions.

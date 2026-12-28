# ASTRA-X Core

[![CI](https://github.com/Mayankawake2008/ASTRA-X-Core/actions/workflows/ci.yml/badge.svg)](https://github.com/Mayankawake2008/ASTRA-X-Core/actions/workflows/ci.yml)
[![Documentation](https://github.com/Mayankawake2008/ASTRA-X-Core/actions/workflows/docs.yml/badge.svg)](https://mayankawake2008.github.io/ASTRA-X-Core/)
[![PyPI](https://img.shields.io/pypi/v/astra-x-core)](https://pypi.org/project/astra-x-core/)
[![Python](https://img.shields.io/badge/Python-3.11%2B-blue)](https://pypi.org/project/astra-x-core/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Development Status](https://img.shields.io/badge/status-pre--alpha-orange)](https://github.com/Mayankawake2008/ASTRA-X-Core/releases)
[![Documentation Website](https://img.shields.io/badge/docs-online-blue)](https://mayankawake2008.github.io/ASTRA-X-Core/)

A lightweight Python toolkit for educational astronomy, exploratory scientific
computing and reproducible numerical analysis.

ASTRA-X Core started as a standalone scientific library derived from Mayank
Awake's ASTRA-X educational project for COSMOTHON Junior 2026. It is intended
for learners and contributors who want transparent calculations, explicit
units, documented assumptions and small reproducible examples without
requiring a large scientific framework.

**Status:** pre-alpha (0.1.0). Educational and exploratory use only. Not
independently peer-reviewed, mission-planning software, or flight-certified.

## Features

| Module | Functionality |
|---|---|
| Constants | Physical constants and astronomical distance conventions |
| Units | Dimension-checked scalar conversion between 31 supported symbols |
| Astronomy | Parallax, magnitude, blackbody luminosity and irradiance |
| Statistics | Descriptive statistics, percentiles, residuals and correlation |
| Uncertainty | Seeded probability sampling and educational parallax propagation |
| Validation | Numerical tolerances and 28 analytical consistency benchmarks |
| Data quality | Missing-value, range and outlier assessment |
| Datasets | Documented synthetic observations and CSV export |
| Evidence and references | Subjective documentation rubric and reference metadata |

## Installation

Install the published package from PyPI:

```console
python -m pip install astra-x-core==0.1.0
```

- [PyPI package](https://pypi.org/project/astra-x-core/)
- [GitHub release v0.1.0](https://github.com/Mayankawake2008/ASTRA-X-Core/releases/tag/v0.1.0)

### Install from source

Python 3.11 or later is required. The core package uses the Python standard
library and has no mandatory third-party runtime dependencies.

Clone or download the repository, open its root in a terminal, and run:

```console
python -m pip install .
```

For development:

```console
python -m pip install -e ".[dev]"
```

Use a virtual environment for development. On Windows, activate it with
`.venv\Scripts\activate`; on macOS/Linux use `source .venv/bin/activate`
after creating it with `python -m venv .venv`.

Version 0.1.0 is published on PyPI and GitHub Releases. The main branch
may contain unreleased changes; see [the changelog](CHANGELOG.md).

## Documentation

The documentation includes installation instructions, API examples,
scientific methodology, validation results and contribution guidelines.

- [Official documentation website](https://mayankawake2008.github.io/ASTRA-X-Core/)
- [Documentation source index](docs/index.md)

To build the documentation locally:

```console
python -m pip install -r requirements-docs.txt
zensical build --config-file mkdocs.yml --strict
```

To preview the documentation locally:

```console
zensical serve --config-file mkdocs.yml
```

## Quick start

```python
from astra_x_core.astronomy import parallax_distance, peak_wavelength
from astra_x_core.constants import ASTRONOMICAL_UNIT, SOLAR_LUMINOSITY
from astra_x_core.astronomy import observed_flux

print(parallax_distance(0.1))  # 10.0 parsecs
print(peak_wavelength(5772) * 1e9)  # about 502 nm
print(observed_flux(SOLAR_LUMINOSITY, ASTRONOMICAL_UNIT))  # about 1361 W/m^2
```

For reproducible use of the uncertainty estimator, explicitly set a seed:

```python
from astra_x_core.uncertainty import parallax_distance_uncertainty

result = parallax_distance_uncertainty(0.1, 0.001, 10000, seed=42)
print(result["nominal_distance_pc"])
print(result["lower_distance_pc"], result["upper_distance_pc"])
```

The interval describes the finite simulated draws under a simplified model;
it is not a calibrated confidence interval for the true stellar distance.

## Scientific examples

ASTRA-X Core provides eight standalone educational examples covering
astronomy, scientific computing, numerical verification and reproducibility.

| Example | Scientific functionality |
|---|---|
| [Stellar astronomy](examples/stellar_demo.py) | Stellar distance, radiation and uncertainty |
| [Data quality](examples/data_quality_demo.py) | Synthetic datasets and outlier detection |
| [Unit conversion](examples/unit_conversion_demo.py) | Physical and astronomical unit conversion |
| [Statistics](examples/statistics_demo.py) | Descriptive statistics and error metrics |
| [Analytical validation](examples/validation_demo.py) | Numerical tolerances and analytical benchmarks |
| [Scientific references](examples/references_demo.py) | Scientific reference management and citation formatting |
| [Evidence assessment](examples/evidence_demo.py) | Evidence and documentation assessment |
| [Reproducible workflow](examples/reproducible_workflow.py) | Seeded photometry, quality checks, convergence and CSV round-trip |

Run the examples from the repository root after installing the package:

```console
python examples/stellar_demo.py
python examples/data_quality_demo.py
python examples/unit_conversion_demo.py
python examples/statistics_demo.py
python examples/validation_demo.py
python examples/references_demo.py
python examples/evidence_demo.py
python examples/reproducible_workflow.py
```

The scientific reference example requires the repository's
[reference catalogue](docs/scientific_references.json).

All examples are intended for educational and exploratory scientific
computing. Successful execution does not establish independent
scientific validation or operational suitability.

## Scientific methodology
See [scientific methodology](docs/scientific_methodology.md) for equations,
units, source mapping and limitations, and
[scientific references](docs/scientific_references.json) for the
machine-readable bibliography. The [API guide](docs/api.md) gives additional
examples.

The library uses approximate and nominal quantities where appropriate.
Its benchmark results and test coverage are software verification, not
independent observational validation. Built-in catalogues are synthetic.
The evidence scores are subjective and not scientific certification.

## Verification and maintenance

```console
python -m pytest
python -m pytest tests --cov=astra_x_core --cov-report=term-missing -q
python -m ruff check src tests automation examples
python -m ruff format --check src tests automation examples
```

The project includes a local, approval-driven automation controller:
[automation guide](docs/automation.md). Its review digest, backups,
rollback and verification reports assist development; they do not sandbox
untrusted Python code. GitHub Actions is configured to run verification on
pushes and pull requests.

## Contributing

Start with [CONTRIBUTING.md](CONTRIBUTING.md), the
[scientific methodology](docs/scientific_methodology.md) and
[code of conduct](CODE_OF_CONDUCT.md). Report reproducible problems or
propose changes with clear units, examples and test cases.
See the [development roadmap](docs/roadmap.md) for focused contribution
opportunities and [GitHub Discussions](https://github.com/Mayankawake2008/ASTRA-X-Core/discussions)
for proposals. See [SECURITY.md](SECURITY.md) for reporting security issues.

## License and citation

Licensed under the [MIT License](LICENSE). For citation metadata, see
[CITATION.cff](CITATION.cff). Maintainer: Mayank Awake.

This is an independent educational project. References to NIST, IAU,
NASA and other organizations identify scientific sources; they do not
imply affiliation, approval, or endorsement.

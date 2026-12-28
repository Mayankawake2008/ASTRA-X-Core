# Changelog

## Unreleased

- Improve floating-point robustness in the median and RMSE, and reject
  non-finite residuals, data ranges and outlier results.
- Add focused numerical regressions and a reproducible synthetic
  photometry workflow with a temporary CSV round-trip.
- Add package project URLs, include documentation build files in source
  distributions, and verify freshly installed wheels in CI.
- Add a development roadmap and scientific-review issue template.
- Integrate the seven earlier educational examples and the documentation
  website on the main branch.

These changes have not been published as a new PyPI or GitHub release.

## 0.1.0 - 2026-12-28 - Initial pre-alpha release

- Added the scientific constants, unit conversion, astronomy, statistics,
  uncertainty, validation, evidence, reference, data quality and synthetic
  dataset modules.
- Added analytical consistency checks and regression tests.
- Added a reviewed local development automation controller and backup,
  rollback and verification reporting.
- Documented scientific assumptions, sources and limitations.
- Added educational examples, open-source contribution documentation and
  continuous-integration configuration.

Version 0.1.0 was published on 28 December 2026.

- [GitHub release](https://github.com/Mayankawake2008/ASTRA-X-Core/releases/tag/v0.1.0)
- [PyPI distribution](https://pypi.org/project/astra-x-core/0.1.0/)
- [TestPyPI distribution](https://test.pypi.org/project/astra-x-core/0.1.0/)

Local release verification recorded 261 passing automated tests
and 28 analytical consistency benchmarks.

This release remains pre-alpha and is intended for educational
and exploratory scientific computing, not operational mission decisions.

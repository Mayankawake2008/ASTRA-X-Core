# Contributing to ASTRA-X Core

Contributions that improve numerical correctness, reproducibility, scientific
documentation or usability are welcome.

## Development workflow

1. Fork and clone the repository, then create a short-lived branch.
2. Create and activate a Python 3.11+ virtual environment.
3. Install the package in editable mode: `python -m pip install -e ".[dev]"`.
4. Make focused changes and add or update meaningful tests.
5. Run `python -m pytest`, the scientific coverage check and Ruff checks
   listed in the README.
6. Open a pull request explaining the motivation, implementation, limitations
   and verification results.

For scientific changes, include equations, dimensional conventions, input
ranges, source editions and any uncertainty assumptions. Prefer checks against
known analytical values or independent references. Do not present test
coverage as evidence of scientific validity. Document any changed behavior.

AI-assisted contributions are welcome when the contributor has reviewed the
code, can explain the scientific and engineering decisions, and has verified
the proposed changes. Do not upload credentials, private data, proprietary
code or unlicensed source material. All contributions must be compatible
with the repository's license; submit only material you are authorized to
license.

## Finding a first contribution

Start with the [development roadmap](docs/roadmap.md). A small,
reproducible regression test, a corrected example or a documented
comparison against an independent reference can be valuable. Check the
existing issues or [discussions](https://github.com/Mayankawake2008/ASTRA-X-Core/discussions)
before starting a larger change. For scientific comparisons, use the
scientific review issue template and report source versions, units,
assumptions and a justified tolerance.

## Reporting bugs

Include the Python version, operating system, package version or commit,
a minimal reproducible example, expected behavior, actual behavior and the
justification for your expected scientific result. For a possible security
issue, follow SECURITY.md rather than posting sensitive details.

## Project scope

The project prioritizes educational scalar science and reproducible,
well-documented functions. It is not a replacement for certified aerospace
or mission-planning software. Larger proposals should be discussed before
implementation.

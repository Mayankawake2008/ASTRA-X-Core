# Development roadmap

ASTRA-X Core is an educational, pre-alpha scientific library. This roadmap
describes planned work, not promises of scientific certification or release dates.

## Current foundation

- Public MIT-licensed Python source, initial PyPI and GitHub release.
- Scalar scientific APIs, synthetic examples and documented limitations.
- Automated regression tests, analytical benchmarks and CI.
- Public issue tracking, discussions and contribution guidelines.

The published v0.1.0 release is separate from unreleased improvements on
the main branch. Consult the [release history](changelog.md) for the distinction.

## Near-term priorities

| Priority | Contribution | Completion evidence |
|---|---|---|
| Numerical robustness | Reproduce and fix a finite-input calculation that overflows or loses precision | Minimal regression test with a justified expected value |
| Scientific comparisons | Compare a documented API against an independently implemented equation or reference software | Source and version, units, assumptions, tolerance, and reproducible results |
| Education | Add or improve a compact example with explicit units and limitations | Runnable example and clear interpretation |
| Packaging | Check a fresh wheel installation and source archive | Isolated installation, imports and package metadata checks |
| Documentation | Correct an inconsistency or clarify an assumption | Reviewed change with an example or citation |

See [contributing](contributing.md) and the
[issue tracker](https://github.com/Mayankawake2008/ASTRA-X-Core/issues)
before starting substantial work. For an uncertain proposal, start a
[GitHub Discussion](https://github.com/Mayankawake2008/ASTRA-X-Core/discussions).
Use the scientific review issue template to document reproducible comparisons.

## Longer-term work (not yet implemented)

- Independent comparisons against established scientific libraries and references.
- Carefully reviewed observational data examples with provenance and licensing.
- Broader numerical domains and uncertainty models, only with explicit
  assumptions, independent references and regression tests.
- Release preparation after review of the accumulated changes.

Adoption, scientific peer review, and independent validation require
participation by real users and reviewers. Automated test counts, benchmarks,
reference metadata and repository popularity do not establish those outcomes.

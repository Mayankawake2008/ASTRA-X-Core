# Quick Start

## Stellar distance

```python
from astra_x_core.astronomy import parallax_distance

print(parallax_distance(0.1))
```

Expected result: 10.0 parsecs.

## Blackbody peak wavelength

```python
from astra_x_core.astronomy import peak_wavelength

print(peak_wavelength(5772) * 1e9)
```

Expected result: approximately 502 nanometres.

## Solar irradiance

```python
from astra_x_core.constants import ASTRONOMICAL_UNIT, SOLAR_LUMINOSITY
from astra_x_core.astronomy import observed_flux

print(observed_flux(SOLAR_LUMINOSITY, ASTRONOMICAL_UNIT))
```

Expected result: approximately 1361 W/m^2.

## Uncertainty propagation

```python
from astra_x_core.uncertainty import parallax_distance_uncertainty

result = parallax_distance_uncertainty(
    0.1, 0.001, 10000, seed=42
)

print(result["nominal_distance_pc"])
print(result["lower_distance_pc"], result["upper_distance_pc"])
```

The simulated interval is not a calibrated confidence interval
for the true stellar distance.

## Standalone scientific examples

ASTRA-X Core provides eight runnable Python examples for educational
astronomy, scientific computing and reproducible numerical analysis.

### Available examples

| Example | Scientific topics |
|---|---|
| Stellar astronomy | Parallax, blackbody radiation and uncertainty |
| Data quality | Synthetic observations and outlier detection |
| Unit conversion | Physical and astronomical units |
| Statistics | Descriptive statistics and mean absolute error |
| Analytical validation | Numerical tolerances and analytical benchmarks |
| Scientific references | Reference catalogue and citation formatting |
| Evidence assessment | Documentation completeness and weighted evidence rubric |
| Reproducible workflow | Seeded photometry, quality checks, convergence and CSV round-trip |

### Running the examples

Clone or download the ASTRA-X Core repository and install the package.
Run the following commands from the repository root:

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

The scientific reference example requires the repository's reference
catalogue at `docs/scientific_references.json`.

### Expected results

| Example | Illustrative result |
|---|---|
| Stellar astronomy | Distance of 10 pc and peak wavelength near 502 nm |
| Data quality | Potential outlier at index 7 |
| Unit conversion | 1 AU equals 149,597,870.7 km |
| Statistics | Mean of 10.0 and mean absolute error of 0.12 |
| Analytical validation | 28 analytical benchmarks passed |
| Scientific references | 19 registered scientific references |
| Evidence assessment | Hypothetical weighted score of 69.50/100 |
| Reproducible workflow | 100 synthetic observations survive a CSV round-trip |

### Reproducibility checklist

The reproducible workflow prints a JSON report recording the package version,
Python version, seed, measurement assumptions, quality flags and convergence
checkpoints. It writes CSV to a temporary directory and verifies a round-trip
before removing the temporary files. Keep the seed and input parameters
when comparing results; exact draws may differ across Python versions.

### Scientific limitations

- Synthetic observations are not real observational measurements.
- Analytical benchmark agreement does not establish independent validation.
- Evidence scores are hypothetical and evaluator-supplied.
- Documentation completeness does not prove scientific correctness.
- These examples are not intended for operational or flight-certified use.

[Browse all scientific example source files on GitHub](https://github.com/Mayankawake2008/ASTRA-X-Core/tree/main/examples).

See the [API guide](api.md) and
[scientific methodology](scientific_methodology.md).

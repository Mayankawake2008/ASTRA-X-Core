# API guide

ASTRA-X Core exposes small scalar functions through its subpackages. Import
from public subpackage entry points instead of private implementation
modules. For physical assumptions and formula definitions, see
[scientific methodology](scientific_methodology.md).

## Unit conversion

```python
from astra_x_core.units import convert, convert_to_si, supported_units

assert convert(5, "km", "m") == 5000
assert convert_to_si(2, "h") == (7200.0, "s")
print(supported_units())
```

Unit names are case-sensitive. Incompatible dimensions are rejected.

## Stellar distance and radiation

```python
from astra_x_core.astronomy import distance_modulus, absolute_magnitude

assert distance_modulus(100) == 5
assert absolute_magnitude(10, 100) == 5
```

Distances for magnitude functions are in parsecs. Radiation functions accept
SI units: metres, watts and kelvins. These are idealized calculations.

## Statistics

```python
from astra_x_core.statistics import summarize, mean_absolute_error

summary = summarize([1, 2, 3, 4, 5])
assert summary["mean"] == 3
assert mean_absolute_error([1, 2], [2, 3]) == 1
```

Sample variance and standard deviation use the sample convention by default.
Percentiles use linear interpolation. Datasets must contain finite real
numbers; boolean values are not accepted as measurements. The unreleased
main-branch improvements scale RMSE before squaring, avoid overflowing
the median's middle-pair average, and reject non-finite residuals, data
ranges and outlier bounds or scores. Extreme inputs can still exceed the
floating-point range; full-range numerical robustness is not claimed.

## Uncertainty

```python
from astra_x_core.uncertainty import normal_samples, convergence_analysis

samples = normal_samples(100, 5, 1000, seed=42)
checkpoints = convergence_analysis(samples, [10, 100, 1000])
print(checkpoints[-1]["mean"])
```

Preserve the seed, distribution settings and Python version. Checkpoints
summarize prefixes and do not prove convergence or model correctness.

## Data quality and datasets

```python
from astra_x_core.datasets import load_dataset, generate_photometric_dataset
from astra_x_core.data_quality import detect_iqr_outliers

data = load_dataset("outlier_example")
assert data["synthetic"]
print(detect_iqr_outliers(data["values"])["outlier_indices"])

photometry = generate_photometric_dataset(10, 0.02, 100, seed=42)
print(photometry["sample_count"])
```

Use `export_dataset_csv(dataset, path)` to export numerical examples.
Existing files are not overwritten by that function. Outlier flags are
not proof of measurement errors, and the generated data are synthetic.

## Validation

```python
from astra_x_core.validation import validate_result, benchmark_summary

assert validate_result(10.01, 10, relative_tolerance=0.002)["passed"]
print(benchmark_summary()["status"])
```

Tolerance selection is an explicit caller responsibility. Zero references
require absolute tolerance; relative error is undefined in that case.

## Evidence and scientific references

```python
from astra_x_core.evidence import assess_completeness
from astra_x_core.references import ReferenceRegistry, format_citation

print(assess_completeness({"title": "Example"})["missing_fields"])
registry = ReferenceRegistry.from_json("docs/scientific_references.json")
print(format_citation(registry.get("IAU-2015-B3")))
```

Run the last example from the repository root. The reference catalogue is
documentation rather than installed package data. Metadata validation,
documentation completeness and weighted evidence grades do not establish
source authenticity or scientific validity.

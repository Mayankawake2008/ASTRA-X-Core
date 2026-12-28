# Scientific methodology and limitations

ASTRA-X Core 0.1.0 is a pre-alpha, dependency-free Python toolkit for educational
astronomy and exploratory scientific computation. This is a source-based
technical audit of the implemented models, not independent peer review,
experimental validation, a mission-design system, or flight certification.

Audit date: 2026-12-27. Reference IDs below correspond to
[scientific_references.json](scientific_references.json). The reference records
identify consulted standards, literature, documentation and fact sheets; they
are not claims that those organizations endorse this software.

## 1. Constants and units

All physical and astronomical constants are scalar values in SI units unless
otherwise indicated. Values described as exact are exact definitions or
conversion factors, not assertions of infinite floating-point precision.

| Code constant | Value and unit | Status | Reference ID |
|---|---|---|---|
| SPEED_OF_LIGHT | 299792458 m/s | Exact SI definition | CODATA-2022 |
| GRAVITATIONAL_CONSTANT | 6.67430e-11 m^3 kg^-1 s^-2 | Measured; standard uncertainty 0.00015e-11 | CODATA-2022 |
| PLANCK_CONSTANT | 6.62607015e-34 J s | Exact SI definition | CODATA-2022 |
| BOLTZMANN_CONSTANT | 1.380649e-23 J/K | Exact SI definition | CODATA-2022 |
| AVOGADRO_CONSTANT | 6.02214076e23 mol^-1 | Exact SI definition | CODATA-2022 |
| ELEMENTARY_CHARGE | 1.602176634e-19 C | Exact SI definition | CODATA-2022 |
| STANDARD_GRAVITY | 9.80665 m/s^2 | Exact conventional reference, not local gravity | NIST-GN |
| STEFAN_BOLTZMANN_CONSTANT | 5.670374419e-8 W m^-2 K^-4 | Rounded representation of exact derived constant | CODATA-2022 |
| WIEN_DISPLACEMENT_CONSTANT | 2.897771955e-3 m K | Rounded wavelength-domain constant | CODATA-2022 |
| ASTRONOMICAL_UNIT | 149597870700 m | Exact length convention | IAU-2012-B2 |
| JULIAN_YEAR | 31557600 s | 365.25 days of 86400 s | JPL-ASTRO |
| LIGHT_YEAR | 9460730472580800 m | Speed of light times Julian year | CODATA-2022, JPL-ASTRO |
| PARSEC | 3.085677581491367e16 m | Rounded value of (648000/pi) au | IAU-2015 |
| SOLAR_RADIUS | 6.957e8 m | Nominal conversion factor | IAU-2015-B3 |
| SOLAR_LUMINOSITY | 3.828e26 W | Nominal conversion factor | IAU-2015-B3 |
| EARTH_MEAN_RADIUS | 6371000 m | Approximate volumetric mean | NASA-MARS |
| MOON_MEAN_RADIUS | 1737400 m | Approximate volumetric mean | NASA-MOON |
| MARS_MEAN_RADIUS | 3389500 m | Approximate volumetric mean | NASA-MARS |

The central values match the referenced precision; this package does not
automatically propagate uncertainties in constants. In particular, G is not
exact. Nominal solar quantities are conventional scaling factors, not precise
instantaneous observations. Mean planetary radii do not represent local
topography or equatorial/polar geometry.

The unit API supports a finite set of case-sensitive symbols, including `AU`
(the API spelling for the IAU convention `au`) and `yr` (Julian year, not a
calendar or sidereal year). Conversion uses compatible physical dimensions:
value * (source SI factor / destination SI factor). The library does not
parse arbitrary compound units, convert affine temperatures, or attach units
to each numerical value. Users must supply the documented units.

## 2. Astronomical distance and stellar radiation

| Function | Formula | Inputs | Output |
|---|---|---|---|
| parallax_distance | d = 1/p | p in arcsec, positive | pc |
| distance_modulus | mu = 5 log10(d) - 5 | d in pc, positive | mag |
| distance_from_modulus | d = 10^((mu+5)/5) | mu in mag | pc |
| absolute_magnitude | M = m - mu | apparent m; distance in pc | mag |
| apparent_magnitude | m = M + mu | absolute M; distance in pc | mag |
| stellar_luminosity | L = 4 pi R^2 sigma T^4 | radius in m; T in K | W |
| observed_flux | F = L/(4 pi d^2) | L in W; d in m | W/m^2 |
| blackbody_surface_flux | F = sigma T^4 | T in K | W/m^2 |
| peak_wavelength | lambda_max = b/T | T in K | m |

References: OPENSTAX-PARALLAX, SWIN-MAGNITUDE, OPENSTAX-RADIATION,
OPENSTAX-BRIGHTNESS, CODATA-2022.

The inverse-parallax distance is an educational point estimate, not a general
statistical distance estimator. It requires a positive parallax and assumes
the conventional parsec relationship. Distance modulus assumes matched
photometric passbands, neglects extinction and is intended for Euclidean
stellar distance exercises, not cosmological distance inference.

Radiation models use ideal blackbody emission, a spherical emitter,
isotropic propagation through transparent space and bolometric power where
appropriate. They do not model spectra with absorption lines, atmospheric
extinction, anisotropic radiation or stellar atmosphere structure. Wien's
peak refers to the spectrum expressed per unit wavelength, not the peak of
a spectrum expressed per unit frequency.

These calculations use ordinary floating-point arithmetic. Positive
distance, luminosity, flux and peak-wavelength results are rejected if they
collapse to zero or become non-finite. Extreme inputs may still fail because
intermediate operations overflow or underflow. Arbitrary-precision,
interval arithmetic and full-range numerical robustness are not provided.

## 3. Statistics and numerical validation

Most descriptive statistics use Python's standard-library statistics module
(PYTHON-STATS). Sample variance uses denominator n-1 and population variance
uses n. Sample standard deviation and standard error require at least two
observations; in a one-value summary those fields are explicitly null.
Standard error s/sqrt(n) assumes independent observations; it is not a
general uncertainty estimator for correlated or systematic data.

Percentiles use linear interpolation at zero-based rank (n-1)q/100,
corresponding to type 7 for nonempty samples (R-QUANTILE). This convention
should be recorded when comparing results with other software.

MAE, MSE and RMSE describe paired residuals; Pearson correlation describes
linear association, not causation. Correlation is undefined for fewer than
two observations or a constant variable.

In the unreleased main branch, RMSE scales the finite absolute residuals
by their maximum before squaring and rescales the root. This avoids
unnecessary squaring overflow or underflow when the root is representable.
The median avoids overflow in a representable even-sample midpoint.
Non-finite residuals, data ranges, IQR bounds and Z-scores are rejected.
These are floating-point robustness improvements, not new scientific models.
Some other extreme inputs (including unrepresentable variances or MSE)
may still fail; arbitrary-precision arithmetic is not provided.

For calculated value x and reference r, absolute error is |x-r|. Relative
error is |x-r|/|r| when r is nonzero; percentage error is 100 times relative
error. The numerical comparison passes when

```text
abs(x - r) <= max(absolute_tolerance, relative_tolerance * abs(r))
```

With a zero reference, the reported relative and percentage errors are
null and an absolute tolerance controls comparison. A PASS depends on the
chosen reference and tolerances, not on empirical validation.

## 4. Monte Carlo sampling and uncertainty

Uniform, Gaussian and triangular sampling use a local Python pseudorandom
generator, with integer seed support and up to 1,000,000 samples.
Record the library version, Python version, distribution parameters,
sample count and seed for reproducibility. Do not assume identical results
across all Python versions (PYTHON-RANDOM).

The educational parallax model draws samples from a normal distribution
centered on the measured parallax with its supplied standard deviation,
then transforms each draw by 1/p. It only accepts positive measured
parallax, fractional uncertainty <=10%, and sample counts of at least two.
It rejects a run containing any nonpositive parallax sample.

The 10% restriction is a conservative project design choice, not a universal
scientific validity threshold derived from the cited literature. For small
fractional errors, the first-order uncertainty scale is sigma_p/p^2 pc.
The reported sample mean, median and standard deviation describe the finite
simulated draws. The reported interval is an empirical equal-tailed
percentile interval; it is not a calibrated confidence interval or a
Bayesian credible interval for the true distance. Reciprocals of Gaussian
draws can be very sensitive near zero; population moments need not be well
defined. This algorithm does not solve the astrometric inference problem,
model parallax zero-point offsets, account for selection effects, or use a
distance prior. For noisy and nonpositive measured parallaxes, consult
BAILER-JONES-2015.

Convergence analysis uses Welford's running mean and variance algorithm
(WELFORD-1962). Checkpoints describe successive prefixes of the sampled
sequence. Apparent stability at a checkpoint is not proof that a model
is correct or that a Monte Carlo estimate has converged.

## 5. Data quality, evidence and references

The data quality functions detect missing values (None), invalid types,
non-finite values, range violations and repeated finite values.
Completeness measures nonmissing entries, not correctness.
Duplicate flags may overlap with range violations, and valid repeated
measurements are not excluded from summary statistics. Data are not
automatically imputed, cleaned or removed.

IQR flags observations beyond Q1 - k*IQR and Q3 + k*IQR (default k=1.5).
Z-score detection divides deviations by the population standard deviation
(default threshold 3); constant datasets produce zero scores by project
convention. These are exploratory flags, not confirmation that observations
are erroneous. Small samples, skewed distributions and masking can distort
outlier detection (NIST-BOXPLOT, NIST-OUTLIERS). The NIST z-score discussion
uses sample standard deviation; this implementation intentionally uses
population standard deviation.

The evidence rubric has project-defined weights: credibility 25%,
methodological transparency 25%, reproducibility 20%, independent
validation 20% and documentation completeness 10%. All scores are supplied
by the evaluator, not inferred from a publication or a scientific database.
The grade labels and weights are heuristic and have not been empirically
calibrated. A complete record contains the required nonblank text fields;
that does not prove the statements are correct.

The reference registry stores and formats metadata. DOI and HTTP(S)
validation is a basic syntactic check, not DOI resolution, source quality
verification or scientific endorsement. Citation formatting is generic,
not a certified bibliographic style. JSON export can overwrite the named
destination, so choose an unused path when preservation matters.

The built-in datasets and generated photometry are synthetic examples,
not survey measurements. The generator assumes independent Gaussian noise
in magnitudes. It does not simulate instrument response, calibration,
correlated errors or real telescope data. CSV export writes an index,
value and unit and refuses to overwrite an existing file.

## 6. Verification and reproducibility

From the repository root after installing development dependencies:

```console
python -m pytest tests automation/tests -q
python -m pytest tests --cov=astra_x_core --cov-report=term-missing -q
python -m automation.controller execute verification_001.json --approve
```

The 28 built-in analytical benchmarks check numerical agreement with
reference values, including simple closed-form examples and approximate
solar-scale examples. Some benchmark targets derive from the same standards
as the implementation; these are consistency checks, not independent
observational validations.

At the pre-audit checkpoint ef4112d, the Windows Python 3.14.2 run had
252 total passing tests, including 211 scientific tests. The scientific
statement-coverage report showed 740/741 statements executed (99% in the
terminal report). These numbers are historical, not guaranteed for future
commits. Run the commands above to obtain the results for the current code.

High line or branch coverage cannot demonstrate physical model completeness,
parameter validity, absence of systematic errors, or suitability for
engineering decisions. Independent comparison with validated external
software and real observations remains future work.

## 7. Load the reference catalogue

The catalogue is a repository documentation artifact, not packaged data.
Load it from the project root:

```python
from astra_x_core.references import ReferenceRegistry, format_citation

registry = ReferenceRegistry.from_json("docs/scientific_references.json")
print(format_citation(registry.get("IAU-2015-B3")))
```

References should be reviewed when upgrading constants or models. Preserve
the source edition and document any deliberate change in accuracy or scope.

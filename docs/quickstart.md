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

See the [API guide](api.md) and
[scientific methodology](scientific_methodology.md).

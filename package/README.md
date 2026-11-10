# dlcattle

A Python library for Dynamic Life Cycle Assessment (DLCA) of greenhouse gas emissions of live cattle. All calculations operate on **daily time-series data** at the individual animal level, enabling detailed temporal modelling across the animal's lifetime during production.

The emission calculations follow the **2019 Refinement to the 2006 IPCC Guidelines for National Greenhouse Gas Inventories, Volume 4, Chapter 10** and related peer-reviewed literature.

## Installation

```bash
pip install .
```

Requires Python ≥ 3.10.

## Functions

| Module | Function | Description | Source |
|---|---|---|---|
| `enteric` | `IPCC_2019_eq10_21` | Daily enteric CH₄ from gross energy intake, digestibility, NDF content, and lactation status | IPCC (2019) Eq. 10.21, Table 10.12 |
| | `IPCC_2019_eq10_21a` | Daily enteric CH₄ from dry matter intake, digestibility, NDF content, and lactation status | IPCC (2019) Eq. 10.21a, Table 10.12 |
| `intakes` | `TDMI_Huuskonen_2013` | Daily total dry matter intake of growing bulls from live weight and NDF content | Huuskonen et al. (2013) |
| | `gross_energy_intake` | Daily gross energy intake from dry matter intake and energy density of feed | GEI = DMI * GE |
| | `nitrogen_intake` | Daily nitrogen intake from dry matter intake and crude protein content of feed | NI = DMI * CP% / 100 / 6.25 |
| `requirements` | `IPCC_2019_eq10_3` | Daily net energy requirement for maintenance from live weight, gender and lactation status | IPCC (2019) Eq. 10.3, Table 10.4 |
| | `IPCC_2019_eq10_4` | Daily net energy requirement for activity from net energy requirement for maintenance and activity level | IPCC (2019) Eq. 10.4, Table 10.5 |
| | `IPCC_2019_eq10_8` | Daily net energy requirement for lactation from milk yield and fat content | IPCC 2019 Eq. 10.8 |
| | `IPCC_2019_eq10_13` | Average daily net energy requirement for pregnancy from net energy requirement for maintenance | IPCC (2019) Eq. 10.13, Table 10.6 |
| | `IPCC_2019_eq10_16_inverse` | Daily net energy intake for growth from gross energy intake, feed digestibility, and other net energy requirements | IPCC (2019) Eq. 10.16, Eq. 10.14, Eq. 10.15 |
| `excretion` | `IPCC_2019_eq10_31A` | Daily nitrogen excretion from nitrogen intake and retention | IPCC (2019) Eq. 10.31, Eq. 10.33 |
| `manureCH4` | `IPCC_2019_eq10_24` | Daily volatile solid (VS) excretion from gross energy intake and feed quality | IPCC (2019) Eq. 10.24 |
| | `IPCC_2019_eq10_23` | Daily CH₄ from manure management based on gross energy intake and feed quality | IPCC (2019) Eq. 10.23, Tables 10.16a & 10.17 |
| | `IPCC_2019_eq10_23_FI` | Daily CH₄ from manure management using Finnish national methane conversion factors | IPCC (2019) Eq. 10.23, Table 10.16a, FI (2024) Table 5.3-7 |
| `manureN2O` | `IPCC_2019_eq10_25` | Daily direct N₂O from manure management based on nitrogen excretion and nitrogen input | IPCC (2019) Eq. 10.25, Table 10.21 |
| | `IPCC_2019_eq10_28` | Daily indirect N₂O from volatilisation based on nitrogen excretion, manure management system, and nitrogen input | IPCC (2019) Eq. 10.28, Eq. 10.26, Tables 10.22 & 11.3 |
| | `IPCC_2019_eq10_29` | Daily indirect N₂O from leaching based on nitrogen excretion, manure management system, and nitrogen input | IPCC (2019) Eq. 10.29, Eq. 10.27, Tables 10.22 & 11.3 |

## Enums

The library provides enumerations for IPCC classification parameters:

- **`Activity`** — Stall, Pasture, Grazing large areas
- **`ClimateZone`** — Ten IPCC climate zones from IPCC (2019) Table 10.17 (Cool, Boreal, Warm, Tropical variants)
- **`Gender`** — Female, Castrate, Bull
- **`ManureManagementSystem`** — 45 manure management systems combining IPCC (2019) Tables 10.17 and 10.21 (lagoons, digesters, solid storage, composting, pasture, etc. variants)
- **`Region`** — North America, Western Europe, Eastern Europe, Oceania, Other

## Quick example

```python
from dlcattle.enteric import IPCC_2019_eq10_21a

# Daily data for a growing animal over 3 days
dmi = [8.5, 8.7, 8.9]               # Dry matter intake (kg DM/day)
DE_pct = [68.0, 68.0, 68.0]         # Feed digestibility (% DM)
ndf = [None, None, None]            # Neutral detergent fibre content (g/kg DM), not required for non-lactating
is_lactating = [False, False, False]

ch4, method = IPCC_2019_eq10_21a(dmi, DE_pct, is_lactating, ndf)
# ch4: daily enteric CH₄ emissions in kg CH₄/day
```

## Return convention

All public functions return a tuple `(values, method)` where:

- **`values`** — a `list[float | None]` of daily results
- **`method`** — a `str` identifying the equation or model used

## References

- **IPCC (2019).** *2019 Refinement to the 2006 IPCC Guidelines for National Greenhouse Gas Inventories.* Volume 4, Chapter 10: Emissions from Livestock and Manure Management.
- **FI (2024).** *GREENHOUSE GAS EMISSIONS IN FINLAND 1990 to 2022.* National Inventory Document under the UNFCCC.
- **Huuskonen, A., Huhtanen, P. & Joki-Tokola, E. (2013).** The development of a model to predict feed intake by growing cattle. *Livestock Science*, 158(1–3), 74–83. https://doi.org/10.1016/j.livsci.2013.10.005

## License

[MIT](LICENSE)

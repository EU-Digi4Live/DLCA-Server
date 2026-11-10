# Dataset description

This dataset represents nine bulls from a feeding experiment that was carried out in the experimental cattle unit of Natural Resources Institute Finland (Luke) in Ruukki starting in January 2022 and ending in August 2022.

Each animal was fed one of three diets containing different proportions of grass silage, red clover silage, and rolled barley. Their individual daily dry matter intake was measured using a Vytelle feed intake system, and aggregated monthly. The bulls were weighed on two consecutive days at the beginning of the experiment and thereafter approximately every 28 days. Before slaughter they were weighed on two consecutive days. In this dataset, the average weight of the two consecutive days is reported as the beginning and end weight, respectively.

See detailed description of the experimental setup in:

> A. Huuskonen, S. Hietala, M. Pesonen, K. Manni. "Effects of replacing timothy silage by red clover silage on environmental impacts, growth performance and carcass traits of finishing beef bulls". In: Livestock Science 299 (2025), p. 105755. ISSN: 1871-1413. DOI: [https://doi.org/10.1016/j.livsci.2025.105755](https://doi.org/10.1016/j.livsci.2025.105755).

Each bull's greenhouse gas emissions from enteric methane and manure management were estimated using the LCA for Finnish cattle. See details of the method in:

> Sanna Hietala et al. “Environmental life cycle assessment of Finnish beef – cradle-to-farm gate analysis of dairy and beef breed beef production”. In: Agricultural Systems 194 (2021), p. 103250. issn: 0308-521X. doi: https://doi.org/10.1016/j.agsy.2021.103250


## Overview of the data

### Animals

| Bull | Breed | Age, begin | Age, end | Live weight, begin | Live weight, end | Total DMI | Grass silage | Red clover silage | Barley |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | HER | 295 | 529 | 384.5 | 666 | 2461.64 | 0  | 61 | 39 |
| 2 | HER | 254 | 488 | 356   | 759 | 2749.75 | 0  | 61 | 39 |
| 3 | SIM | 237 | 471 | 371   | 826 | 2705.95 | 0  | 61 | 39 |
| 4 | HER | 244 | 478 | 353.5 | 670 | 2212.70 | 30 | 30 | 40 |
| 5 | HER | 261 | 495 | 376   | 765 | 2491.60 | 30 | 30 | 40 |
| 6 | SIM | 262 | 496 | 414.5 | 828 | 2798.15 | 30 | 30 | 40 |
| 7 | HER | 278 | 512 | 325   | 639 | 2178.14 | 61 | 0  | 39 |
| 8 | HER | 273 | 507 | 386   | 772 | 2696.73 | 61 | 0  | 39 |
| 9 | SIM | 269 | 503 | 417.5 | 825 | 2851.16 | 61 | 0  | 39 |

HER = Hereford, SIM = Simmental

### Feeds

| Feed component | Gross energy<br>(MJ/kg DM) | Digestibility<br>(% GE) | Neutral detergent fibre<br>(g/kg DM) | Crude protein<br>(g/kg DM) | Ash<br>(g/kg DM) | Grain content<br>(%) | Emission factor<br>(kg CO2eq/kg DM) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Grass silage      | 18.45255 | 61.5 | 584 | 138 | 75  | 0   | 0.35 |
| Rolled barley     | 18.34250 | 78.9 | 213 | 117 | 29  | 100 | 0.50 |
| Red clover silage | 16.89950 | 56.0 | 505 | 135 | 110 | 0   | 0.20 |

## Data files

| File | Variables |
| --- | --- |
| animals.csv | Animal, gender, birth date, primary breed, ration |
| farm.csv | Manure management system, region, climate zone |
| feeds.csv | Feed id, feed name, feed properties (GE, DE, NDF, CP, ash), grain percentage, emission factor |
| rations.csv | Ration id, ration name, feed percentages (grass silage, red clover silage, barley) |
| emissions.csv | CH4 from enteric fermentation, CH4 from manure management, direct N2O from manure management, indirect N2O from manure management due to volatilisation |

The time series include approximately **monthly** records of:

| File | Variables |
| --- | --- |
| dmi_periods.csv | Animal, date, total dry matter intake since the previous date |
| weights.csv | Animal, date, live weight, carcass weight (only at the end of fattening) |

# Acknowledgements
This work was supported by the European Union’s Horizon Europe Coordination and Support Action [grant number 101134866], project Digi4Live, https://digi4live.eu/.

# License
This dataset is licensed under the **Creative Commons Attribution 4.0 International** (CC BY 4.0) license, which permits sharing and adaptation, provided that appropriate credit is given.

## Citation
Huuskonen, A., Hietala, S., Ryynänen, M., & Pastell, M. (2026). Monthly live weight, dry matter intake, and greenhouse gas emissions of nine bulls during the fattening phase (Version 1.0) [Dataset]. Zenodo. https://doi.org/10.5281/zenodo.24129345
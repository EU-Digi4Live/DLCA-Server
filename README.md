# Dynamic LCA service for calculating daily greenhouse gas emissions from individual cattle

This is a proof-of-concept implementation of Dynamic Life Cycle Assessment of daily greenhouse gas emissions from individual cattle. This repository provides both a **Python calculation library** and a **REST API backend** for computing daily animal-level emissions.

This repository contributes to the development of the Digital Product Passport of cattle in the Digi4Live project.

## Components

### 1. Calculation library — [`package/dlcattle/`](package/dlcattle/)

Pure Python library implementing daily animal-level GHG emission equations based on IPCC 2019 guidelines and peer-reviewed literature. Can be used standalone without the API.

See [package/README.md](package/README.md) for module documentation, function reference, and usage examples.

### 2. FastAPI backend — [`backend/app/`](backend/app/)

Stateless REST API that accepts herd data (animals, weights, feed, rations) and returns daily emissions per animal. Chains the `dlcattle` calculation modules into a complete pipeline.

See [backend/README.md](backend/README.md) for installation, running instructions, endpoint documentation, and a sample request.

### 3. Example dataset — [`example_data/`](example_data/)

Monthly live weight and diet of nine bulls during the fattening phase. The dataset is originally published in Zenodo [1] and copied here for convenience.

See [example_data/README.md](example_data/README.md) for detailed dataset description.


## Requirements

- Docker


## Quick start with Docker
```bash
docker compose up --build
```


# Acknowledgements
This work was supported by the European Union’s Horizon Europe Coordination and Support Action [grant number 101134866], project Digi4Live, https://digi4live.eu/.

# License
The library and backend components are licensed under the MIT license, which permits sharing and adaptation, provided that appropriate credit is given.

The example dataset is originally published in Zenodo [1] under the Creative Commons Attribution 4.0 International (CC BY 4.0) license. It permits sharing and adaptation, provided that appropriate credit is given.

# References
[1] Huuskonen, A., Hietala, S., Ryynänen, M., & Pastell, M. (2026). Monthly live weight, dry matter intake, and greenhouse gas emissions of nine bulls during the fattening phase (Version 1.0) [Dataset]. Zenodo. https://doi.org/10.5281/zenodo.24129345

# DLCA Backend — Dynamic LCA for Cattle GHG Emissions

A stateless FastAPI backend that computes daily greenhouse gas emissions (enteric CH₄, manure CH₄, direct N₂O, indirect N₂O) per animal. Estimation methods are based on IPCC 2019 equations modified for daily animal-level predictions, complemented by a DMI prediction model by Huuskonen et al. 2013.

## Running with Docker (recommended)

Build and start the service with Docker Compose from the repository root:
```bash
docker compose up --build
```

This builds a multi-stage Docker image (Python 3.12) that installs the `dlcattle` library and backend dependencies, then starts uvicorn on port 8000.

The API is then available at `http://localhost:80`.
- **Swagger UI** (interactive docs): http://localhost:80/docs
- **OpenAPI schema**: http://localhost:80/openapi.json

To run in the background:
```bash
docker compose up -d --build
```

To stop:
```bash
docker compose down
```

## Endpoints

### `POST /emissions`

Computes daily GHG emissions for every animal in the herd.

**Request body** — a JSON object with:

| Field | Type | Required | Description |
|---|---|---|---|
| `location` | object | yes | Farm location with `region` and `climateZone` |
| `animals` | array | yes | Animals with weights, breed, gender, optional milking & lactation data |
| `animalSets` | array | yes | Groups assigning animals to a manure management system |
| `feeds` | array | yes | Feed definitions with nutritional properties |
| `rations` | array | yes | Rations referencing feeds with DM-basis percentages |
| `groupFeedings` | array | yes | Dated events assigning a ration to an animal set |
| `methods` | object | no | Override default estimation methods per calculation step |

**Response** — a JSON object with:

| Field | Type | Description |
|---|---|---|
| `results` | array | Per-animal results with `daily_emissions` (including `dmi_kg`) and `warnings` |
| `methods_used` | object | The resolved methods applied (defaults filled in) |

### `GET /methods`

Returns all available estimation methods per calculation step, including which is the default.

## Sample request

```json
{
  "location": {
    "identifier": {"scheme": "test", "id": "farm1"},
    "region": "Western Europe",
    "climateZone": "Boreal Moist"
  },
  "animals": [
    {
      "identifier": {"scheme": "eu.animal", "id": "FI1234567890"},
      "gender": "Male",
      "birthDate": "2024-06-01",
      "primaryBreed": {"scheme": "icar.breed.interbull", "id": "HOL"},
      "weights": [
        {"eventDateTime": "2025-03-01T08:00:00", "weight_kg": 300},
        {"eventDateTime": "2025-03-02T08:00:00", "weight_kg": 301},
        {"eventDateTime": "2025-03-03T08:00:00", "weight_kg": 302},
        {"eventDateTime": "2025-03-04T08:00:00", "weight_kg": 303},
        {"eventDateTime": "2025-03-05T08:00:00", "weight_kg": 304}
      ]
    }
  ],
  "animalSets": [
    {
      "id": "bulls-barn1",
      "members": [{"scheme": "eu.animal", "id": "FI1234567890"}],
      "manureManagementSystem": "Solid storage"
    }
  ],
  "feeds": [
    {
      "id": "grass-silage",
      "name": "Grass silage",
      "properties": [
        {"propertyIdentifier": {"scheme": "icar.org", "id": "GE_MJ_kgDM"}, "value": 18.5},
        {"propertyIdentifier": {"scheme": "icar.org", "id": "DE_pct"}, "value": 78.7},
        {"propertyIdentifier": {"scheme": "icar.org", "id": "NDF_g_kgDM"}, "value": 550},
        {"propertyIdentifier": {"scheme": "icar.org", "id": "CP_g_kgDM"}, "value": 140},
        {"propertyIdentifier": {"scheme": "icar.org", "id": "ash_g_kgDM"}, "value": 80},
        {"propertyIdentifier": {"scheme": "icar.org", "id": "EF_kgCO2e_kgDM"}, "value": 0.35}
      ]
    },
    {
      "id": "barley",
      "name": "Rolled barley",
      "properties": [
        {"propertyIdentifier": {"scheme": "icar.org", "id": "GE_MJ_kgDM"}, "value": 18.3},
        {"propertyIdentifier": {"scheme": "icar.org", "id": "DE_pct"}, "value": 88.8},
        {"propertyIdentifier": {"scheme": "icar.org", "id": "NDF_g_kgDM"}, "value": 200},
        {"propertyIdentifier": {"scheme": "icar.org", "id": "CP_g_kgDM"}, "value": 120},
        {"propertyIdentifier": {"scheme": "icar.org", "id": "ash_g_kgDM"}, "value": 25},
        {"propertyIdentifier": {"scheme": "icar.org", "id": "grain_pct"}, "value": 100},
        {"propertyIdentifier": {"scheme": "icar.org", "id": "EF_kgCO2e_kgDM"}, "value": 0.5}
      ]
    }
  ],
  "rations": [
    {
      "id": "ration-winter",
      "name": "Winter TMR",
      "feeds": [
        {"feedId": "grass-silage", "percentage": 70},
        {"feedId": "barley", "percentage": 30}
      ]
    }
  ],
  "groupFeedings": [
    {"eventDateTime": "2025-02-28T00:00:00", "rationId": "ration-winter", "animalSetId": "bulls-barn1"}
  ]
}
```

## Key constraints

- **At least 2 weight observations** per animal.
- **Every animal must belong to exactly one animal set** (determines manure management system).
- **Required feed properties**: gross energy `GE_MJ_kgDM` (MJ/kg DM), digestible energy `DE_pct` (%), neutral detergent fiber `NDF_g_kgDM` (g/kg DM), crude protein `CP_g_kgDM` (g/kg DM), ash `ash_g_kgDM` (g/kg DM), emission factor `EF_kgCO2e_kgDM` (kg CO₂eq/kg DM). Optional: `grain_pct` (% of DM, 0-100).
- **Ration percentages** are on a DM basis and should sum to 100.
- **DMI prediction** currently only works for growing bulls (Huuskonen et al. 2013). Other animal categories (dairy cows, heifers, castrates) will produce a warning and no emissions. Alternatively, users can provide measured daily DMI values directly via `dailyDMI` on each animal, bypassing model estimation.
- **Optional animal data**: `lactations` (begin/end dates), `pregnancies` (begin/end dates), `dailyMilkingAverages` (yield, protein %, fat %), `dailyDMI` (date + dmi_kg in kg DM/day).

## Project structure

```
LCA-service/
├── backend/
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py            # FastAPI endpoints
│   │   ├── models.py           # Pydantic request/response models
│   │   ├── orchestrator.py     # Calculation pipeline & method registry
│   │   └── requirements.txt    # Backend dependencies (fastapi, uvicorn, pydantic)
│   ├── Dockerfile              # Multi-stage build
│   └── README.md
├── package/
│   ├── dlcattle/               # Calculation library (pure Python, no web deps)
│   │   ├── intakes.py          # DMI prediction
│   │   ├── enteric.py          # Enteric CH₄
│   │   ├── excretion.py        # N excretion
│   │   ├── requirements.py     # Energy requirements (NEm, NEa, NEl, NEp, NEg)
│   │   ├── manureCH4.py        # Manure CH₄
│   │   ├── manureN2O.py        # Direct & indirect N₂O
│   │   └── enums/              # IPCC classification enums
│   └── pyproject.toml
├── docker-compose.yml
└── README.md
```

## License

[MIT](LICENSE)

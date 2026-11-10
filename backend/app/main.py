"""FastAPI application for DLCA — Dynamic LCA of GHG emissions from cattle."""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from app.models import HerdRequest, HerdResponse
from app.orchestrator import calculate_herd_emissions, get_methods_catalogue

app = FastAPI(
    title="DLCA — Dynamic LCA for Cattle GHG Emissions",
    description=(
        "Stateless API that computes daily greenhouse gas emissions "
        "(enteric CH₄, manure CH₄, direct N₂O, indirect N₂O) per animal. "
        "Estimation methods are based on IPCC 2019 equations modified "
        "for daily animal-level predictions, complemented by a DMI "
        "prediction model by Huuskonen et al. 2013."
    ),
    version="0.2.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.post("/emissions", response_model=HerdResponse)
def compute_emissions(herd: HerdRequest) -> HerdResponse:
    """Compute daily GHG emissions for every animal in the herd."""
    try:
        return calculate_herd_emissions(herd)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@app.get("/methods")
def list_methods() -> dict:
    """Return all available estimation methods per calculation step."""
    return get_methods_catalogue()

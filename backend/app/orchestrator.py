"""Orchestrator: chains dlcattle calculation modules to produce daily GHG emissions per animal.

Handles ICAR → IPCC enum mapping, method dispatch, diet aggregation,
and the per-animal calculation pipeline.
"""

from __future__ import annotations

import datetime
import scipy.interpolate
from collections import defaultdict
from typing import Any, Callable

from app.models import (
    DailyEmissions,
    AnimalResponse,
    HerdRequest,
    HerdResponse,
    AnimalResource,
    MethodSelection,
    MethodsUsed,
)

# ---------------------------------------------------------------------------
# dlcattle imports
# ---------------------------------------------------------------------------
from dlcattle.intakes import TDMI_Huuskonen_2013, gross_energy_intake, nitrogen_intake
from dlcattle.enteric import IPCC_2019_eq10_21, IPCC_2019_eq10_21a
from dlcattle.excretion import IPCC_2019_eq10_31A
from dlcattle.requirements import IPCC_2019_eq10_3, IPCC_2019_eq10_4, IPCC_2019_eq10_8, IPCC_2019_eq10_13, IPCC_2019_eq10_16_inverse
from dlcattle.manureCH4 import IPCC_2019_eq10_23, IPCC_2019_eq10_23_FI
from dlcattle.manureN2O import (
    IPCC_2019_eq10_25,
    IPCC_2019_eq10_28,
    IPCC_2019_eq10_29,
)

from dlcattle.enums.IPCC_2019_Ch10_Gender import Gender as IPCCGender
from dlcattle.enums.IPCC_2019_Ch10_Region import Region as IPCCRegion
from dlcattle.enums.IPCC_2019_Ch10_ClimateZone import ClimateZone as IPCCClimateZone
from dlcattle.enums.IPCC_2019_Ch10_ManureManagementSystem import ManureManagementSystem as IPCCMMS
from dlcattle.enums.IPCC_2019_Ch10_Activity import Activity as IPCCActivity


# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

# IPCC 2019 Equation 10.16 default value for energy density of feed
DEFAULT_ENERGY_DENSITY = 18.45  # MJ/kg DM

# ---------------------------------------------------------------------------
# Method registry — single source of truth for /methods and dispatch
# ---------------------------------------------------------------------------

METHOD_REGISTRY: dict[str, dict[str, dict[str, Any]]] = {
    "dmi": {
        "Huuskonen_2013": {
            "callable": TDMI_Huuskonen_2013,
            "description": "Huuskonen et al. (2013) DMI prediction for growing bulls",
            "default": True,
        },
    },
    "n_intake": {
        "nitrogen_intake": {
            "callable": nitrogen_intake,
            "description": "N intake from DMI and crude protein (NI = DMI × CP% / 6.25)",
            "default": True,
        },
    },
    "enteric_ch4": {
        "IPCC_2019_eq10_21a": {
            "callable": IPCC_2019_eq10_21a,
            "description": "IPCC (2019) Eq. 10.21a — modified DMI-based enteric CH₄",
            "default": True,
        },
        "IPCC_2019_eq10_21": {
            "callable": IPCC_2019_eq10_21,
            "description": "IPCC (2019) Eq. 10.21 — gross-energy-based enteric CH₄",
            "default": False,
        },
    },
    "n_excretion": {
        "IPCC_2019_eq10_31A": {
            "callable": IPCC_2019_eq10_31A,
            "description": "IPCC (2019) Eq. 10.31A — N excretion from intake and retention",
            "default": True,
        },
    },
    "manure_ch4": {
        "IPCC_2019_eq10_23": {
            "callable": IPCC_2019_eq10_23,
            "description": "IPCC (2019) Eq. 10.23 — manure CH₄ from volatile solids",
            "default": True,
        },
        "IPCC_2019_eq10_23_FI": {
            "callable": IPCC_2019_eq10_23_FI,
            "description": "IPCC (2019) Eq. 10.23 — manure CH₄ from volatile solids — with Finnish national MCF values (GHG Emissions in Finland 1990 to 2022, Table 5.3-7)",
            "default": False,
        },
    },
    "direct_n2o": {
        "IPCC_2019_eq10_25": {
            "callable": IPCC_2019_eq10_25,
            "description": "IPCC (2019) Eq. 10.25 — direct N₂O from manure management",
            "default": True,
        },
    },
    "indirect_n2o_vol": {
        "IPCC_2019_eq10_28": {
            "callable": IPCC_2019_eq10_28,
            "description": "IPCC (2019) Eq. 10.28 — indirect N₂O from volatilisation",
            "default": True,
        },
    },
    "indirect_n2o_leach": {
        "IPCC_2019_eq10_29": {
            "callable": IPCC_2019_eq10_29,
            "description": "IPCC (2019) Eq. 10.29 — indirect N₂O from leaching",
            "default": True,
        },
    },
    "gwp": {
        "AR6_100yr": {
            "ch4": 27,
            "n2o": 273,
            "description": "IPCC AR6 GWP100 (CH\u2084=27, N\u2082O=273)",
            "default": True,
        },
        "AR5_100yr": {
            "ch4": 28,
            "n2o": 265,
            "description": "IPCC AR5 GWP100 (CH\u2084=28, N\u2082O=265)",
            "default": False,
        },
    },
    "weight_interpolation": {
        "pchip": {
            "description": "PCHIP - Piecewise Cubic Hermite Interpolating Polynomial (monotonic, smooth curve fitting)",
            "default": True,
        },
    },
}


def get_methods_catalogue() -> dict[str, list[dict[str, Any]]]:
    """Return the full method catalogue for the GET /methods endpoint."""
    catalogue: dict[str, list[dict[str, Any]]] = {}
    for step, methods in METHOD_REGISTRY.items():
        catalogue[step] = [
            {"id": mid, "description": info["description"], "default": info["default"]}
            for mid, info in methods.items()
        ]
    return catalogue


def _resolve_methods(selection: MethodSelection | None) -> MethodSelection:
    """Fill in defaults for any omitted method selections and validate."""
    resolved = selection or MethodSelection()
    for field_name, step in _SELECTION_TO_STEP.items():
        chosen = getattr(resolved, field_name)
        if chosen not in METHOD_REGISTRY[step]:
            available = list(METHOD_REGISTRY[step].keys())
            default_method = next((mid for mid, info in METHOD_REGISTRY[step].items() if info["default"]), None)
            if default_method is not None:
                chosen = default_method
            else:
                raise ValueError(
                    f"Unknown method '{chosen}' for step '{step}'0. "
                    f"Available: {available}"
                )
        setattr(resolved, field_name, chosen)
    return resolved


def _dispatch(step: str, method_id: str) -> Callable:
    return METHOD_REGISTRY[step][method_id]["callable"]


# Maps MethodSelection field names → registry step names
_SELECTION_TO_STEP = {
    "dmi_method": "dmi",
    "n_intake_method": "n_intake",
    "enteric_ch4_method": "enteric_ch4",
    "n_excretion_method": "n_excretion",
    "manure_ch4_method": "manure_ch4",
    "direct_n2o_method": "direct_n2o",
    "indirect_n2o_vol_method": "indirect_n2o_vol",
    "indirect_n2o_leach_method": "indirect_n2o_leach",
    "gwp_method": "gwp",
    "weight_interpolation_method": "weight_interpolation",
}


# ---------------------------------------------------------------------------
# IPCC enum mapping
# ---------------------------------------------------------------------------

_GENDER_MAP: dict[str, IPCCGender] = {
    "Female": IPCCGender.FEMALE,
    "Male": IPCCGender.BULL,
    "MaleNeuter": IPCCGender.CASTRATE,      # ICAR ADE v1.5 uses 'MaleNeuter' for castrated males
}
_REGION_MAP = {v.value: v for v in IPCCRegion}
_CLIMATE_MAP = {v.value: v for v in IPCCClimateZone}
_MMS_MAP = {v.value: v for v in IPCCMMS}


def _map_gender(icar_gender: str) -> IPCCGender:
    if icar_gender not in _GENDER_MAP:
        raise ValueError(f"Unsupported ICAR gender '{icar_gender}'")
    return _GENDER_MAP[icar_gender]


# ---------------------------------------------------------------------------
# Pre-processing helpers
# ---------------------------------------------------------------------------

def _aggregate_daily_diet(
    feeds: list,
    rations: list,
    feeding_events: list,
    start_date: datetime.date,
    num_days: int,
) -> dict[str, list[float]]:
    """Compute daily weighted-average diet characteristics from feed data.

    Parameters
    ----------
    feeds : list of IcarFeedResource
    rations : list of IcarRationResource
    feeding_events : list of GroupFeedingEvent (filtered for one animal set)
    start_date : first date in the series
    num_days : number of days to compute

    Returns a dict with keys 'GE_MJ_kgDM', 'DE_pct', 'NDF_g_kgDM', 'CP_g_kgDM',
    'ash_g_kgDM', 'grain_pct', 'EF_kgCO2e_kgDM', each mapping to a list of
    length *num_days*.
    """
    # Build lookup maps
    feed_map: dict[str, dict[str, float]] = {}
    for f in feeds:
        props = {p.propertyIdentifier.id: p.value for p in f.properties}
        # Default GE to IPCC value when not provided by the user
        if "GE_MJ_kgDM" not in props:
            props["GE_MJ_kgDM"] = DEFAULT_ENERGY_DENSITY
        feed_map[f.id] = props

    ration_map: dict[str, list[tuple[str, float]]] = {}
    for r in rations:
        ration_map[r.id] = [(fir.feedId, fir.percentage) for fir in r.feeds]

    # Sort feeding events by date descending
    sorted_events = sorted(
        feeding_events,
        key=lambda gf: gf.eventDateTime,
        reverse=True,
    )

    property_ids = ["GE_MJ_kgDM", "DE_pct", "NDF_g_kgDM", "CP_g_kgDM", "ash_g_kgDM", "grain_pct", "EF_kgCO2e_kgDM"]
    result: dict[str, list[float]] = {pid: [] for pid in property_ids}

    for day_offset in range(num_days):
        current_date = start_date + datetime.timedelta(days=day_offset)

        # Find latest group feeding on or before current_date
        ration_id = None
        for event in sorted_events:
            event_date = event.eventDateTime.date() if isinstance(
                event.eventDateTime, datetime.datetime
            ) else event.eventDateTime
            if event_date <= current_date:
                ration_id = event.rationId
                break
        if ration_id is None:
            raise ValueError(
                f"No group feeding event found on or before {current_date}"
            )

        feeds_in_ration = ration_map[ration_id]

        for pid in property_ids:
            weighted_sum = 0.0
            for feed_id, percentage in feeds_in_ration:
                frac = percentage / 100.0
                value = feed_map[feed_id].get(pid)
                if value is not None:
                    weighted_sum += frac * value
            result[pid].append(weighted_sum)

    return result


def _build_diets_by_set(
    herd: HerdRequest, global_start: datetime.date, global_end: datetime.date,
) -> dict[str, dict[datetime.date, dict[str, float]]]:
    """Pre-compute the daily diet per animal set, keyed by set ID then by date."""
    num_days = (global_end - global_start).days + 1

    # Group feeding events by animal set
    events_by_set: dict[str, list] = defaultdict(list)
    for gf in herd.groupFeedings:
        events_by_set[gf.animalSetId].append(gf)

    result: dict[str, dict[datetime.date, dict[str, float]]] = {}
    for set_id, events in events_by_set.items():
        diet_lists = _aggregate_daily_diet(
            feeds=herd.feeds,
            rations=herd.rations,
            feeding_events=events,
            start_date=global_start,
            num_days=num_days,
        )
        by_date: dict[datetime.date, dict[str, float]] = {}
        for i in range(num_days):
            d = global_start + datetime.timedelta(days=i)
            by_date[d] = {pid: vals[i] for pid, vals in diet_lists.items()}
        result[set_id] = by_date

    return result


def _slice_diet(
    diet_by_date: dict[datetime.date, dict[str, float]],
    dates: list[datetime.date],
) -> dict[str, list[float]]:
    """Extract diet values for a specific list of dates."""
    property_ids = ["GE_MJ_kgDM", "DE_pct", "NDF_g_kgDM", "CP_g_kgDM", "ash_g_kgDM", "grain_pct", "EF_kgCO2e_kgDM"]
    result: dict[str, list[float]] = {pid: [] for pid in property_ids}
    for d in dates:
        day_diet = diet_by_date[d]
        for pid in property_ids:
            result[pid].append(day_diet[pid])
    return result


def _build_animal_weight_series(
    animal: AnimalResource,
) -> tuple[list[datetime.date], list[float]]:
    """Return sorted (dates, weights) for a single animal."""
    sorted_w = sorted(animal.weights, key=lambda w: w.eventDateTime)
    dates = [w.eventDateTime.date() for w in sorted_w]
    weights = [w.weight_kg for w in sorted_w]
    return dates, weights


def _build_milking_series(
    animal: AnimalResource, dates: list[datetime.date]
) -> tuple[list[float | None], list[float | None], list[float | None]]:
    """Return (milk_yield, milk_protein, milk_fat) aligned to *dates*."""
    if not animal.dailyMilkingAverages:
        return [None] * len(dates), [None] * len(dates), [None] * len(dates)

    by_date: dict[datetime.date, tuple[float | None, float | None, float | None]] = {}
    for m in animal.dailyMilkingAverages:
        by_date[m.date] = (m.milkYieldAvg24h, m.milkProtein, m.milkFat)

    milk_yield = [by_date.get(d, (None, None, None))[0] for d in dates]
    milk_protein = [by_date.get(d, (None, None, None))[1] for d in dates]
    milk_fat = [by_date.get(d, (None, None, None))[2] for d in dates]
    return milk_yield, milk_protein, milk_fat


def _is_lactating_series(
    animal: AnimalResource, dates: list[datetime.date]
) -> list[bool]:
    if not animal.lactations:
        return [False] * len(dates)
    result: list[bool] = []
    for d in dates:
        lactating = False
        for lac in animal.lactations:
            if lac.endDate is not None:
                if lac.beginDate <= d <= lac.endDate:
                    lactating = True
                    break
            else:
                if d >= lac.beginDate:
                    lactating = True
                    break
        result.append(lactating)
    return result


def _is_pregnant_series(
    animal: AnimalResource, dates: list[datetime.date]
) -> list[bool]:
    if not animal.pregnancies:
        return [False] * len(dates)
    result: list[bool] = []
    for d in dates:
        pregnant = False
        for preg in animal.pregnancies:
            if preg.endDate is not None:
                if preg.beginDate <= d <= preg.endDate:
                    pregnant = True
                    break
            else:
                if d >= preg.beginDate:
                    pregnant = True
                    break
        result.append(pregnant)
    return result


def _check_daily_weights(
    dates: list[datetime.date], weights: list[float]
) -> tuple[list[datetime.date], list[float]] | None:
    """Verify that weight observations are consecutive daily values.

    Returns (dates, weights) if valid, or None if there are gaps.
    """
    if len(dates) < 2:
        return None
    for i in range(1, len(dates)):
        if (dates[i] - dates[i - 1]).days != 1:
            return None
    return dates, weights


def _interpolate_weights_pchip(
    raw_dates: list[datetime.date], raw_weights: list[float],
    target_start: datetime.date, target_end: datetime.date,
) -> tuple[list[datetime.date], list[float]]:
    """Interpolate sparse weight observations of an animal to daily values using PCHIP.
    
    Uses Piecewise Cubic Hermite Interpolating Polynomial for monotonic, smooth interpolation.
    
    Parameters
    ----------
    raw_dates : list of datetime.date
        Original weight measurement dates (may have gaps)
    raw_weights : list of float
        Corresponding weights in kg
    target_start : datetime.date
        First date for interpolated series
    target_end : datetime.date
        Last date for interpolated series
    
    Returns
    -------
    (interpolated_dates, interpolated_weights) : tuple of lists
        Daily dates and interpolated weights
    """
    n_raw = [(d - target_start).days for d in raw_dates]
    n_target = list(range((target_end - target_start).days + 1))

    interpolator = scipy.interpolate.PchipInterpolator(n_raw, raw_weights, extrapolate=None)
    interpolated_weights = interpolator(n_target)

    target_dates = [target_start + datetime.timedelta(days=int(n))
                    for n in n_target]    
    return target_dates, interpolated_weights.tolist()


def _interpolate_weight_series(
    animal: AnimalResource, method: str,
    target_start: datetime.date, target_end: datetime.date,
) -> tuple[list[datetime.date], list[float]] | None:
    """Interpolate sparse weight observations of an animal to daily values.

    Attempts to fill gaps in weight observations using the specified method.

    Parameters
    ----------
    animal : AnimalResource
        Animal with weight measurements
    method : str
        Interpolation method identifier (e.g., 'pchip')
    target_start, target_end : datetime.date
        Desired date range for interpolated weights

    Returns
    -------
    (dates, weights) : tuple of lists
        Dates and interpolated daily weights if interpolation succeeds, None otherwise
    """
    raw_dates, raw_weights = _build_animal_weight_series(animal)
    if len(raw_dates) < 2:
        return None
    
    # Check if weight span overlaps with target range
    first_weight_date = raw_dates[0]
    last_weight_date = raw_dates[-1]
    if last_weight_date < target_start or first_weight_date > target_end:
        return None
    
    # Interpolate only within the span of actual observations
    interp_start = max(target_start, first_weight_date)
    interp_end = min(target_end, last_weight_date)
    
    if method == "pchip":
        dates, weights = _interpolate_weights_pchip(raw_dates, raw_weights, interp_start, interp_end)
    else:
        raise ValueError(f"Unknown weight interpolation method: {method}")

    return dates, weights


# ---------------------------------------------------------------------------
# Main orchestrator
# ---------------------------------------------------------------------------

def calculate_herd_emissions(herd: HerdRequest) -> HerdResponse:
    """Run the full calculation pipeline for every animal in the herd."""

    # --- Preprocessing (once) ---
    resolved = _resolve_methods(herd.methods)

    region = _REGION_MAP[herd.location.region.value]
    climate = _CLIMATE_MAP[herd.location.climateZone.value]

    # Build animal → MMS lookup, animal → N co-digestate lookup, and animal → set ID
    animal_mms: dict[tuple[str, str], IPCCMMS] = {}
    animal_n_codigestate: dict[tuple[str, str], list[float] | None] = {}
    animal_to_set: dict[tuple[str, str], str] = {}
    for aset in herd.animalSets:
        mms = _MMS_MAP[aset.manureManagementSystem.value]
        for member in aset.members:
            animal_mms[(member.scheme, member.id)] = mms
            animal_n_codigestate[(member.scheme, member.id)] = aset.nitrogenCoDigestate
            animal_to_set[(member.scheme, member.id)] = aset.id

    # Pre-compute diet per animal set across all animals' date ranges
    all_dates: list[datetime.date] = []
    for animal in herd.animals:
        sorted_w = sorted(animal.weights, key=lambda w: w.eventDateTime)
        if len(sorted_w) >= 2:
            all_dates.append(sorted_w[0].eventDateTime.date())
            all_dates.append(sorted_w[-1].eventDateTime.date())
    if all_dates:
        global_start = min(all_dates)
        global_end = max(all_dates)
        diet_by_set = _build_diets_by_set(herd, global_start, global_end)
    else:
        diet_by_set = {}

    # Build per-feed GEI method dict
    _, gei_method_str = gross_energy_intake([1.0], GE_MJ_kgDM=[1.0])
    gei_methods: dict[str, str] = {"method": gei_method_str}
    for f in herd.feeds:
        has_ge = any(p.propertyIdentifier.id == "GE_MJ_kgDM" for p in f.properties)
        if has_ge:
            gei_methods[f.id] = "Provided energy density"
        else:
            gei_methods[f.id] = f"Default energy density ({DEFAULT_ENERGY_DENSITY} MJ/kg DM) from IPCC (2019) Eq. 10.16"

    # Collect method strings reported by calculation functions
    methods_used = MethodsUsed()
    methods_used.gei = gei_methods

    # --- Per-animal pipeline ---
    all_results: list[AnimalResponse] = []

    weight_methods_used = []
    for animal in herd.animals:
        warnings: list[str] = []
        akey = (animal.identifier.scheme, animal.identifier.id)

        # Map enums
        ipcc_gender = _map_gender(animal.gender)
        mms = animal_mms[akey]

        # Weight time series (may have gaps)
        raw_dates, raw_weights = _build_animal_weight_series(animal)
        if len(raw_dates) < 2:
            warnings.append("Fewer than 2 weight events; cannot compute weight gain or emissions.")
            all_results.append(AnimalResponse(
                animal_id=animal.identifier.id,
                daily_emissions=[],
                warnings=warnings,
            ))
            continue

        # Check if weight observations are daily consecutive; interpolate only if needed
        result = _check_daily_weights(raw_dates, raw_weights)
        if result is not None:
            # Already have daily consecutive weights
            dates, live_weight = result
            current_weight_method = "Daily consecutive observations (no interpolation)"
        else:
            # Try interpolation
            weight_begin = raw_dates[0]
            weight_end = raw_dates[-1]
            result = _interpolate_weight_series(
                animal,
                resolved.weight_interpolation_method,
                weight_begin,
                weight_end,
            )
            if result is not None:
                dates, live_weight = result
                current_weight_method = f"{resolved.weight_interpolation_method.upper()} interpolation"
            else:
                warnings.append(
                    f"Weight observations cannot be interpolated using {resolved.weight_interpolation_method} method. "
                    "Skipping emissions calculation for this animal."
                )
                all_results.append(AnimalResponse(
                    animal_id=animal.identifier.id,
                    daily_emissions=[],
                    warnings=warnings,
                ))
                continue

        if current_weight_method not in weight_methods_used:
            weight_methods_used.append(current_weight_method)

        num_days = len(dates)

        # Milking data
        milk_yield, milk_protein, milk_fat = _build_milking_series(animal, dates)

        # Lactation status
        is_lactating = _is_lactating_series(animal, dates)

        # Diet (sliced from pre-computed per-set diet)
        set_id = animal_to_set[akey]
        diet = _slice_diet(diet_by_set[set_id], dates)
        ndf_diet = diet["NDF_g_kgDM"]
        ge_diet = diet["GE_MJ_kgDM"]
        de_pct_diet = diet["DE_pct"]
        cp_diet = diet["CP_g_kgDM"]
        ash_diet = diet["ash_g_kgDM"]
        grain_diet = diet["grain_pct"]
        ef_diet = diet["EF_kgCO2e_kgDM"]

        # ---- Step 1: Intakes ----
        # Dry matter intake
        dmi: list[float] | None = None
        if animal.dailyDMI:
            # User-provided DMI: look up by date
            dmi_by_date = {entry.date: entry.dmi_kg for entry in animal.dailyDMI}
            dmi_lookup: list[float | None] = [dmi_by_date.get(d) for d in dates]
            if any(v is None for v in dmi_lookup):
                missing_count = sum(1 for v in dmi_lookup if v is None)
                warnings.append(
                    f"User-provided DMI missing for {missing_count}/{len(dates)} days. "
                    "Falling back to model estimation for missing days."
                )
                # Fall back to model for missing days
                dmi_fn = _dispatch("dmi", resolved.dmi_method)
                try:
                    dmi_modelled, method = dmi_fn(ipcc_gender, live_weight, ndf_diet)
                    methods_used.dmi = f"User-provided + {method} (gap-fill)"
                    dmi = [
                        provided if provided is not None else modelled
                        for provided, modelled in zip(dmi_lookup, dmi_modelled)
                    ]
                except ValueError:
                    dmi = [v if v is not None else 0.0 for v in dmi_lookup]
                    warnings.append("Could not gap-fill missing DMI days with model.")
                    methods_used.dmi = "User-provided (incomplete, zeros for missing days)"
            else:
                dmi = [v for v in dmi_lookup if v is not None]
                methods_used.dmi = "User-provided"
        else:
            dmi_fn = _dispatch("dmi", resolved.dmi_method)
            try:
                dmi, method = dmi_fn(ipcc_gender, live_weight, ndf_diet)
                methods_used.dmi = method
            except ValueError as exc:
                warnings.append(f"DMI prediction failed: {exc}")

        if dmi is None:
            warnings.append(
                f"No DMI prediction available for gender={animal.gender}, "
                f"breed={animal.primaryBreed.id}. "
                "MISSING: DMI model for this animal category."
            )
            all_results.append(AnimalResponse(
                animal_id=animal.identifier.id,
                daily_emissions=[DailyEmissions(date=d) for d in dates],
                warnings=warnings,
            ))
            continue

        # Gross energy intake
        gei, _ = gross_energy_intake(dmi, GE_MJ_kgDM=ge_diet)

        # Feed production emissions (kg CO2eq/day)
        feed_emissions = [dmi_i * ef_i for dmi_i, ef_i in zip(dmi, ef_diet)]

        # N intake
        n_intake_fn = _dispatch("n_intake", resolved.n_intake_method)
        n_intake, ni_method = n_intake_fn(dmi, CP_g_kgDM=cp_diet)
        methods_used.n_intake = ni_method

        # ---- Step 2: Enteric CH₄ ----
        enteric_ch4: list[float | None] = [None] * num_days
        try:
            if resolved.enteric_ch4_method == "IPCC_2019_eq10_21":
                enteric_ch4_raw, method = IPCC_2019_eq10_21(
                    gross_energy_intake=gei,
                    DE_pct=de_pct_diet,
                    is_lactating=is_lactating,
                    NDF_g_kgDM=ndf_diet,
                )
            elif resolved.enteric_ch4_method == "IPCC_2019_eq10_21a":
                enteric_ch4_raw, method = IPCC_2019_eq10_21a(
                    dry_matter_intake=dmi,
                    DE_pct=de_pct_diet,
                    is_lactating=is_lactating,
                    NDF_g_kgDM=ndf_diet,
                )
            enteric_ch4 = enteric_ch4_raw
            methods_used.enteric_ch4 = method
        except Exception as exc:
            warnings.append(f"Enteric CH₄ calculation failed: {exc}")

        # ---- Step 3: Energy requirements ----
        # NEm: Net energy for maintenance (IPCC Eq 10.3)
        ne_maintenance: list[float] | None = None
        is_calf = [(d - animal.birthDate).days < 365 for d in dates]
        try:
            ne_maintenance, method = IPCC_2019_eq10_3(ipcc_gender, live_weight, is_lactating, is_calf=is_calf)
            methods_used.ne_maintenance = method
        except Exception as exc:
            warnings.append(f"NE maintenance calculation failed: {exc}")

        # NEa: Net energy for activity (IPCC Eq 10.4)
        # Defaults to STALL (confined animals, CA=0); activity input not yet supported
        ne_activity: list[float] = [0.0] * num_days
        if ne_maintenance is not None:
            try:
                activity_level = [IPCCActivity.STALL] * num_days
                ne_activity, method = IPCC_2019_eq10_4(ne_maintenance, activity_level)
                methods_used.ne_activity = method
            except Exception as exc:
                warnings.append(f"NE activity calculation failed: {exc}")

        # NEl: Net energy for lactation (IPCC Eq 10.8, dairy cows only)
        ne_lactation: list[float] = [0.0] * num_days
        if any(is_lactating):
            has_fat = milk_fat and any(f is not None for f in milk_fat)
            has_yield = milk_yield and any(y is not None for y in milk_yield)
            if has_yield and has_fat:
                try:
                    yield_for_nel = [y if y is not None else 0.0 for y in milk_yield]
                    fat_for_nel = [f if f is not None else 0.0 for f in milk_fat]
                    ne_lactation, method = IPCC_2019_eq10_8(yield_for_nel, fat_for_nel)
                    methods_used.ne_lactation = method
                except Exception as exc:
                    warnings.append(f"NE lactation calculation failed: {exc}")
            else:
                warnings.append(
                    "Lactating animal but milk fat data missing; "
                    "NE for lactation set to 0."
                )

        # NEp: Net energy for pregnancy (IPCC Eq 10.13)
        is_pregnant = _is_pregnant_series(animal, dates)
        ne_pregnancy: list[float] = [0.0] * num_days
        if ne_maintenance is not None and any(is_pregnant):
            try:
                ne_pregnancy, method = IPCC_2019_eq10_13(ne_maintenance, is_pregnant)
                methods_used.ne_pregnancy = method
            except Exception as exc:
                warnings.append(f"NE pregnancy calculation failed: {exc}")

        # NEg: Net energy for growth (IPCC Eq 10.16 inverse)
        ne_growth: list[float] | None = None
        if ne_maintenance is not None:
            try:
                ne_growth, method = IPCC_2019_eq10_16_inverse(
                    gender=ipcc_gender,
                    gross_energy_intake=gei,
                    DE_pct=de_pct_diet,
                    net_energy_maintenance=ne_maintenance,
                    net_energy_activity=ne_activity,
                    net_energy_lactation=ne_lactation,
                    net_energy_pregnancy=ne_pregnancy,
                )
                methods_used.ne_growth = method
            except Exception as exc:
                warnings.append(f"NE growth calculation failed: {exc}")

        # ---- Step 4: N excretion (one day shorter) ----
        n_excretion_fn = _dispatch("n_excretion", resolved.n_excretion_method)
        n_excretion: list[float | None] = [None] * (num_days - 1)
        if ne_growth is not None:
            try:
                n_excretion_raw, method = n_excretion_fn(
                    gender=ipcc_gender,
                    nitrogen_intake=n_intake,
                    live_weight=live_weight,
                    net_energy_growth=ne_growth,
                    milk_yield=milk_yield,
                    milk_protein=milk_protein,
                )
                n_excretion = n_excretion_raw
                methods_used.n_excretion = method
            except Exception as exc:
                warnings.append(f"N excretion calculation failed: {exc}")
        else:
            warnings.append("N excretion skipped: NE for growth could not be computed.")

        # ---- Step 5: Manure CH₄ ----
        manure_ch4_fn = _dispatch("manure_ch4", resolved.manure_ch4_method)
        manure_ch4: list[float | None] = [None] * num_days
        try:
            manure_ch4_raw, method = manure_ch4_fn(
                gross_energy_intake=gei,
                DE_pct=de_pct_diet,
                ash_g_kgDM=ash_diet,
                grain_pct=grain_diet,
                region=region,
                climate_zone=climate,
                manure_management_system=mms,
                is_lactating=is_lactating,
            )
            manure_ch4 = manure_ch4_raw
            methods_used.manure_ch4 = method
        except Exception as exc:
            warnings.append(f"Manure CH₄ calculation failed: {exc}")

        # ---- Step 6: N₂O emissions ----
        n_co_digestate = animal_n_codigestate.get(akey)

        # Direct N₂O
        direct_n2o_fn = _dispatch("direct_n2o", resolved.direct_n2o_method)
        direct_n2o: list[float | None] = [None] * (num_days - 1)
        if not all(v is None for v in n_excretion):
            try:
                n_exc_floats = [v if v is not None else 0.0 for v in n_excretion]
                direct_n2o_raw, method = direct_n2o_fn(
                    nitrogen_excretion=n_exc_floats,
                    manure_management_system=mms,
                    nitrogen_input=n_co_digestate,
                )
                direct_n2o = direct_n2o_raw
                methods_used.direct_n2o = method
            except Exception as exc:
                warnings.append(f"Direct N₂O calculation failed: {exc}")

        # Indirect N₂O due to volatilisation
        indirect_vol_fn = _dispatch("indirect_n2o_vol", resolved.indirect_n2o_vol_method)
        indirect_n2o_vol: list[float | None] = [None] * (num_days - 1)
        if not all(v is None for v in n_excretion):
            try:
                n_exc_floats = [v if v is not None else 0.0 for v in n_excretion]
                indirect_vol_raw, method = indirect_vol_fn(
                    is_lactating=is_lactating,
                    climate_zone=climate,
                    nitrogen_excretion=n_exc_floats,
                    manure_management_system=mms,
                    nitrogen_input=n_co_digestate,
                )
                indirect_n2o_vol = indirect_vol_raw
                methods_used.indirect_n2o_vol = method
            except Exception as exc:
                warnings.append(f"Indirect N₂O (volatilisation) calculation failed: {exc}")

        # Indirect N₂O due to leaching
        indirect_leach_fn = _dispatch("indirect_n2o_leach", resolved.indirect_n2o_leach_method)
        indirect_n2o_leach: list[float | None] = [None] * (num_days - 1)
        if not all(v is None for v in n_excretion):
            try:
                n_exc_floats = [v if v is not None else 0.0 for v in n_excretion]
                indirect_leach_raw, method = indirect_leach_fn(
                    is_lactating=is_lactating,
                    climate_zone=climate,
                    nitrogen_excretion=n_exc_floats,
                    manure_management_system=mms,
                    nitrogen_input=n_co_digestate,
                )
                indirect_n2o_leach = indirect_leach_raw
                methods_used.indirect_n2o_leach = method
            except Exception as exc:
                warnings.append(f"Indirect N₂O (leaching) calculation failed: {exc}")

        # ---- Step 7: Assemble daily emissions ----
        # Resolve GWP values for CO2eq total
        gwp = METHOD_REGISTRY["gwp"][resolved.gwp_method]
        gwp_ch4 = gwp["ch4"]
        gwp_n2o = gwp["n2o"]
        methods_used.gwp = f"GWP100 {resolved.gwp_method} (CH\u2084={gwp_ch4}, N\u2082O={gwp_n2o})"

        # All series truncated to num_days - 1 (last day lacks weight gain for N excretion)
        daily_emissions: list[DailyEmissions] = []
        for i, d in enumerate(dates[:-1]):
            dmi_i = _safe_get(dmi, i)
            ent = _safe_get(enteric_ch4, i)
            man = _safe_get(manure_ch4, i)
            dn2o = _safe_get(direct_n2o, i)
            ivol = _safe_get(indirect_n2o_vol, i)
            ileach = _safe_get(indirect_n2o_leach, i)
            feed_em = _safe_get(feed_emissions, i)

            # Total CO2eq: None if any component is missing
            if all(v is not None for v in (ent, man, dn2o, ivol, ileach, feed_em)):
                total = (
                    ent * gwp_ch4
                    + man * gwp_ch4
                    + (dn2o + ivol + ileach) * gwp_n2o
                    + feed_em
                )
            else:
                total = None

            de = DailyEmissions(
                date=d,
                dmi_kg=dmi_i,
                enteric_CH4_kg=ent,
                manure_CH4_kg=man,
                direct_N2O_kg=dn2o,
                indirect_N2O_volatilisation_kg=ivol,
                indirect_N2O_leaching_kg=ileach,
                feed_emissions_CO2eq_kg=feed_em,
                total_CO2eq_kg=total,
            )
            daily_emissions.append(de)

        all_results.append(AnimalResponse(
            animal_id=animal.identifier.id,
            daily_emissions=daily_emissions,
            warnings=warnings,
        ))

    methods_used.weight_interpolation = ", ".join(weight_methods_used)

    return HerdResponse(results=all_results, methods_used=methods_used)


def _safe_get(lst: list, idx: int) -> float | None:
    if idx < 0 or idx >= len(lst):
        return None
    v = lst[idx]
    return None if v is None else v

"""Pydantic request/response models for the DLCA backend.

Input models inspired by ICAR ADE v1.5, with LCA-specific modifications.
Models prefixed with 'Icar' follow the ICAR ADE standard; others are
custom or significantly modified for LCA needs.
"""

from __future__ import annotations

from datetime import date, datetime
from typing import Literal

from pydantic import BaseModel, Field, model_validator
from dlcattle.enums.IPCC_2019_Ch10_ManureManagementSystem import ManureManagementSystem
from dlcattle.enums.IPCC_2019_Ch10_Region import Region
from dlcattle.enums.IPCC_2019_Ch10_ClimateZone import ClimateZone


# ---------------------------------------------------------------------------
# ICAR-aligned identifier
# ---------------------------------------------------------------------------

class IcarIdentifierType(BaseModel):
    scheme: str
    id: str


# ---------------------------------------------------------------------------
# ICAR-aligned sub-models
# ---------------------------------------------------------------------------

class IcarLactationResource(BaseModel):
    beginDate: date
    endDate: date | None = None


class PregnancyResource(BaseModel):
    beginDate: date
    endDate: date | None = None


class WeightMeasurement(BaseModel):
    eventDateTime: datetime
    weight_kg: float = Field(..., gt=0)


class DailyDMI(BaseModel):
    date: date
    dmi_kg: float = Field(..., gt=0, description="Dry matter intake (kg/day)")


class DailyMilkingAverage(BaseModel):
    date: date
    milkYieldAvg24h: float | None = None
    milkProtein: float | None = Field(None, description="Milk protein content (%)")
    milkFat: float | None = Field(None, description="Milk fat content (%)")


class AnimalResource(BaseModel):
    identifier: IcarIdentifierType
    specie: Literal["Cattle"] = "Cattle"
    gender: str = Field(..., description="ICAR gender: Female, Male, MaleNeuter, Unknown")
    birthDate: date
    primaryBreed: IcarIdentifierType = Field(
        ..., description="e.g. scheme='icar.breed.interbull', id='HOL'"
    )
    weights: list[WeightMeasurement] = Field(
        ..., min_length=2,
        description="Timestamped weight observations (kg). At least 2 required.",
    )
    dailyDMI: list[DailyDMI] | None = Field(
        None, description="User-provided daily dry matter intake (kg/day). If provided, skips DMI estimation."
    )
    lactations: list[IcarLactationResource] | None = None
    pregnancies: list[PregnancyResource] | None = None
    dailyMilkingAverages: list[DailyMilkingAverage] | None = None


class LocationResource(BaseModel):
    identifier: IcarIdentifierType
    name: str | None = None
    region: Region
    climateZone: ClimateZone


class AnimalSetResource(BaseModel):
    id: str
    name: str | None = None
    purpose: str | None = None
    members: list[IcarIdentifierType]
    manureManagementSystem: ManureManagementSystem
    nitrogenCoDigestate: list[float] | None = Field(
        None,
        description="Daily N input via co-digestate (kg N/day). "
        "Required when MMS involves anaerobic digestion. LCA extension.",
    )


class IcarFeedPropertyType(BaseModel):
    propertyIdentifier: IcarIdentifierType = Field(
        ..., description="e.g. scheme='icar.org', id='GE_MJ_kgDM'"
    )
    value: float
    units: str | None = None
    name: str | None = None


class IcarFeedResource(BaseModel):
    id: str
    name: str
    properties: list[IcarFeedPropertyType]


class IcarFeedsInRationType(BaseModel):
    feedId: str
    percentage: float = Field(..., ge=0, le=100)


class IcarRationResource(BaseModel):
    id: str
    name: str | None = None
    feeds: list[IcarFeedsInRationType]


class GroupFeedingEvent(BaseModel):
    eventDateTime: datetime
    rationId: str
    animalSetId: str


# ---------------------------------------------------------------------------
# Method selection
# ---------------------------------------------------------------------------

class MethodSelection(BaseModel):
    dmi_method: str = "Huuskonen_2013"
    n_intake_method: str = "nitrogen_intake"
    enteric_ch4_method: str = "IPCC_2019_eq10_21a"
    n_excretion_method: str = "IPCC_2019_eq10_31A"
    manure_ch4_method: str = "IPCC_2019_eq10_23"
    direct_n2o_method: str = "IPCC_2019_eq10_25"
    indirect_n2o_vol_method: str = "IPCC_2019_eq10_28"
    indirect_n2o_leach_method: str = "IPCC_2019_eq10_29"
    gwp_method: str = "AR6_100yr"
    weight_interpolation_method: str = "pchip"


# ---------------------------------------------------------------------------
# Top-level request
# ---------------------------------------------------------------------------

REQUIRED_FEED_PROPERTIES = {"DE_pct", "NDF_g_kgDM", "CP_g_kgDM", "ash_g_kgDM", "EF_kgCO2e_kgDM"}


class HerdRequest(BaseModel):
    location: LocationResource
    animals: list[AnimalResource]
    animalSets: list[AnimalSetResource]
    feeds: list[IcarFeedResource]
    rations: list[IcarRationResource]
    groupFeedings: list[GroupFeedingEvent]
    methods: MethodSelection | None = None

    @model_validator(mode="after")
    def validate_references(self) -> "HerdRequest":
        # Feed IDs referenced in rations must exist
        feed_ids = {f.id for f in self.feeds}
        for ration in self.rations:
            for fir in ration.feeds:
                if fir.feedId not in feed_ids:
                    raise ValueError(
                        f"Ration '{ration.id}' references unknown feed '{fir.feedId}'"
                    )

        # Ration IDs referenced in group feedings must exist
        ration_ids = {r.id for r in self.rations}
        animal_set_ids = {s.id for s in self.animalSets}
        for gf in self.groupFeedings:
            if gf.rationId not in ration_ids:
                raise ValueError(
                    f"Group feeding references unknown ration '{gf.rationId}'"
                )
            if gf.animalSetId not in animal_set_ids:
                raise ValueError(
                    f"Group feeding references unknown animal set '{gf.animalSetId}'"
                )

        # Every animal must belong to exactly one animal set
        animal_to_set: dict[tuple[str, str], str] = {}
        for aset in self.animalSets:
            for member in aset.members:
                key = (member.scheme, member.id)
                if key in animal_to_set:
                    raise ValueError(
                        f"Animal '{member.id}' belongs to multiple animal sets "
                        f"('{animal_to_set[key]}' and '{aset.id}')"
                    )
                animal_to_set[key] = aset.id
        for a in self.animals:
            key = (a.identifier.scheme, a.identifier.id)
            if key not in animal_to_set:
                raise ValueError(
                    f"Animal '{a.identifier.id}' does not belong to any animal set"
                )

        # Required feed properties
        for feed in self.feeds:
            present = {p.propertyIdentifier.id for p in feed.properties}
            missing = REQUIRED_FEED_PROPERTIES - present
            if missing:
                raise ValueError(
                    f"Feed '{feed.id}' missing required properties: {missing}"
                )

        return self


# ---------------------------------------------------------------------------
# Response models
# ---------------------------------------------------------------------------

class DailyEmissions(BaseModel):
    date: date
    dmi_kg: float | None = None
    enteric_CH4_kg: float | None = None
    manure_CH4_kg: float | None = None
    direct_N2O_kg: float | None = None
    indirect_N2O_volatilisation_kg: float | None = None
    indirect_N2O_leaching_kg: float | None = None
    feed_emissions_CO2eq_kg: float | None = None
    total_CO2eq_kg: float | None = None


class MethodsUsed(BaseModel):
    dmi: str | None = None
    gei: dict[str, str] | None = None
    n_intake: str | None = None
    enteric_ch4: str | None = None
    ne_maintenance: str | None = None
    ne_activity: str | None = None
    ne_lactation: str | None = None
    ne_pregnancy: str | None = None
    ne_growth: str | None = None
    n_excretion: str | None = None
    manure_ch4: str | None = None
    direct_n2o: str | None = None
    indirect_n2o_vol: str | None = None
    indirect_n2o_leach: str | None = None
    gwp: str | None = None
    weight_interpolation: str | None = None


class AnimalResponse(BaseModel):
    animal_id: str
    daily_emissions: list[DailyEmissions]
    warnings: list[str] = Field(default_factory=list)


class HerdResponse(BaseModel):
    results: list[AnimalResponse]
    methods_used: MethodsUsed

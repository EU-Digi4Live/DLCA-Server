"""Predict daily methane emissions of cattle from manure management based on feed intake, feed characteristics, and manure management practices.

Functions:

    IPCC_2019_eq10_24(gross_energy_intake: list[float], DE_pct: list[float], ash_g_kgDM: list[float], grain_pct: list[float | None] | None) -> tuple[list[float], str]
    IPCC_2019_eq10_23(gross_energy_intake: list[float], DE_pct: list[float], ash_g_kgDM: list[float], grain_pct: list[float | None] | None, region: Region, climate_zone: ClimateZone | None, manure_management_system: ManureManagementSystem, is_lactating: list[bool], mcf_source: str | None) -> tuple[list[float], str]
    IPCC_2019_eq10_23_FI(gross_energy_intake: list[float], DE_pct: list[float], ash_g_kgDM: list[float], grain_pct: list[float | None] | None, region: Region, climate_zone: ClimateZone | None, manure_management_system: ManureManagementSystem, is_lactating: list[bool]) -> tuple[list[float], str]

"""

__all__ = ["IPCC_2019_eq10_24", "IPCC_2019_eq10_23", "IPCC_2019_eq10_23_FI"]


from dlcattle.enums.IPCC_2019_Ch10_Region import Region
from dlcattle.enums.IPCC_2019_Ch10_ClimateZone import ClimateZone
from dlcattle.enums.IPCC_2019_Ch10_ManureManagementSystem import ManureManagementSystem


MCF_IPCC_2019_TABLE_10_17 = {
    ClimateZone.COOL_MOIST: {
        ManureManagementSystem.UNCOVERED_ANAEROBIC_LAGOON: 60,
        ManureManagementSystem.PIT_STORAGE_1_MONTH: 6,
        ManureManagementSystem.LIQUID_STORAGE_1_MONTH_CRUST_COVER: 6,
        ManureManagementSystem.LIQUID_STORAGE_1_MONTH_WITHOUT_CRUST_COVER: 6,
        ManureManagementSystem.LIQUID_STORAGE_1_MONTH_COVER: 6,
        ManureManagementSystem.PIT_STORAGE_3_MONTHS: 12,
        ManureManagementSystem.LIQUID_STORAGE_3_MONTHS_CRUST_COVER: 12,
        ManureManagementSystem.LIQUID_STORAGE_3_MONTHS_WITHOUT_CRUST_COVER: 12,
        ManureManagementSystem.LIQUID_STORAGE_3_MONTHS_COVER: 12,
        ManureManagementSystem.PIT_STORAGE_4_MONTHS: 15,
        ManureManagementSystem.LIQUID_STORAGE_4_MONTHS_CRUST_COVER: 15,
        ManureManagementSystem.LIQUID_STORAGE_4_MONTHS_WITHOUT_CRUST_COVER: 15,
        ManureManagementSystem.LIQUID_STORAGE_4_MONTHS_COVER: 15,
        ManureManagementSystem.PIT_STORAGE_6_MONTHS: 21,
        ManureManagementSystem.LIQUID_STORAGE_6_MONTHS_CRUST_COVER: 21,
        ManureManagementSystem.LIQUID_STORAGE_6_MONTHS_WITHOUT_CRUST_COVER: 21,
        ManureManagementSystem.LIQUID_STORAGE_6_MONTHS_COVER: 21,
        ManureManagementSystem.PIT_STORAGE_12_MONTHS: 31,
        ManureManagementSystem.LIQUID_STORAGE_12_MONTHS_CRUST_COVER: 31,
        ManureManagementSystem.LIQUID_STORAGE_12_MONTHS_WITHOUT_CRUST_COVER: 31,
        ManureManagementSystem.LIQUID_STORAGE_12_MONTHS_COVER: 31,
        ManureManagementSystem.DEEP_BEDDING_LESS_THAN_1_MONTH_NO_MIXING: 21,
        ManureManagementSystem.DEEP_BEDDING_LESS_THAN_1_MONTH_ACTIVE_MIXING: 21,
        ManureManagementSystem.DEEP_BEDDING_MORE_THAN_1_MONTH_NO_MIXING: 2.75,
        ManureManagementSystem.DEEP_BEDDING_MORE_THAN_1_MONTH_ACTIVE_MIXING: 2.75,
        ManureManagementSystem.SOLID_STORAGE: 2.0,
        ManureManagementSystem.SOLID_STORAGE_COVERED: 2.0,
        ManureManagementSystem.SOLID_STORAGE_BULKING: 0.5,
        ManureManagementSystem.SOLID_STORAGE_ADDITIVES: 1.0,
        ManureManagementSystem.DRYLOT: 1.0,
        ManureManagementSystem.DAILY_SPREAD: 0.1,
        ManureManagementSystem.COMPOSTING_INVESSEL: 0.5,
        ManureManagementSystem.COMPOSTING_STATIC_PILE: 1.0,
        ManureManagementSystem.COMPOSTING_INTENSIVE_WINDROW: 0.5,
        ManureManagementSystem.COMPOSTING_PASSIVE_WINDROW: 1.0,
        ManureManagementSystem.PASTURE: 0.47,
        ManureManagementSystem.AEROBIC_TREATMENT_NATURAL: 0.0,
        ManureManagementSystem.AEROBIC_TREATMENT_FORCED: 0.0,
        ManureManagementSystem.BURNED_FOR_FUEL: 10.0,
        ManureManagementSystem.ANAEROBIC_DIGESTER_LOW_LEAKAGE_BEST_TECHNOLOGY_HIGH_STORAGE: 1.0,
        ManureManagementSystem.ANAEROBIC_DIGESTER_LOW_LEAKAGE_HIGH_TECHNOLOGY_LOW_STORAGE: 1.41,
        ManureManagementSystem.ANAEROBIC_DIGESTER_LOW_LEAKAGE_HIGH_TECHNOLOGY_OPEN_STORAGE: 3.55,
        ManureManagementSystem.ANAEROBIC_DIGESTER_HIGH_LEAKAGE_LOW_TECHNOLOGY_HIGH_STORAGE: 9.59,
        ManureManagementSystem.ANAEROBIC_DIGESTER_HIGH_LEAKAGE_LOW_TECHNOLOGY_LOW_STORAGE: 10.0,
        ManureManagementSystem.ANAEROBIC_DIGESTER_HIGH_LEAKAGE_LOW_TECHNOLOGY_OPEN_STORAGE: 12.14,
    },
    ClimateZone.COOL_DRY: {
        ManureManagementSystem.UNCOVERED_ANAEROBIC_LAGOON: 67,
        ManureManagementSystem.PIT_STORAGE_1_MONTH: 8,
        ManureManagementSystem.LIQUID_STORAGE_1_MONTH_CRUST_COVER: 8,
        ManureManagementSystem.LIQUID_STORAGE_1_MONTH_WITHOUT_CRUST_COVER: 8,
        ManureManagementSystem.LIQUID_STORAGE_1_MONTH_COVER: 8,
        ManureManagementSystem.PIT_STORAGE_3_MONTHS: 16,
        ManureManagementSystem.LIQUID_STORAGE_3_MONTHS_CRUST_COVER: 16,
        ManureManagementSystem.LIQUID_STORAGE_3_MONTHS_WITHOUT_CRUST_COVER: 16,
        ManureManagementSystem.LIQUID_STORAGE_3_MONTHS_COVER: 16,
        ManureManagementSystem.PIT_STORAGE_4_MONTHS: 19,
        ManureManagementSystem.LIQUID_STORAGE_4_MONTHS_CRUST_COVER: 19,
        ManureManagementSystem.LIQUID_STORAGE_4_MONTHS_WITHOUT_CRUST_COVER: 19,
        ManureManagementSystem.LIQUID_STORAGE_4_MONTHS_COVER: 19,
        ManureManagementSystem.PIT_STORAGE_6_MONTHS: 26,
        ManureManagementSystem.LIQUID_STORAGE_6_MONTHS_CRUST_COVER: 26,
        ManureManagementSystem.LIQUID_STORAGE_6_MONTHS_WITHOUT_CRUST_COVER: 26,
        ManureManagementSystem.LIQUID_STORAGE_6_MONTHS_COVER: 26,
        ManureManagementSystem.PIT_STORAGE_12_MONTHS: 42,
        ManureManagementSystem.LIQUID_STORAGE_12_MONTHS_CRUST_COVER: 42,
        ManureManagementSystem.LIQUID_STORAGE_12_MONTHS_WITHOUT_CRUST_COVER: 42,
        ManureManagementSystem.LIQUID_STORAGE_12_MONTHS_COVER: 42,
        ManureManagementSystem.DEEP_BEDDING_LESS_THAN_1_MONTH_NO_MIXING: 26,
        ManureManagementSystem.DEEP_BEDDING_LESS_THAN_1_MONTH_ACTIVE_MIXING: 26,
        ManureManagementSystem.DEEP_BEDDING_MORE_THAN_1_MONTH_NO_MIXING: 2.75,
        ManureManagementSystem.DEEP_BEDDING_MORE_THAN_1_MONTH_ACTIVE_MIXING: 2.75,
        ManureManagementSystem.SOLID_STORAGE: 2.0,
        ManureManagementSystem.SOLID_STORAGE_COVERED: 2.0,
        ManureManagementSystem.SOLID_STORAGE_BULKING: 0.5,
        ManureManagementSystem.SOLID_STORAGE_ADDITIVES: 1.0,
        ManureManagementSystem.DRYLOT: 1.0,
        ManureManagementSystem.DAILY_SPREAD: 0.1,
        ManureManagementSystem.COMPOSTING_INVESSEL: 0.5,
        ManureManagementSystem.COMPOSTING_STATIC_PILE: 1.0,
        ManureManagementSystem.COMPOSTING_INTENSIVE_WINDROW: 0.5,
        ManureManagementSystem.COMPOSTING_PASSIVE_WINDROW: 1.0,
        ManureManagementSystem.PASTURE: 0.47,
        ManureManagementSystem.AEROBIC_TREATMENT_NATURAL: 0.0,
        ManureManagementSystem.AEROBIC_TREATMENT_FORCED: 0.0,
        ManureManagementSystem.BURNED_FOR_FUEL: 10.0,
        ManureManagementSystem.ANAEROBIC_DIGESTER_LOW_LEAKAGE_BEST_TECHNOLOGY_HIGH_STORAGE: 1.0,
        ManureManagementSystem.ANAEROBIC_DIGESTER_LOW_LEAKAGE_HIGH_TECHNOLOGY_LOW_STORAGE: 1.41,
        ManureManagementSystem.ANAEROBIC_DIGESTER_LOW_LEAKAGE_HIGH_TECHNOLOGY_OPEN_STORAGE: 3.55,
        ManureManagementSystem.ANAEROBIC_DIGESTER_HIGH_LEAKAGE_LOW_TECHNOLOGY_HIGH_STORAGE: 9.59,
        ManureManagementSystem.ANAEROBIC_DIGESTER_HIGH_LEAKAGE_LOW_TECHNOLOGY_LOW_STORAGE: 10.0,
        ManureManagementSystem.ANAEROBIC_DIGESTER_HIGH_LEAKAGE_LOW_TECHNOLOGY_OPEN_STORAGE: 12.14,
    },
    ClimateZone.BOREAL_MOIST: {
        ManureManagementSystem.UNCOVERED_ANAEROBIC_LAGOON: 50,
        ManureManagementSystem.PIT_STORAGE_1_MONTH: 4,
        ManureManagementSystem.LIQUID_STORAGE_1_MONTH_CRUST_COVER: 4,
        ManureManagementSystem.LIQUID_STORAGE_1_MONTH_WITHOUT_CRUST_COVER: 4,
        ManureManagementSystem.LIQUID_STORAGE_1_MONTH_COVER: 4,
        ManureManagementSystem.PIT_STORAGE_3_MONTHS: 8,
        ManureManagementSystem.LIQUID_STORAGE_3_MONTHS_CRUST_COVER: 8,
        ManureManagementSystem.LIQUID_STORAGE_3_MONTHS_WITHOUT_CRUST_COVER: 8,
        ManureManagementSystem.LIQUID_STORAGE_3_MONTHS_COVER: 8,
        ManureManagementSystem.PIT_STORAGE_4_MONTHS: 9,
        ManureManagementSystem.LIQUID_STORAGE_4_MONTHS_CRUST_COVER: 9,
        ManureManagementSystem.LIQUID_STORAGE_4_MONTHS_WITHOUT_CRUST_COVER: 9,
        ManureManagementSystem.LIQUID_STORAGE_4_MONTHS_COVER: 9,
        ManureManagementSystem.PIT_STORAGE_6_MONTHS: 14,
        ManureManagementSystem.LIQUID_STORAGE_6_MONTHS_CRUST_COVER: 14,
        ManureManagementSystem.LIQUID_STORAGE_6_MONTHS_WITHOUT_CRUST_COVER: 14,
        ManureManagementSystem.LIQUID_STORAGE_6_MONTHS_COVER: 14,
        ManureManagementSystem.PIT_STORAGE_12_MONTHS: 21,
        ManureManagementSystem.LIQUID_STORAGE_12_MONTHS_CRUST_COVER: 21,
        ManureManagementSystem.LIQUID_STORAGE_12_MONTHS_WITHOUT_CRUST_COVER: 21,
        ManureManagementSystem.LIQUID_STORAGE_12_MONTHS_COVER: 21,
        ManureManagementSystem.DEEP_BEDDING_LESS_THAN_1_MONTH_NO_MIXING: 14,
        ManureManagementSystem.DEEP_BEDDING_LESS_THAN_1_MONTH_ACTIVE_MIXING: 14,
        ManureManagementSystem.DEEP_BEDDING_MORE_THAN_1_MONTH_NO_MIXING: 2.75,
        ManureManagementSystem.DEEP_BEDDING_MORE_THAN_1_MONTH_ACTIVE_MIXING: 2.75,
        ManureManagementSystem.SOLID_STORAGE: 2.0,
        ManureManagementSystem.SOLID_STORAGE_COVERED: 2.0,
        ManureManagementSystem.SOLID_STORAGE_BULKING: 0.5,
        ManureManagementSystem.SOLID_STORAGE_ADDITIVES: 1.0,
        ManureManagementSystem.DRYLOT: 1.0,
        ManureManagementSystem.DAILY_SPREAD: 0.1,
        ManureManagementSystem.COMPOSTING_INVESSEL: 0.5,
        ManureManagementSystem.COMPOSTING_STATIC_PILE: 1.0,
        ManureManagementSystem.COMPOSTING_INTENSIVE_WINDROW: 0.5,
        ManureManagementSystem.COMPOSTING_PASSIVE_WINDROW: 1.0,
        ManureManagementSystem.PASTURE: 0.47,
        ManureManagementSystem.AEROBIC_TREATMENT_NATURAL: 0.0,
        ManureManagementSystem.AEROBIC_TREATMENT_FORCED: 0.0,
        ManureManagementSystem.BURNED_FOR_FUEL: 10.0,
        ManureManagementSystem.ANAEROBIC_DIGESTER_LOW_LEAKAGE_BEST_TECHNOLOGY_HIGH_STORAGE: 1.0,
        ManureManagementSystem.ANAEROBIC_DIGESTER_LOW_LEAKAGE_HIGH_TECHNOLOGY_LOW_STORAGE: 1.41,
        ManureManagementSystem.ANAEROBIC_DIGESTER_LOW_LEAKAGE_HIGH_TECHNOLOGY_OPEN_STORAGE: 3.55,
        ManureManagementSystem.ANAEROBIC_DIGESTER_HIGH_LEAKAGE_LOW_TECHNOLOGY_HIGH_STORAGE: 9.59,
        ManureManagementSystem.ANAEROBIC_DIGESTER_HIGH_LEAKAGE_LOW_TECHNOLOGY_LOW_STORAGE: 10.0,
        ManureManagementSystem.ANAEROBIC_DIGESTER_HIGH_LEAKAGE_LOW_TECHNOLOGY_OPEN_STORAGE: 12.14,
    },
    ClimateZone.BOREAL_DRY: {
        ManureManagementSystem.UNCOVERED_ANAEROBIC_LAGOON: 49,
        ManureManagementSystem.PIT_STORAGE_1_MONTH: 4,
        ManureManagementSystem.LIQUID_STORAGE_1_MONTH_CRUST_COVER: 4,
        ManureManagementSystem.LIQUID_STORAGE_1_MONTH_WITHOUT_CRUST_COVER: 4,
        ManureManagementSystem.LIQUID_STORAGE_1_MONTH_COVER: 4,
        ManureManagementSystem.PIT_STORAGE_3_MONTHS: 8,
        ManureManagementSystem.LIQUID_STORAGE_3_MONTHS_CRUST_COVER: 8,
        ManureManagementSystem.LIQUID_STORAGE_3_MONTHS_WITHOUT_CRUST_COVER: 8,
        ManureManagementSystem.LIQUID_STORAGE_3_MONTHS_COVER: 8,
        ManureManagementSystem.PIT_STORAGE_4_MONTHS: 9,
        ManureManagementSystem.LIQUID_STORAGE_4_MONTHS_CRUST_COVER: 9,
        ManureManagementSystem.LIQUID_STORAGE_4_MONTHS_WITHOUT_CRUST_COVER: 9,
        ManureManagementSystem.LIQUID_STORAGE_4_MONTHS_COVER: 9,
        ManureManagementSystem.PIT_STORAGE_6_MONTHS: 14,
        ManureManagementSystem.LIQUID_STORAGE_6_MONTHS_CRUST_COVER: 14,
        ManureManagementSystem.LIQUID_STORAGE_6_MONTHS_WITHOUT_CRUST_COVER: 14,
        ManureManagementSystem.LIQUID_STORAGE_6_MONTHS_COVER: 14,
        ManureManagementSystem.PIT_STORAGE_12_MONTHS: 20,
        ManureManagementSystem.LIQUID_STORAGE_12_MONTHS_CRUST_COVER: 20,
        ManureManagementSystem.LIQUID_STORAGE_12_MONTHS_WITHOUT_CRUST_COVER: 20,
        ManureManagementSystem.LIQUID_STORAGE_12_MONTHS_COVER: 20,
        ManureManagementSystem.DEEP_BEDDING_LESS_THAN_1_MONTH_NO_MIXING: 14,
        ManureManagementSystem.DEEP_BEDDING_LESS_THAN_1_MONTH_ACTIVE_MIXING: 14,
        ManureManagementSystem.DEEP_BEDDING_MORE_THAN_1_MONTH_NO_MIXING: 2.75,
        ManureManagementSystem.DEEP_BEDDING_MORE_THAN_1_MONTH_ACTIVE_MIXING: 2.75,
        ManureManagementSystem.SOLID_STORAGE: 2.0,
        ManureManagementSystem.SOLID_STORAGE_COVERED: 2.0,
        ManureManagementSystem.SOLID_STORAGE_BULKING: 0.5,
        ManureManagementSystem.SOLID_STORAGE_ADDITIVES: 1.0,
        ManureManagementSystem.DRYLOT: 1.0,
        ManureManagementSystem.DAILY_SPREAD: 0.1,
        ManureManagementSystem.COMPOSTING_INVESSEL: 0.5,
        ManureManagementSystem.COMPOSTING_STATIC_PILE: 1.0,
        ManureManagementSystem.COMPOSTING_INTENSIVE_WINDROW: 0.5,
        ManureManagementSystem.COMPOSTING_PASSIVE_WINDROW: 1.0,
        ManureManagementSystem.PASTURE: 0.47,
        ManureManagementSystem.AEROBIC_TREATMENT_NATURAL: 0.0,
        ManureManagementSystem.AEROBIC_TREATMENT_FORCED: 0.0,
        ManureManagementSystem.BURNED_FOR_FUEL: 10.0,
        ManureManagementSystem.ANAEROBIC_DIGESTER_LOW_LEAKAGE_BEST_TECHNOLOGY_HIGH_STORAGE: 1.0,
        ManureManagementSystem.ANAEROBIC_DIGESTER_LOW_LEAKAGE_HIGH_TECHNOLOGY_LOW_STORAGE: 1.41,
        ManureManagementSystem.ANAEROBIC_DIGESTER_LOW_LEAKAGE_HIGH_TECHNOLOGY_OPEN_STORAGE: 3.55,
        ManureManagementSystem.ANAEROBIC_DIGESTER_HIGH_LEAKAGE_LOW_TECHNOLOGY_HIGH_STORAGE: 9.59,
        ManureManagementSystem.ANAEROBIC_DIGESTER_HIGH_LEAKAGE_LOW_TECHNOLOGY_LOW_STORAGE: 10.0,
        ManureManagementSystem.ANAEROBIC_DIGESTER_HIGH_LEAKAGE_LOW_TECHNOLOGY_OPEN_STORAGE: 12.14,
    },
    ClimateZone.WARM_MOIST: {
        ManureManagementSystem.UNCOVERED_ANAEROBIC_LAGOON: 73,
        ManureManagementSystem.PIT_STORAGE_1_MONTH: 13,
        ManureManagementSystem.LIQUID_STORAGE_1_MONTH_CRUST_COVER: 13,
        ManureManagementSystem.LIQUID_STORAGE_1_MONTH_WITHOUT_CRUST_COVER: 13,
        ManureManagementSystem.LIQUID_STORAGE_1_MONTH_COVER: 13,
        ManureManagementSystem.PIT_STORAGE_3_MONTHS: 24,
        ManureManagementSystem.LIQUID_STORAGE_3_MONTHS_CRUST_COVER: 24,
        ManureManagementSystem.LIQUID_STORAGE_3_MONTHS_WITHOUT_CRUST_COVER: 24,
        ManureManagementSystem.LIQUID_STORAGE_3_MONTHS_COVER: 24,
        ManureManagementSystem.PIT_STORAGE_4_MONTHS: 29,
        ManureManagementSystem.LIQUID_STORAGE_4_MONTHS_CRUST_COVER: 29,
        ManureManagementSystem.LIQUID_STORAGE_4_MONTHS_WITHOUT_CRUST_COVER: 29,
        ManureManagementSystem.LIQUID_STORAGE_4_MONTHS_COVER: 29,
        ManureManagementSystem.PIT_STORAGE_6_MONTHS: 37,
        ManureManagementSystem.LIQUID_STORAGE_6_MONTHS_CRUST_COVER: 37,
        ManureManagementSystem.LIQUID_STORAGE_6_MONTHS_WITHOUT_CRUST_COVER: 37,
        ManureManagementSystem.LIQUID_STORAGE_6_MONTHS_COVER: 37,
        ManureManagementSystem.PIT_STORAGE_12_MONTHS: 55,
        ManureManagementSystem.LIQUID_STORAGE_12_MONTHS_CRUST_COVER: 55,
        ManureManagementSystem.LIQUID_STORAGE_12_MONTHS_WITHOUT_CRUST_COVER: 55,
        ManureManagementSystem.LIQUID_STORAGE_12_MONTHS_COVER: 55,
        ManureManagementSystem.DEEP_BEDDING_LESS_THAN_1_MONTH_NO_MIXING: 37,
        ManureManagementSystem.DEEP_BEDDING_LESS_THAN_1_MONTH_ACTIVE_MIXING: 37,
        ManureManagementSystem.DEEP_BEDDING_MORE_THAN_1_MONTH_NO_MIXING: 6.5,
        ManureManagementSystem.DEEP_BEDDING_MORE_THAN_1_MONTH_ACTIVE_MIXING: 6.5,
        ManureManagementSystem.SOLID_STORAGE: 4.0,
        ManureManagementSystem.SOLID_STORAGE_COVERED: 4.0,
        ManureManagementSystem.SOLID_STORAGE_BULKING: 1.0,
        ManureManagementSystem.SOLID_STORAGE_ADDITIVES: 2.0,
        ManureManagementSystem.DRYLOT: 1.5,
        ManureManagementSystem.DAILY_SPREAD: 0.5,
        ManureManagementSystem.COMPOSTING_INVESSEL: 0.5,
        ManureManagementSystem.COMPOSTING_STATIC_PILE: 2.0,
        ManureManagementSystem.COMPOSTING_INTENSIVE_WINDROW: 1.0,
        ManureManagementSystem.COMPOSTING_PASSIVE_WINDROW: 2.0,
        ManureManagementSystem.PASTURE: 0.47,
        ManureManagementSystem.AEROBIC_TREATMENT_NATURAL: 0.0,
        ManureManagementSystem.AEROBIC_TREATMENT_FORCED: 0.0,
        ManureManagementSystem.BURNED_FOR_FUEL: 10.0,
        ManureManagementSystem.ANAEROBIC_DIGESTER_LOW_LEAKAGE_BEST_TECHNOLOGY_HIGH_STORAGE: 1.0,
        ManureManagementSystem.ANAEROBIC_DIGESTER_LOW_LEAKAGE_HIGH_TECHNOLOGY_LOW_STORAGE: 1.41,
        ManureManagementSystem.ANAEROBIC_DIGESTER_LOW_LEAKAGE_HIGH_TECHNOLOGY_OPEN_STORAGE: 4.38,
        ManureManagementSystem.ANAEROBIC_DIGESTER_HIGH_LEAKAGE_LOW_TECHNOLOGY_HIGH_STORAGE: 9.59,
        ManureManagementSystem.ANAEROBIC_DIGESTER_HIGH_LEAKAGE_LOW_TECHNOLOGY_LOW_STORAGE: 10.0,
        ManureManagementSystem.ANAEROBIC_DIGESTER_HIGH_LEAKAGE_LOW_TECHNOLOGY_OPEN_STORAGE: 12.97,
    },
    ClimateZone.WARM_DRY: {
        ManureManagementSystem.UNCOVERED_ANAEROBIC_LAGOON: 76,
        ManureManagementSystem.PIT_STORAGE_1_MONTH: 15,
        ManureManagementSystem.LIQUID_STORAGE_1_MONTH_CRUST_COVER: 15,
        ManureManagementSystem.LIQUID_STORAGE_1_MONTH_WITHOUT_CRUST_COVER: 15,
        ManureManagementSystem.LIQUID_STORAGE_1_MONTH_COVER: 15,
        ManureManagementSystem.PIT_STORAGE_3_MONTHS: 28,
        ManureManagementSystem.LIQUID_STORAGE_3_MONTHS_CRUST_COVER: 28,
        ManureManagementSystem.LIQUID_STORAGE_3_MONTHS_WITHOUT_CRUST_COVER: 28,
        ManureManagementSystem.LIQUID_STORAGE_3_MONTHS_COVER: 28,
        ManureManagementSystem.PIT_STORAGE_4_MONTHS: 32,
        ManureManagementSystem.LIQUID_STORAGE_4_MONTHS_CRUST_COVER: 32,
        ManureManagementSystem.LIQUID_STORAGE_4_MONTHS_WITHOUT_CRUST_COVER: 32,
        ManureManagementSystem.LIQUID_STORAGE_4_MONTHS_COVER: 32,
        ManureManagementSystem.PIT_STORAGE_6_MONTHS: 41,
        ManureManagementSystem.LIQUID_STORAGE_6_MONTHS_CRUST_COVER: 41,
        ManureManagementSystem.LIQUID_STORAGE_6_MONTHS_WITHOUT_CRUST_COVER: 41,
        ManureManagementSystem.LIQUID_STORAGE_6_MONTHS_COVER: 41,
        ManureManagementSystem.PIT_STORAGE_12_MONTHS: 64,
        ManureManagementSystem.LIQUID_STORAGE_12_MONTHS_CRUST_COVER: 64,
        ManureManagementSystem.LIQUID_STORAGE_12_MONTHS_WITHOUT_CRUST_COVER: 64,
        ManureManagementSystem.LIQUID_STORAGE_12_MONTHS_COVER: 64,
        ManureManagementSystem.DEEP_BEDDING_LESS_THAN_1_MONTH_NO_MIXING: 41,
        ManureManagementSystem.DEEP_BEDDING_LESS_THAN_1_MONTH_ACTIVE_MIXING: 41,
        ManureManagementSystem.DEEP_BEDDING_MORE_THAN_1_MONTH_NO_MIXING: 6.5,
        ManureManagementSystem.DEEP_BEDDING_MORE_THAN_1_MONTH_ACTIVE_MIXING: 6.5,
        ManureManagementSystem.SOLID_STORAGE: 4.0,
        ManureManagementSystem.SOLID_STORAGE_COVERED: 4.0,
        ManureManagementSystem.SOLID_STORAGE_BULKING: 1.0,
        ManureManagementSystem.SOLID_STORAGE_ADDITIVES: 2.0,
        ManureManagementSystem.DRYLOT: 1.5,
        ManureManagementSystem.DAILY_SPREAD: 0.5,
        ManureManagementSystem.COMPOSTING_INVESSEL: 0.5,
        ManureManagementSystem.COMPOSTING_STATIC_PILE: 2.0,
        ManureManagementSystem.COMPOSTING_INTENSIVE_WINDROW: 1.0,
        ManureManagementSystem.COMPOSTING_PASSIVE_WINDROW: 2.0,
        ManureManagementSystem.PASTURE: 0.47,
        ManureManagementSystem.AEROBIC_TREATMENT_NATURAL: 0.0,
        ManureManagementSystem.AEROBIC_TREATMENT_FORCED: 0.0,
        ManureManagementSystem.BURNED_FOR_FUEL: 10.0,
        ManureManagementSystem.ANAEROBIC_DIGESTER_LOW_LEAKAGE_BEST_TECHNOLOGY_HIGH_STORAGE: 1.0,
        ManureManagementSystem.ANAEROBIC_DIGESTER_LOW_LEAKAGE_HIGH_TECHNOLOGY_LOW_STORAGE: 1.41,
        ManureManagementSystem.ANAEROBIC_DIGESTER_LOW_LEAKAGE_HIGH_TECHNOLOGY_OPEN_STORAGE: 4.38,
        ManureManagementSystem.ANAEROBIC_DIGESTER_HIGH_LEAKAGE_LOW_TECHNOLOGY_HIGH_STORAGE: 9.59,
        ManureManagementSystem.ANAEROBIC_DIGESTER_HIGH_LEAKAGE_LOW_TECHNOLOGY_LOW_STORAGE: 10.0,
        ManureManagementSystem.ANAEROBIC_DIGESTER_HIGH_LEAKAGE_LOW_TECHNOLOGY_OPEN_STORAGE: 12.97,
    },
    ClimateZone.TROPICAL_MONTANE: {
        ManureManagementSystem.UNCOVERED_ANAEROBIC_LAGOON: 76,
        ManureManagementSystem.PIT_STORAGE_1_MONTH: 25,
        ManureManagementSystem.LIQUID_STORAGE_1_MONTH_CRUST_COVER: 25,
        ManureManagementSystem.LIQUID_STORAGE_1_MONTH_WITHOUT_CRUST_COVER: 25,
        ManureManagementSystem.LIQUID_STORAGE_1_MONTH_COVER: 25,
        ManureManagementSystem.PIT_STORAGE_3_MONTHS: 43,
        ManureManagementSystem.LIQUID_STORAGE_3_MONTHS_CRUST_COVER: 43,
        ManureManagementSystem.LIQUID_STORAGE_3_MONTHS_WITHOUT_CRUST_COVER: 43,
        ManureManagementSystem.LIQUID_STORAGE_3_MONTHS_COVER: 43,
        ManureManagementSystem.PIT_STORAGE_4_MONTHS: 50,
        ManureManagementSystem.LIQUID_STORAGE_4_MONTHS_CRUST_COVER: 50,
        ManureManagementSystem.LIQUID_STORAGE_4_MONTHS_WITHOUT_CRUST_COVER: 50,
        ManureManagementSystem.LIQUID_STORAGE_4_MONTHS_COVER: 50,
        ManureManagementSystem.PIT_STORAGE_6_MONTHS: 59,
        ManureManagementSystem.LIQUID_STORAGE_6_MONTHS_CRUST_COVER: 59,
        ManureManagementSystem.LIQUID_STORAGE_6_MONTHS_WITHOUT_CRUST_COVER: 59,
        ManureManagementSystem.LIQUID_STORAGE_6_MONTHS_COVER: 59,
        ManureManagementSystem.PIT_STORAGE_12_MONTHS: 73,
        ManureManagementSystem.LIQUID_STORAGE_12_MONTHS_CRUST_COVER: 73,
        ManureManagementSystem.LIQUID_STORAGE_12_MONTHS_WITHOUT_CRUST_COVER: 73,
        ManureManagementSystem.LIQUID_STORAGE_12_MONTHS_COVER: 73,
        ManureManagementSystem.DEEP_BEDDING_LESS_THAN_1_MONTH_NO_MIXING: 59,
        ManureManagementSystem.DEEP_BEDDING_LESS_THAN_1_MONTH_ACTIVE_MIXING: 59,
        ManureManagementSystem.DEEP_BEDDING_MORE_THAN_1_MONTH_NO_MIXING: 18,
        ManureManagementSystem.DEEP_BEDDING_MORE_THAN_1_MONTH_ACTIVE_MIXING: 18,
        ManureManagementSystem.SOLID_STORAGE: 5.0,
        ManureManagementSystem.SOLID_STORAGE_COVERED: 5.0,
        ManureManagementSystem.SOLID_STORAGE_BULKING: 1.5,
        ManureManagementSystem.SOLID_STORAGE_ADDITIVES: 2.5,
        ManureManagementSystem.DRYLOT: 2.0,
        ManureManagementSystem.DAILY_SPREAD: 1.0,
        ManureManagementSystem.COMPOSTING_INVESSEL: 0.5,
        ManureManagementSystem.COMPOSTING_STATIC_PILE: 2.5,
        ManureManagementSystem.COMPOSTING_INTENSIVE_WINDROW: 1.5,
        ManureManagementSystem.COMPOSTING_PASSIVE_WINDROW: 2.5,
        ManureManagementSystem.PASTURE: 0.47,
        ManureManagementSystem.AEROBIC_TREATMENT_NATURAL: 0.0,
        ManureManagementSystem.AEROBIC_TREATMENT_FORCED: 0.0,
        ManureManagementSystem.BURNED_FOR_FUEL: 10.0,
        ManureManagementSystem.ANAEROBIC_DIGESTER_LOW_LEAKAGE_BEST_TECHNOLOGY_HIGH_STORAGE: 1.0,
        ManureManagementSystem.ANAEROBIC_DIGESTER_LOW_LEAKAGE_HIGH_TECHNOLOGY_LOW_STORAGE: 1.41,
        ManureManagementSystem.ANAEROBIC_DIGESTER_LOW_LEAKAGE_HIGH_TECHNOLOGY_OPEN_STORAGE: 4.59,
        ManureManagementSystem.ANAEROBIC_DIGESTER_HIGH_LEAKAGE_LOW_TECHNOLOGY_HIGH_STORAGE: 9.59,
        ManureManagementSystem.ANAEROBIC_DIGESTER_HIGH_LEAKAGE_LOW_TECHNOLOGY_LOW_STORAGE: 10.0,
        ManureManagementSystem.ANAEROBIC_DIGESTER_HIGH_LEAKAGE_LOW_TECHNOLOGY_OPEN_STORAGE: 13.17,
    },
    ClimateZone.TROPICAL_WET: {
        ManureManagementSystem.UNCOVERED_ANAEROBIC_LAGOON: 80,
        ManureManagementSystem.PIT_STORAGE_1_MONTH: 38,
        ManureManagementSystem.LIQUID_STORAGE_1_MONTH_CRUST_COVER: 38,
        ManureManagementSystem.LIQUID_STORAGE_1_MONTH_WITHOUT_CRUST_COVER: 38,
        ManureManagementSystem.LIQUID_STORAGE_1_MONTH_COVER: 38,
        ManureManagementSystem.PIT_STORAGE_3_MONTHS: 61,
        ManureManagementSystem.LIQUID_STORAGE_3_MONTHS_CRUST_COVER: 61,
        ManureManagementSystem.LIQUID_STORAGE_3_MONTHS_WITHOUT_CRUST_COVER: 61,
        ManureManagementSystem.LIQUID_STORAGE_3_MONTHS_COVER: 61,
        ManureManagementSystem.PIT_STORAGE_4_MONTHS: 67,
        ManureManagementSystem.LIQUID_STORAGE_4_MONTHS_CRUST_COVER: 67,
        ManureManagementSystem.LIQUID_STORAGE_4_MONTHS_WITHOUT_CRUST_COVER: 67,
        ManureManagementSystem.LIQUID_STORAGE_4_MONTHS_COVER: 67,
        ManureManagementSystem.PIT_STORAGE_6_MONTHS: 76,
        ManureManagementSystem.LIQUID_STORAGE_6_MONTHS_CRUST_COVER: 76,
        ManureManagementSystem.LIQUID_STORAGE_6_MONTHS_WITHOUT_CRUST_COVER: 76,
        ManureManagementSystem.LIQUID_STORAGE_6_MONTHS_COVER: 76,
        ManureManagementSystem.PIT_STORAGE_12_MONTHS: 80,
        ManureManagementSystem.LIQUID_STORAGE_12_MONTHS_CRUST_COVER: 80,
        ManureManagementSystem.LIQUID_STORAGE_12_MONTHS_WITHOUT_CRUST_COVER: 80,
        ManureManagementSystem.LIQUID_STORAGE_12_MONTHS_COVER: 80,
        ManureManagementSystem.DEEP_BEDDING_LESS_THAN_1_MONTH_NO_MIXING: 76,
        ManureManagementSystem.DEEP_BEDDING_LESS_THAN_1_MONTH_ACTIVE_MIXING: 76,
        ManureManagementSystem.DEEP_BEDDING_MORE_THAN_1_MONTH_NO_MIXING: 18,
        ManureManagementSystem.DEEP_BEDDING_MORE_THAN_1_MONTH_ACTIVE_MIXING: 18,
        ManureManagementSystem.SOLID_STORAGE: 5.0,
        ManureManagementSystem.SOLID_STORAGE_COVERED: 5.0,
        ManureManagementSystem.SOLID_STORAGE_BULKING: 1.5,
        ManureManagementSystem.SOLID_STORAGE_ADDITIVES: 2.5,
        ManureManagementSystem.DRYLOT: 2.0,
        ManureManagementSystem.DAILY_SPREAD: 1.0,
        ManureManagementSystem.COMPOSTING_INVESSEL: 0.5,
        ManureManagementSystem.COMPOSTING_STATIC_PILE: 2.5,
        ManureManagementSystem.COMPOSTING_INTENSIVE_WINDROW: 1.5,
        ManureManagementSystem.COMPOSTING_PASSIVE_WINDROW: 2.5,
        ManureManagementSystem.PASTURE: 0.47,
        ManureManagementSystem.AEROBIC_TREATMENT_NATURAL: 0.0,
        ManureManagementSystem.AEROBIC_TREATMENT_FORCED: 0.0,
        ManureManagementSystem.BURNED_FOR_FUEL: 10.0,
        ManureManagementSystem.ANAEROBIC_DIGESTER_LOW_LEAKAGE_BEST_TECHNOLOGY_HIGH_STORAGE: 1.0,
        ManureManagementSystem.ANAEROBIC_DIGESTER_LOW_LEAKAGE_HIGH_TECHNOLOGY_LOW_STORAGE: 1.41,
        ManureManagementSystem.ANAEROBIC_DIGESTER_LOW_LEAKAGE_HIGH_TECHNOLOGY_OPEN_STORAGE: 4.59,
        ManureManagementSystem.ANAEROBIC_DIGESTER_HIGH_LEAKAGE_LOW_TECHNOLOGY_HIGH_STORAGE: 9.59,
        ManureManagementSystem.ANAEROBIC_DIGESTER_HIGH_LEAKAGE_LOW_TECHNOLOGY_LOW_STORAGE: 10.0,
        ManureManagementSystem.ANAEROBIC_DIGESTER_HIGH_LEAKAGE_LOW_TECHNOLOGY_OPEN_STORAGE: 13.17,
    },
    ClimateZone.TROPICAL_MOIST: {
        ManureManagementSystem.UNCOVERED_ANAEROBIC_LAGOON: 80,
        ManureManagementSystem.PIT_STORAGE_1_MONTH: 36,
        ManureManagementSystem.LIQUID_STORAGE_1_MONTH_CRUST_COVER: 36,
        ManureManagementSystem.LIQUID_STORAGE_1_MONTH_WITHOUT_CRUST_COVER: 36,
        ManureManagementSystem.LIQUID_STORAGE_1_MONTH_COVER: 36,
        ManureManagementSystem.PIT_STORAGE_3_MONTHS: 57,
        ManureManagementSystem.LIQUID_STORAGE_3_MONTHS_CRUST_COVER: 57,
        ManureManagementSystem.LIQUID_STORAGE_3_MONTHS_WITHOUT_CRUST_COVER: 57,
        ManureManagementSystem.LIQUID_STORAGE_3_MONTHS_COVER: 57,
        ManureManagementSystem.PIT_STORAGE_4_MONTHS: 64,
        ManureManagementSystem.LIQUID_STORAGE_4_MONTHS_CRUST_COVER: 64,
        ManureManagementSystem.LIQUID_STORAGE_4_MONTHS_WITHOUT_CRUST_COVER: 64,
        ManureManagementSystem.LIQUID_STORAGE_4_MONTHS_COVER: 64,
        ManureManagementSystem.PIT_STORAGE_6_MONTHS: 73,
        ManureManagementSystem.LIQUID_STORAGE_6_MONTHS_CRUST_COVER: 73,
        ManureManagementSystem.LIQUID_STORAGE_6_MONTHS_WITHOUT_CRUST_COVER: 73,
        ManureManagementSystem.LIQUID_STORAGE_6_MONTHS_COVER: 73,
        ManureManagementSystem.PIT_STORAGE_12_MONTHS: 80,
        ManureManagementSystem.LIQUID_STORAGE_12_MONTHS_CRUST_COVER: 80,
        ManureManagementSystem.LIQUID_STORAGE_12_MONTHS_WITHOUT_CRUST_COVER: 80,
        ManureManagementSystem.LIQUID_STORAGE_12_MONTHS_COVER: 80,
        ManureManagementSystem.DEEP_BEDDING_LESS_THAN_1_MONTH_NO_MIXING: 73,
        ManureManagementSystem.DEEP_BEDDING_LESS_THAN_1_MONTH_ACTIVE_MIXING: 73,
        ManureManagementSystem.DEEP_BEDDING_MORE_THAN_1_MONTH_NO_MIXING: 18,
        ManureManagementSystem.DEEP_BEDDING_MORE_THAN_1_MONTH_ACTIVE_MIXING: 18,
        ManureManagementSystem.SOLID_STORAGE: 5.0,
        ManureManagementSystem.SOLID_STORAGE_COVERED: 5.0,
        ManureManagementSystem.SOLID_STORAGE_BULKING: 1.5,
        ManureManagementSystem.SOLID_STORAGE_ADDITIVES: 2.5,
        ManureManagementSystem.DRYLOT: 2.0,
        ManureManagementSystem.DAILY_SPREAD: 1.0,
        ManureManagementSystem.COMPOSTING_INVESSEL: 0.5,
        ManureManagementSystem.COMPOSTING_STATIC_PILE: 2.5,
        ManureManagementSystem.COMPOSTING_INTENSIVE_WINDROW: 1.5,
        ManureManagementSystem.COMPOSTING_PASSIVE_WINDROW: 2.5,
        ManureManagementSystem.PASTURE: 0.47,
        ManureManagementSystem.AEROBIC_TREATMENT_NATURAL: 0.0,
        ManureManagementSystem.AEROBIC_TREATMENT_FORCED: 0.0,
        ManureManagementSystem.BURNED_FOR_FUEL: 10.0,
        ManureManagementSystem.ANAEROBIC_DIGESTER_LOW_LEAKAGE_BEST_TECHNOLOGY_HIGH_STORAGE: 1.0,
        ManureManagementSystem.ANAEROBIC_DIGESTER_LOW_LEAKAGE_HIGH_TECHNOLOGY_LOW_STORAGE: 1.41,
        ManureManagementSystem.ANAEROBIC_DIGESTER_LOW_LEAKAGE_HIGH_TECHNOLOGY_OPEN_STORAGE: 4.59,
        ManureManagementSystem.ANAEROBIC_DIGESTER_HIGH_LEAKAGE_LOW_TECHNOLOGY_HIGH_STORAGE: 9.59,
        ManureManagementSystem.ANAEROBIC_DIGESTER_HIGH_LEAKAGE_LOW_TECHNOLOGY_LOW_STORAGE: 10.0,
        ManureManagementSystem.ANAEROBIC_DIGESTER_HIGH_LEAKAGE_LOW_TECHNOLOGY_OPEN_STORAGE: 13.17,
    },
    ClimateZone.TROPICAL_DRY: {
        ManureManagementSystem.UNCOVERED_ANAEROBIC_LAGOON: 80,
        ManureManagementSystem.PIT_STORAGE_1_MONTH: 42,
        ManureManagementSystem.LIQUID_STORAGE_1_MONTH_CRUST_COVER: 42,
        ManureManagementSystem.LIQUID_STORAGE_1_MONTH_WITHOUT_CRUST_COVER: 42,
        ManureManagementSystem.LIQUID_STORAGE_1_MONTH_COVER: 42,
        ManureManagementSystem.PIT_STORAGE_3_MONTHS: 62,
        ManureManagementSystem.LIQUID_STORAGE_3_MONTHS_CRUST_COVER: 62,
        ManureManagementSystem.LIQUID_STORAGE_3_MONTHS_WITHOUT_CRUST_COVER: 62,
        ManureManagementSystem.LIQUID_STORAGE_3_MONTHS_COVER: 62,
        ManureManagementSystem.PIT_STORAGE_4_MONTHS: 68,
        ManureManagementSystem.LIQUID_STORAGE_4_MONTHS_CRUST_COVER: 68,
        ManureManagementSystem.LIQUID_STORAGE_4_MONTHS_WITHOUT_CRUST_COVER: 68,
        ManureManagementSystem.LIQUID_STORAGE_4_MONTHS_COVER: 68,
        ManureManagementSystem.PIT_STORAGE_6_MONTHS: 74,
        ManureManagementSystem.LIQUID_STORAGE_6_MONTHS_CRUST_COVER: 74,
        ManureManagementSystem.LIQUID_STORAGE_6_MONTHS_WITHOUT_CRUST_COVER: 74,
        ManureManagementSystem.LIQUID_STORAGE_6_MONTHS_COVER: 74,
        ManureManagementSystem.PIT_STORAGE_12_MONTHS: 80,
        ManureManagementSystem.LIQUID_STORAGE_12_MONTHS_CRUST_COVER: 80,
        ManureManagementSystem.LIQUID_STORAGE_12_MONTHS_WITHOUT_CRUST_COVER: 80,
        ManureManagementSystem.LIQUID_STORAGE_12_MONTHS_COVER: 80,
        ManureManagementSystem.DEEP_BEDDING_LESS_THAN_1_MONTH_NO_MIXING: 74,
        ManureManagementSystem.DEEP_BEDDING_LESS_THAN_1_MONTH_ACTIVE_MIXING: 74,
        ManureManagementSystem.DEEP_BEDDING_MORE_THAN_1_MONTH_NO_MIXING: 18,
        ManureManagementSystem.DEEP_BEDDING_MORE_THAN_1_MONTH_ACTIVE_MIXING: 18,
        ManureManagementSystem.SOLID_STORAGE: 5.0,
        ManureManagementSystem.SOLID_STORAGE_COVERED: 5.0,
        ManureManagementSystem.SOLID_STORAGE_BULKING: 1.5,
        ManureManagementSystem.SOLID_STORAGE_ADDITIVES: 2.5,
        ManureManagementSystem.DRYLOT: 2.0,
        ManureManagementSystem.DAILY_SPREAD: 1.0,
        ManureManagementSystem.COMPOSTING_INVESSEL: 0.5,
        ManureManagementSystem.COMPOSTING_STATIC_PILE: 2.5,
        ManureManagementSystem.COMPOSTING_INTENSIVE_WINDROW: 1.5,
        ManureManagementSystem.COMPOSTING_PASSIVE_WINDROW: 2.5,
        ManureManagementSystem.PASTURE: 0.47,
        ManureManagementSystem.AEROBIC_TREATMENT_NATURAL: 0.0,
        ManureManagementSystem.AEROBIC_TREATMENT_FORCED: 0.0,
        ManureManagementSystem.BURNED_FOR_FUEL: 10.0,
        ManureManagementSystem.ANAEROBIC_DIGESTER_LOW_LEAKAGE_BEST_TECHNOLOGY_HIGH_STORAGE: 1.0,
        ManureManagementSystem.ANAEROBIC_DIGESTER_LOW_LEAKAGE_HIGH_TECHNOLOGY_LOW_STORAGE: 1.41,
        ManureManagementSystem.ANAEROBIC_DIGESTER_LOW_LEAKAGE_HIGH_TECHNOLOGY_OPEN_STORAGE: 4.59,
        ManureManagementSystem.ANAEROBIC_DIGESTER_HIGH_LEAKAGE_LOW_TECHNOLOGY_HIGH_STORAGE: 9.59,
        ManureManagementSystem.ANAEROBIC_DIGESTER_HIGH_LEAKAGE_LOW_TECHNOLOGY_LOW_STORAGE: 10.0,
        ManureManagementSystem.ANAEROBIC_DIGESTER_HIGH_LEAKAGE_LOW_TECHNOLOGY_OPEN_STORAGE: 13.17,
    },
}

# Finnish Methane Conversion Factors used for manure management from
# Greenhouse Gas Emissions in Finland 1990 to 2022, National Inventory Document under the UNFCCC, Table 5.3-7
MCF_FI_2024_TABLE_5_3_7 = {
    ManureManagementSystem.LIQUID_STORAGE_1_MONTH_WITHOUT_CRUST_COVER: 17,
    ManureManagementSystem.LIQUID_STORAGE_3_MONTHS_WITHOUT_CRUST_COVER: 17,
    ManureManagementSystem.LIQUID_STORAGE_4_MONTHS_WITHOUT_CRUST_COVER: 17,
    ManureManagementSystem.LIQUID_STORAGE_6_MONTHS_WITHOUT_CRUST_COVER: 17,
    ManureManagementSystem.LIQUID_STORAGE_12_MONTHS_WITHOUT_CRUST_COVER: 17,
    ManureManagementSystem.LIQUID_STORAGE_1_MONTH_CRUST_COVER: 10,
    ManureManagementSystem.LIQUID_STORAGE_3_MONTHS_CRUST_COVER: 10,
    ManureManagementSystem.LIQUID_STORAGE_4_MONTHS_CRUST_COVER: 10,
    ManureManagementSystem.LIQUID_STORAGE_6_MONTHS_CRUST_COVER: 10,
    ManureManagementSystem.LIQUID_STORAGE_12_MONTHS_CRUST_COVER: 10,
    ManureManagementSystem.LIQUID_STORAGE_1_MONTH_COVER: 10,
    ManureManagementSystem.LIQUID_STORAGE_3_MONTHS_COVER: 10,
    ManureManagementSystem.LIQUID_STORAGE_4_MONTHS_COVER: 10,
    ManureManagementSystem.LIQUID_STORAGE_6_MONTHS_COVER: 10,
    ManureManagementSystem.LIQUID_STORAGE_12_MONTHS_COVER: 10,
    ManureManagementSystem.SOLID_STORAGE: 2,
    ManureManagementSystem.SOLID_STORAGE_COVERED: 2,
    ManureManagementSystem.SOLID_STORAGE_BULKING: 2,
    ManureManagementSystem.SOLID_STORAGE_ADDITIVES: 2,
    ManureManagementSystem.DEEP_BEDDING_LESS_THAN_1_MONTH_NO_MIXING: 17,
    ManureManagementSystem.DEEP_BEDDING_LESS_THAN_1_MONTH_ACTIVE_MIXING: 17,
    ManureManagementSystem.DEEP_BEDDING_MORE_THAN_1_MONTH_NO_MIXING: 17,
    ManureManagementSystem.DEEP_BEDDING_MORE_THAN_1_MONTH_ACTIVE_MIXING: 17,
    ManureManagementSystem.DRYLOT: 1,
    ManureManagementSystem.PASTURE: 1,
}

def IPCC_2019_eq10_24(gross_energy_intake: list[float], DE_pct: list[float], ash_g_kgDM: list[float], grain_pct: list[float | None] | None) -> tuple[list[float], str]:
    """Predict daily volatile solid excretion of cattle based on gross energy intake and feed quality.
    
    For the equation used, see IPCC "2019 Refinement to the 2006 IPCC Guidelines for National Greenhouse Gas Inventories", Equation 10.24. This equation has been modified to allow daily animal-level predictions.

    Parameters
    ----------
    gross_energy_intake : list of float
        Daily time series of gross energy intake of the animal in MJ/day.
    DE_pct : list of float
        Daily time series of feed digestibility as the percentage of digestible energy in feed gross energy (0-100).
    ash_g_kgDM : list of float
        Daily time series of ash content of the feed in g/kg DM.
    grain_pct : list of float or None
        Daily time series of grain content of feed as the percentage of grain in dry matter (0-100). If not available, set to None.

    Returns
    -------
    list of float
        Estimated daily volatile solid excretion of the animal in kg VS/day.
    str
        Method used for the calculation.

    Raises
    ------
    ValueError
        If gross energy intake, digestibility, or ash content are not provided or contain None values.
    """
    if (gross_energy_intake is None or DE_pct is None or ash_g_kgDM is None
      or None in gross_energy_intake or None in DE_pct or None in ash_g_kgDM):
        raise ValueError("Gross energy intake, digestibility, and ash content must be provided and cannot contain None values to calculate volatile solid excretion using IPCC (2019) Eq. 10.24.")

    ash_fraction = [ash / 1000 for ash in ash_g_kgDM]
    if grain_pct is None:
        grain_pct = list([None] * len(gross_energy_intake))

    # Urinary energy (UE) based on IPCC (2019) Equation 10.24:
    # "Typically 0.04GE can be considered urinary energy excretion by most ruminants (reduce to 0.02 for ruminants fed with 85 percent or more grain in the diet or for swine). Use country-specific values where available."
    UE = [
        0.02 if grain is not None and grain >= 85 else 0.04
        for grain in grain_pct
    ]
    VS_daily = [(ge * (1 - de/100) + (ue * ge)) * ((1 - ash) / 18.45)
                for ge, de, ue, ash in zip(gross_energy_intake, DE_pct, UE, ash_fraction)]
    return VS_daily, "IPCC (2019) Eq. 10.24"


def IPCC_2019_eq10_23(gross_energy_intake: list[float], DE_pct: list[float], ash_g_kgDM: list[float], grain_pct: list[float | None] | None, region: Region, climate_zone: ClimateZone | None, manure_management_system: ManureManagementSystem, is_lactating: list[bool], mcf_source: str | None = None) -> tuple[list[float], str]:
    """Predict daily methane emissions from manure of cattle based on gross energy intake and feed quality.
    
    For the equation used, see IPCC "2019 Refinement to the 2006 IPCC Guidelines for National Greenhouse Gas Inventories", Equation 10.23. This equation has been modified to allow daily animal-level predictions.

    Parameters
    ----------
    gross_energy_intake : list of float
        Daily time series of gross energy intake of the animal in MJ/day.
    DE_pct : list of float
        Daily time series of feed digestibility as the percentage of digestible energy in feed gross energy (0-100).
    ash_g_kgDM : list of float
        Daily time series of ash content of the feed in g/kg DM.
    grain_pct : list of float or None
        Daily time series of grain content of feed as the percentage of grain in dry matter (0-100). If not available, set to None.
    region : Region
        Region where the animal is located, as defined by IPCC (2019) Table 10.16.
    climate_zone : ClimateZone or None
        Climate zone where the animal is located, as defined by IPCC (2019) Table 10.17.
        Required when mcf_source is None or "IPCC_2019". Ignored when mcf_source is "FI_2024".
    manure_management_system : ManureManagementSystem
        Manure management system used for the animal, as defined by IPCC (2019) Table 10.17 and Table 10.21.
    is_lactating : list of bool
        Daily time series indicating whether the animal is lactating.
    mcf_source : str or None, optional
        Source table for the methane conversion factor (MCF).
        If None or "IPCC_2019", uses IPCC (2019) Table 10.17 (requires climate_zone). If "FI_2024", uses national MCF values from FI (2024), Table 5.3-7 (climate_zone is ignored). Default is None.
    
    Returns
    -------
    list of float
        Estimated daily methane emissions from manure of the animal in kg CH4/day.
    str
        Method used for the calculation.

    Raises
    ------
    ValueError
        If a parameter other than grain_pct is not provided or contains None values.
        If mcf_source is not a recognized value.
    """
    if region is None or is_lactating is None or None in is_lactating:
        raise ValueError("Region and lactation status must be provided to fetch B0 value from IPCC (2019) Table 10.16.")
    if manure_management_system is None:
        raise ValueError("Manure management system must be provided to fetch MCF value.")

    if mcf_source is None or mcf_source == "IPCC_2019":
        if climate_zone is None:
            raise ValueError("Climate zone must be provided to fetch MCF value from IPCC (2019) Table 10.17.")
        MCF = MCF_IPCC_2019_TABLE_10_17[climate_zone][manure_management_system]
        mcf_method = "IPCC (2019) Table 10.17"
    elif mcf_source == "FI_2024":
        MCF = MCF_FI_2024_TABLE_5_3_7[manure_management_system]
        mcf_method = "FI (2024) Table 5.3-7"
    else:
        raise ValueError(f"Unknown mcf_source '{mcf_source}'. Must be None, 'IPCC_2019', or 'FI_2024'.")

    try:
        VS, method = IPCC_2019_eq10_24(gross_energy_intake, DE_pct, ash_g_kgDM, grain_pct)
    except ValueError as e:
        raise ValueError(f"Error calculating volatile solid excretion using IPCC (2019) Eq. 10.24: {str(e)}")

    B0 = [_get_B0_IPCC_2019(lactation_status, region) for lactation_status in is_lactating]
    EF_manure_CH4_daily = [
        vs * b0 * 0.67 * MCF / 100
        for vs, b0 in zip(VS, B0)
    ]
    METHOD = ", ".join(["IPCC (2019) Eq. 10.23", method, mcf_method])
    return EF_manure_CH4_daily, METHOD


def IPCC_2019_eq10_23_FI(gross_energy_intake: list[float], DE_pct: list[float], ash_g_kgDM: list[float], grain_pct: list[float | None] | None, region: Region, climate_zone: ClimateZone | None, manure_management_system: ManureManagementSystem, is_lactating: list[bool]) -> tuple[list[float], str]:
    """Predict daily methane emissions from manure using IPCC (2019) Eq. 10.23 with Finnish national methane conversion factors.

    Wrapper around IPCC_2019_eq10_23 that uses MCF values from FI (2024) Table 5.3-7, instead of IPCC (2019) Table 10.17. The climate_zone parameter is accepted for interface compatibility but is ignored.

    See IPCC_2019_eq10_23 for full parameter documentation.
    """
    return IPCC_2019_eq10_23(
        gross_energy_intake=gross_energy_intake,
        DE_pct=DE_pct,
        ash_g_kgDM=ash_g_kgDM,
        grain_pct=grain_pct,
        region=region,
        climate_zone=climate_zone,
        manure_management_system=manure_management_system,
        is_lactating=is_lactating,
        mcf_source="FI_2024",
    )


def _get_B0_IPCC_2019(is_lactating: bool, region: Region) -> float:
    """Fetch default value for maximum methane producing capacity (B0) from IPCC (2019) Table 10.16a, based on lactation status and region.

    Parameters
    ----------
    is_lactating : bool
        Whether the animal is lactating or not.
    region : Region
        Region where the animal is located.

    Returns
    -------
    float
        Default value for maximum methane producing capacity (B0) in m3 CH4/kg VS.
    """
    if is_lactating or region is None:
        raise ValueError("Lactation status and region must be provided to fetch B0 value from IPCC (2019) Table 10.16a.")

    B0 = None
    if is_lactating:                # IPCC (2019) Table 10.16a
        if (region == Region.NORTH_AMERICA
          or region == Region.WESTERN_EUROPE
          or region == Region.EASTERN_EUROPE
          or region == Region.OCEANIA):
            B0 = 0.24        
        elif region == Region.OTHER_REGION:
            B0 = 0.13
    elif not is_lactating:
        if region == Region.NORTH_AMERICA:
            B0 = 0.19
        elif region == Region.WESTERN_EUROPE:
            B0 = 0.18
        elif (region == Region.EASTERN_EUROPE or region == Region.OCEANIA):
            B0 = 0.17
        elif region == Region.OTHER_REGION:
            B0 = 0.13
    # "For other regions, low productivity is considered the default value for Tier 1 if not using the Tier 1a." (IPCC 2019, Table 10.16, footnote 1)"
    if B0 is None:
        raise ValueError("Could not determine B0 value from IPCC (2019) Table 10.16a based on provided lactation status and region. Please check the input values and ensure they are valid.")

    return B0

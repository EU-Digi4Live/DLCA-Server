"""Predict daily nitrous oxide emissions of cattle from manure management based on nitrogen excretion and manure management practices.

Functions:

    IPCC_2019_eq10_25(nitrogen_excretion: list[float], manure_management_system: ManureManagementSystem, nitrogen_input: list[float] | None = None) -> tuple[list[float], str]
    IPCC_2019_eq10_28(is_lactating: list[bool], climate_zone: ClimateZone, nitrogen_excretion: list[float], manure_management_system: ManureManagementSystem, nitrogen_input: list[float] | None = None, FRACgas: list[float] | None = None) -> tuple[list[float], str]
    IPCC_2019_eq10_29(is_lactating: list[bool], climate_zone: ClimateZone, nitrogen_excretion: list[float], manure_management_system: ManureManagementSystem, nitrogen_input: list[float] | None = None, FRACleach: list[float] | None = None) -> tuple[list[float], str]

"""

__all__ = ["IPCC_2019_eq10_25", "IPCC_2019_eq10_28", "IPCC_2019_eq10_29"]


from dlcattle.enums.IPCC_2019_Ch10_ManureManagementSystem import ManureManagementSystem
from dlcattle.enums.IPCC_2019_Ch10_ClimateZone import ClimateZone


EF3_IPCC_2019_TABLE_10_21 = {
    ManureManagementSystem.PASTURE: 0,  # The emissions are treated in N2O emissions from managed soils
    ManureManagementSystem.DAILY_SPREAD: 0,
    ManureManagementSystem.SOLID_STORAGE: 0.010,
    ManureManagementSystem.SOLID_STORAGE_COVERED: 0.01,
    ManureManagementSystem.SOLID_STORAGE_BULKING: 0.005,
    ManureManagementSystem.SOLID_STORAGE_ADDITIVES: 0.005,
    ManureManagementSystem.DRYLOT: 0.02,
    ManureManagementSystem.LIQUID_STORAGE_12_MONTHS_CRUST_COVER: 0.005,
    ManureManagementSystem.LIQUID_STORAGE_6_MONTHS_CRUST_COVER: 0.005,
    ManureManagementSystem.LIQUID_STORAGE_4_MONTHS_CRUST_COVER: 0.005,
    ManureManagementSystem.LIQUID_STORAGE_3_MONTHS_CRUST_COVER: 0.005,
    ManureManagementSystem.LIQUID_STORAGE_1_MONTH_CRUST_COVER: 0.005,
    ManureManagementSystem.LIQUID_STORAGE_12_MONTHS_WITHOUT_CRUST_COVER: 0,
    ManureManagementSystem.LIQUID_STORAGE_6_MONTHS_WITHOUT_CRUST_COVER: 0,
    ManureManagementSystem.LIQUID_STORAGE_4_MONTHS_WITHOUT_CRUST_COVER: 0,
    ManureManagementSystem.LIQUID_STORAGE_3_MONTHS_WITHOUT_CRUST_COVER: 0,
    ManureManagementSystem.LIQUID_STORAGE_1_MONTH_WITHOUT_CRUST_COVER: 0,
    ManureManagementSystem.LIQUID_STORAGE_12_MONTHS_COVER: 0.005,
    ManureManagementSystem.LIQUID_STORAGE_6_MONTHS_COVER: 0.005,
    ManureManagementSystem.LIQUID_STORAGE_4_MONTHS_COVER: 0.005,
    ManureManagementSystem.LIQUID_STORAGE_3_MONTHS_COVER: 0.005,
    ManureManagementSystem.LIQUID_STORAGE_1_MONTH_COVER: 0.005,
    ManureManagementSystem.UNCOVERED_ANAEROBIC_LAGOON: 0,
    ManureManagementSystem.PIT_STORAGE_1_MONTH: 0.002,
    ManureManagementSystem.PIT_STORAGE_3_MONTHS: 0.002,
    ManureManagementSystem.PIT_STORAGE_4_MONTHS: 0.002,
    ManureManagementSystem.PIT_STORAGE_6_MONTHS: 0.002,
    ManureManagementSystem.PIT_STORAGE_12_MONTHS: 0.002,
    ManureManagementSystem.ANAEROBIC_DIGESTER_LOW_LEAKAGE_BEST_TECHNOLOGY_HIGH_STORAGE: 0.0006,
    ManureManagementSystem.ANAEROBIC_DIGESTER_LOW_LEAKAGE_HIGH_TECHNOLOGY_LOW_STORAGE: 0.0006,
    ManureManagementSystem.ANAEROBIC_DIGESTER_LOW_LEAKAGE_HIGH_TECHNOLOGY_OPEN_STORAGE: 0.0006,
    ManureManagementSystem.ANAEROBIC_DIGESTER_HIGH_LEAKAGE_LOW_TECHNOLOGY_HIGH_STORAGE: 0.0006,
    ManureManagementSystem.ANAEROBIC_DIGESTER_HIGH_LEAKAGE_LOW_TECHNOLOGY_LOW_STORAGE: 0.0006,
    ManureManagementSystem.ANAEROBIC_DIGESTER_HIGH_LEAKAGE_LOW_TECHNOLOGY_OPEN_STORAGE: 0.0006,
    ManureManagementSystem.BURNED_FOR_FUEL: 0,  # The emissions are reported under the IPCC category 'Fuel Combustion'
    ManureManagementSystem.DEEP_BEDDING_LESS_THAN_1_MONTH_NO_MIXING: 0.01,
    ManureManagementSystem.DEEP_BEDDING_MORE_THAN_1_MONTH_NO_MIXING: 0.01,
    ManureManagementSystem.DEEP_BEDDING_LESS_THAN_1_MONTH_ACTIVE_MIXING: 0.07,
    ManureManagementSystem.DEEP_BEDDING_MORE_THAN_1_MONTH_ACTIVE_MIXING: 0.07,
    ManureManagementSystem.COMPOSTING_INVESSEL: 0.006,
    ManureManagementSystem.COMPOSTING_STATIC_PILE: 0.010,
    ManureManagementSystem.COMPOSTING_INTENSIVE_WINDROW: 0.005,
    ManureManagementSystem.COMPOSTING_PASSIVE_WINDROW: 0.005,
    ManureManagementSystem.AEROBIC_TREATMENT_NATURAL: 0.01,
    ManureManagementSystem.AEROBIC_TREATMENT_FORCED: 0.005,
}

FRAC_IPCC_2019_TABLE_10_22 = {
    "lactating": {
        ManureManagementSystem.UNCOVERED_ANAEROBIC_LAGOON: { "FRACgas": 0.35, "FRACleach": 0 },
        ManureManagementSystem.LIQUID_STORAGE_1_MONTH_CRUST_COVER: { "FRACgas": 0.30, "FRACleach": 0 },
        ManureManagementSystem.LIQUID_STORAGE_3_MONTHS_CRUST_COVER: { "FRACgas": 0.30, "FRACleach": 0 },
        ManureManagementSystem.LIQUID_STORAGE_4_MONTHS_CRUST_COVER: { "FRACgas": 0.30, "FRACleach": 0 },
        ManureManagementSystem.LIQUID_STORAGE_6_MONTHS_CRUST_COVER: { "FRACgas": 0.30, "FRACleach": 0 },
        ManureManagementSystem.LIQUID_STORAGE_12_MONTHS_CRUST_COVER: { "FRACgas": 0.30, "FRACleach": 0 },
        ManureManagementSystem.LIQUID_STORAGE_1_MONTH_WITHOUT_CRUST_COVER: { "FRACgas": 0.48, "FRACleach": 0 },
        ManureManagementSystem.LIQUID_STORAGE_3_MONTHS_WITHOUT_CRUST_COVER: { "FRACgas": 0.48, "FRACleach": 0 },
        ManureManagementSystem.LIQUID_STORAGE_4_MONTHS_WITHOUT_CRUST_COVER: { "FRACgas": 0.48, "FRACleach": 0 },
        ManureManagementSystem.LIQUID_STORAGE_6_MONTHS_WITHOUT_CRUST_COVER: { "FRACgas": 0.48, "FRACleach": 0 },
        ManureManagementSystem.LIQUID_STORAGE_12_MONTHS_WITHOUT_CRUST_COVER: { "FRACgas": 0.48, "FRACleach": 0 },
        ManureManagementSystem.LIQUID_STORAGE_1_MONTH_COVER: { "FRACgas": 0.10, "FRACleach": 0 },
        ManureManagementSystem.LIQUID_STORAGE_3_MONTHS_COVER: { "FRACgas": 0.10, "FRACleach": 0 },
        ManureManagementSystem.LIQUID_STORAGE_4_MONTHS_COVER: { "FRACgas": 0.10, "FRACleach": 0 },
        ManureManagementSystem.LIQUID_STORAGE_6_MONTHS_COVER: { "FRACgas": 0.10, "FRACleach": 0 },
        ManureManagementSystem.LIQUID_STORAGE_12_MONTHS_COVER: { "FRACgas": 0.10, "FRACleach": 0 },
        ManureManagementSystem.PIT_STORAGE_1_MONTH: { "FRACgas": 0.28, "FRACleach": 0 },
        ManureManagementSystem.PIT_STORAGE_3_MONTHS: { "FRACgas": 0.28, "FRACleach": 0 },
        ManureManagementSystem.PIT_STORAGE_4_MONTHS: { "FRACgas": 0.28, "FRACleach": 0 },
        ManureManagementSystem.PIT_STORAGE_6_MONTHS: { "FRACgas": 0.28, "FRACleach": 0 },
        ManureManagementSystem.PIT_STORAGE_12_MONTHS: { "FRACgas": 0.28, "FRACleach": 0 },
        ManureManagementSystem.DAILY_SPREAD: { "FRACgas": 0.07, "FRACleach": 0 },
        ManureManagementSystem.SOLID_STORAGE_COVERED: { "FRACgas": 0.14, "FRACleach": 0 },
        ManureManagementSystem.SOLID_STORAGE_BULKING: { "FRACgas": 0.38, "FRACleach": 0.02 },
        ManureManagementSystem.SOLID_STORAGE_ADDITIVES: { "FRACgas": 0.11, "FRACleach": 0.02 },
        ManureManagementSystem.SOLID_STORAGE: { "FRACgas": 0.30, "FRACleach": 0 },
        ManureManagementSystem.DRYLOT: { "FRACgas": 0.30, "FRACleach": 0.02 },
        ManureManagementSystem.ANAEROBIC_DIGESTER_LOW_LEAKAGE_BEST_TECHNOLOGY_HIGH_STORAGE: { "FRACgas": 0.3, "FRACleach": 0 }, # 0.05 – 0.50, Nitrogen losses from digestate storage strongly depend on the digestate composition and on the storage cover. Digestate with a low dry matter content and no cover can loose up to 0.5 of nitrogen. The lower range of 0.05 losses is valid for digestate with a high dry matter content and a cover. The ranges indicated also apply to co-digestates. It is advised to use the liquid slurry without cover for uncovered digestate.
        ManureManagementSystem.ANAEROBIC_DIGESTER_LOW_LEAKAGE_HIGH_TECHNOLOGY_LOW_STORAGE: { "FRACgas": 0.3, "FRACleach": 0 },
        ManureManagementSystem.ANAEROBIC_DIGESTER_LOW_LEAKAGE_HIGH_TECHNOLOGY_OPEN_STORAGE: { "FRACgas": 0.3, "FRACleach": 0 },
        ManureManagementSystem.ANAEROBIC_DIGESTER_HIGH_LEAKAGE_LOW_TECHNOLOGY_HIGH_STORAGE: { "FRACgas": 0.3, "FRACleach": 0 },
        ManureManagementSystem.ANAEROBIC_DIGESTER_HIGH_LEAKAGE_LOW_TECHNOLOGY_LOW_STORAGE: { "FRACgas": 0.3, "FRACleach": 0 },
        ManureManagementSystem.ANAEROBIC_DIGESTER_HIGH_LEAKAGE_LOW_TECHNOLOGY_OPEN_STORAGE: { "FRACgas": 0.3, "FRACleach": 0 },
        ManureManagementSystem.BURNED_FOR_FUEL: { "FRACgas": None, "FRACleach": None },
        ManureManagementSystem.DEEP_BEDDING_LESS_THAN_1_MONTH_NO_MIXING: { "FRACgas": 0.25, "FRACleach": 0.035 },
        ManureManagementSystem.COMPOSTING_INVESSEL: { "FRACgas": 0.45, "FRACleach": 0 },
        ManureManagementSystem.COMPOSTING_STATIC_PILE: { "FRACgas": 0.50, "FRACleach": 0.06 },
        ManureManagementSystem.COMPOSTING_INTENSIVE_WINDROW: { "FRACgas": 0.50, "FRACleach": 0.06 },
        ManureManagementSystem.COMPOSTING_PASSIVE_WINDROW: { "FRACgas": 0.45, "FRACleach": 0.04 },
        ManureManagementSystem.AEROBIC_TREATMENT_NATURAL: { "FRACgas": None, "FRACleach": 0 },  # No data indicates that no literature values were found, nor was there adequate certainty in providing a surrogate value. Country specific values should be used, or a surrogate should be selected from the table and justified based on consideration of factors controlling rates of volatilisation in the management system.
        ManureManagementSystem.AEROBIC_TREATMENT_FORCED: { "FRACgas": 0.85, "FRACleach": 0 },
    },
    "not_lactating": {
        ManureManagementSystem.UNCOVERED_ANAEROBIC_LAGOON: { "FRACgas": 0.35, "FRACleach": 0 },
        ManureManagementSystem.LIQUID_STORAGE_1_MONTH_CRUST_COVER: { "FRACgas": 0.30, "FRACleach": 0 },
        ManureManagementSystem.LIQUID_STORAGE_3_MONTHS_CRUST_COVER: { "FRACgas": 0.30, "FRACleach": 0 },
        ManureManagementSystem.LIQUID_STORAGE_4_MONTHS_CRUST_COVER: { "FRACgas": 0.30, "FRACleach": 0 },
        ManureManagementSystem.LIQUID_STORAGE_6_MONTHS_CRUST_COVER: { "FRACgas": 0.30, "FRACleach": 0 },
        ManureManagementSystem.LIQUID_STORAGE_12_MONTHS_CRUST_COVER: { "FRACgas": 0.30, "FRACleach": 0 },
        ManureManagementSystem.LIQUID_STORAGE_1_MONTH_WITHOUT_CRUST_COVER: { "FRACgas": 0.48, "FRACleach": 0 },
        ManureManagementSystem.LIQUID_STORAGE_3_MONTHS_WITHOUT_CRUST_COVER: { "FRACgas": 0.48, "FRACleach": 0 },
        ManureManagementSystem.LIQUID_STORAGE_4_MONTHS_WITHOUT_CRUST_COVER: { "FRACgas": 0.48, "FRACleach": 0 },
        ManureManagementSystem.LIQUID_STORAGE_6_MONTHS_WITHOUT_CRUST_COVER: { "FRACgas": 0.48, "FRACleach": 0 },
        ManureManagementSystem.LIQUID_STORAGE_12_MONTHS_WITHOUT_CRUST_COVER: { "FRACgas": 0.48, "FRACleach": 0 },
        ManureManagementSystem.LIQUID_STORAGE_1_MONTH_COVER: { "FRACgas": 0.10, "FRACleach": 0 },
        ManureManagementSystem.LIQUID_STORAGE_3_MONTHS_COVER: { "FRACgas": 0.10, "FRACleach": 0 },
        ManureManagementSystem.LIQUID_STORAGE_4_MONTHS_COVER: { "FRACgas": 0.10, "FRACleach": 0 },
        ManureManagementSystem.LIQUID_STORAGE_6_MONTHS_COVER: { "FRACgas": 0.10, "FRACleach": 0 },
        ManureManagementSystem.LIQUID_STORAGE_12_MONTHS_COVER: { "FRACgas": 0.10, "FRACleach": 0 },
        ManureManagementSystem.PIT_STORAGE_1_MONTH: { "FRACgas": 0.25, "FRACleach": 0 },
        ManureManagementSystem.PIT_STORAGE_3_MONTHS: { "FRACgas": 0.25, "FRACleach": 0 },
        ManureManagementSystem.PIT_STORAGE_4_MONTHS: { "FRACgas": 0.25, "FRACleach": 0 },
        ManureManagementSystem.PIT_STORAGE_6_MONTHS: { "FRACgas": 0.25, "FRACleach": 0 },
        ManureManagementSystem.PIT_STORAGE_12_MONTHS: { "FRACgas": 0.25, "FRACleach": 0 },
        ManureManagementSystem.DAILY_SPREAD: { "FRACgas": 0.07, "FRACleach": 0 },
        ManureManagementSystem.SOLID_STORAGE_COVERED: { "FRACgas": 0.22, "FRACleach": 0 },
        ManureManagementSystem.SOLID_STORAGE_BULKING: { "FRACgas": 0.58, "FRACleach": 0.02 },
        ManureManagementSystem.SOLID_STORAGE_ADDITIVES: { "FRACgas": 0.17, "FRACleach": 0.02 },
        ManureManagementSystem.SOLID_STORAGE: { "FRACgas": 0.45, "FRACleach": 0 },
        ManureManagementSystem.DRYLOT: { "FRACgas": 0.30, "FRACleach": 0.02 },
        ManureManagementSystem.ANAEROBIC_DIGESTER_LOW_LEAKAGE_BEST_TECHNOLOGY_HIGH_STORAGE: { "FRACgas": 0.3, "FRACleach": 0 }, # 0.05 – 0.50, Nitrogen losses from digestate storage strongly depend on the digestate composition and on the storage cover. Digestate with a low dry matter content and no cover can loose up to 0.5 of nitrogen. The lower range of 0.05 losses is valid for digestate with a high dry matter content and a cover. The ranges indicated also apply to co-digestates. It is advised to use the liquid slurry without cover for uncovered digestate.
        ManureManagementSystem.ANAEROBIC_DIGESTER_LOW_LEAKAGE_HIGH_TECHNOLOGY_LOW_STORAGE: { "FRACgas": 0.3, "FRACleach": 0 },
        ManureManagementSystem.ANAEROBIC_DIGESTER_LOW_LEAKAGE_HIGH_TECHNOLOGY_OPEN_STORAGE: { "FRACgas": 0.3, "FRACleach": 0 },
        ManureManagementSystem.ANAEROBIC_DIGESTER_HIGH_LEAKAGE_LOW_TECHNOLOGY_HIGH_STORAGE: { "FRACgas": 0.3, "FRACleach": 0 },
        ManureManagementSystem.ANAEROBIC_DIGESTER_HIGH_LEAKAGE_LOW_TECHNOLOGY_LOW_STORAGE: { "FRACgas": 0.3, "FRACleach": 0 },
        ManureManagementSystem.ANAEROBIC_DIGESTER_HIGH_LEAKAGE_LOW_TECHNOLOGY_OPEN_STORAGE: { "FRACgas": 0.3, "FRACleach": 0 },
        ManureManagementSystem.BURNED_FOR_FUEL: { "FRACgas": None, "FRACleach": None },
        ManureManagementSystem.DEEP_BEDDING_LESS_THAN_1_MONTH_NO_MIXING: { "FRACgas": 0.25, "FRACleach": 0.035 },
        ManureManagementSystem.COMPOSTING_INVESSEL: { "FRACgas": 0.60, "FRACleach": 0 },
        ManureManagementSystem.COMPOSTING_STATIC_PILE: { "FRACgas": 0.65, "FRACleach": 0.06 },
        ManureManagementSystem.COMPOSTING_INTENSIVE_WINDROW: { "FRACgas": 0.65, "FRACleach": 0.06 },
        ManureManagementSystem.COMPOSTING_PASSIVE_WINDROW: { "FRACgas": 0.60, "FRACleach": 0.04 },
        ManureManagementSystem.AEROBIC_TREATMENT_NATURAL: { "FRACgas": None, "FRACleach": 0 },  # No data indicates that no literature values were found, nor was there adequate certainty in providing a surrogate value. Country specific values should be used, or a surrogate should be selected from the table and justified based on consideration of factors controlling rates of volatilisation in the management system.
        ManureManagementSystem.AEROBIC_TREATMENT_FORCED: { "FRACgas": 0.85, "FRACleach": 0 },
    }
}

EF4_IPCC_2019_TABLE_11_3 = {
    ClimateZone.COOL_MOIST: 0.014,
    ClimateZone.BOREAL_MOIST: 0.014,
    ClimateZone.WARM_MOIST: 0.014,
    ClimateZone.TROPICAL_MONTANE: 0.014,
    ClimateZone.TROPICAL_WET: 0.014,
    ClimateZone.TROPICAL_MOIST: 0.014,
    ClimateZone.COOL_DRY: 0.005,
    ClimateZone.BOREAL_DRY: 0.005,
    ClimateZone.WARM_DRY: 0.005,
    ClimateZone.TROPICAL_DRY: 0.005,
}

EF5_IPCC_2019_TABLE_11_3 = 0.011

def _involves_anaerobic_digestion(manure_management_system):
    involves_anaerobic_digestion = manure_management_system in {
        ManureManagementSystem.ANAEROBIC_DIGESTER_LOW_LEAKAGE_BEST_TECHNOLOGY_HIGH_STORAGE,
        ManureManagementSystem.ANAEROBIC_DIGESTER_LOW_LEAKAGE_HIGH_TECHNOLOGY_LOW_STORAGE,
        ManureManagementSystem.ANAEROBIC_DIGESTER_LOW_LEAKAGE_HIGH_TECHNOLOGY_OPEN_STORAGE,
        ManureManagementSystem.ANAEROBIC_DIGESTER_HIGH_LEAKAGE_LOW_TECHNOLOGY_HIGH_STORAGE,
        ManureManagementSystem.ANAEROBIC_DIGESTER_HIGH_LEAKAGE_LOW_TECHNOLOGY_LOW_STORAGE,
        ManureManagementSystem.ANAEROBIC_DIGESTER_HIGH_LEAKAGE_LOW_TECHNOLOGY_OPEN_STORAGE,
    }
    return involves_anaerobic_digestion


def IPCC_2019_eq10_25(nitrogen_excretion: list[float], manure_management_system: ManureManagementSystem, nitrogen_input: list[float] | None = None) -> tuple[list[float], str]:
    """Predict daily direct nitrous oxide emissions from manure management of cattle based on nitrogen excretion and nitrogen input.

    For the equation used, see IPCC (2019) "2019 Refinement to the 2006 IPCC Guidelines for National Greenhouse Gas Inventories", Equation 10.25. This equation has been modified to allow daily animal-level predictions.

    Parameters
    ----------
    nitrogen_excretion : list of float
        Daily time series of nitrogen excretion of the animal in kg N/day.
    manure_management_system : ManureManagementSystem
        Manure management system used for the animal, as defined by IPCC (2019) Table 10.17 and Table 10.21.
    nitrogen_input : list of float | None
        Daily time series of nitrogen input via co-digestate in kg N/day, where the manure management system involves anaerobic digestion. Can be None if not applicable.

    Returns
    -------
    list of float
        Estimated direct nitrous oxide emissions from manure management of the animal in kg N2O/day.
    str
        Method used for the calculation.

    Raises
    ------
    ValueError
        If nitrogen excretion or manure management system is not provided or if nitrogen input is required (i.e., if manure management system involves anaerobic digestion) but not provided.
    """

    if nitrogen_excretion is None or manure_management_system is None:
        raise ValueError("Nitrogen excretion and manure management system must be provided to calculate direct nitrous oxide emissions from manure management using IPCC (2019) Eq. 10.25.")
    is_anaerobic_digestion = _involves_anaerobic_digestion(manure_management_system)
    if is_anaerobic_digestion and nitrogen_input is None:
        raise ValueError("Nitrogen input must be provided when the manure management system involves anaerobic digestion.")

    EF3 = EF3_IPCC_2019_TABLE_10_21[manure_management_system]
    N_cdg = nitrogen_input if is_anaerobic_digestion else [0.0] * len(nitrogen_excretion)
    direct_N2O_emissions = [
        (ne + nc) * EF3 * 44/28
        for ne, nc in zip(nitrogen_excretion, N_cdg)
    ]
    METHOD = "IPCC (2019) Eq. 10.25"
    return direct_N2O_emissions, METHOD


def IPCC_2019_eq10_28(is_lactating: list[bool], climate_zone: ClimateZone, nitrogen_excretion: list[float], manure_management_system: ManureManagementSystem, nitrogen_input: list[float] | None = None, FRACgas: list[float] | None = None) -> tuple[list[float], str]:
    """Predict daily indirect nitrous oxide emissions due to volatilisation from manure management of cattle based on nitrogen excretion, manure management system, and nitrogen input.

    For the equation used, see IPCC (2019) "2019 Refinement to the 2006 IPCC Guidelines for National Greenhouse Gas Inventories", Equation 10.28. This equation has been modified to allow daily animal-level predictions.

    Parameters
    ----------
    is_lactating : list of bool
        Daily time series of whether the animal is lactating.
    nitrogen_excretion : list of float
        Daily time series of nitrogen excretion of the animal in kg N/day.
    manure_management_system : ManureManagementSystem
        Manure management system used for the animal, as defined by IPCC (2019) Table 10.17 and Table 10.21.
    climate_zone : ClimateZone
        Climate zone of the location where the animal is raised, as defined by IPCC (2019) Table 10.17
    nitrogen_input : list of float or None
        Daily time series of nitrogen input via co-digestate to the manure management system in kg N/day. Required if the manure management system involves anaerobic digestion.
    FRACgas : list of float or None
        Fraction of nitrogen lost as ammonia (NH3) and nitrogen oxides (NOx) to the atmosphere in the manure management system. If None, the function will look up the value based on the lactation status and manure management system as defined by IPCC (2019) Table 10.22. If provided, the function will use the provided value and ignore the lookup. This allows for user-provided values when the default values are not applicable or when country-specific values are available.

    Returns
    -------
    list of float
        Estimated indirect nitrous oxide emissions from manure management of the animal in kg N2O/day.
    str
        Method used for the calculation.
    """

    if climate_zone is None:
        raise ValueError("Climate zone must be provided to calculate indirect nitrous oxide emissions due to volatilisation from manure management using IPCC (2019) Eq. 10.28.")

    EF4 = EF4_IPCC_2019_TABLE_11_3[climate_zone]
    N_volatilisation, method = _get_N_volatilisation_IPCC_2019_eq10_26(is_lactating, nitrogen_excretion, manure_management_system, nitrogen_input, FRACgas)

    indirect_N2O_volatilisation = [nv * EF4 * 44/28 for nv in N_volatilisation]
    METHOD = ", ".join([method, "IPCC (2019) Eq. 10.28"])
    return indirect_N2O_volatilisation, METHOD


def IPCC_2019_eq10_29(is_lactating: list[bool], climate_zone: ClimateZone, nitrogen_excretion: list[float], manure_management_system: ManureManagementSystem, nitrogen_input: list[float] | None = None, FRACleach: float | None = None) -> tuple[list[float], str]:
    """Predict daily indirect nitrous oxide emissions due to leaching from manure management of cattle based on nitrogen excretion, manure management system, and nitrogen input.

    For the equation used, see IPCC (2019) "2019 Refinement to the 2006 IPCC Guidelines for National Greenhouse Gas Inventories", Equation 10.29. This equation has been modified to allow daily animal-level predictions.

    Parameters
    ----------
    is_lactating : list of bool
        Daily time series of whether the animal is lactating.
    nitrogen_excretion : list of float
        Daily time series of nitrogen excretion of the animal in kg N/day.
    manure_management_system : ManureManagementSystem
        Manure management system used for the animal, as defined by IPCC (2019) Table 10.17 and Table 10.21.
    climate_zone : ClimateZone
        Climate zone of the location where the animal is raised, as defined by IPCC (2019) Table 10.17
    nitrogen_input : list of float or None
        Daily time series of nitrogen input via co-digestate to the manure management system in kg N/day. Required if the manure management system involves anaerobic digestion.
    FRACleach : list of float or None
        Fraction of nitrogen lost as leaching in the manure management system. If None, the function will look up the value based on the lactation status and manure management system as defined by IPCC (2019) Table 10.22. If provided, the function will use the provided value and ignore the lookup. This allows for user-provided values when the default values are not applicable or when country-specific values are available.

    Returns
    -------
    list of float
        Estimated indirect nitrous oxide emissions from manure management of the animal in kg N2O/day.
    str
        Method used for the calculation.
    """

    if climate_zone is None:
        raise ValueError("Climate zone must be provided to calculate indirect nitrous oxide emissions due to leaching from manure management using IPCC (2019) Eq. 10.29.")

    EF5 = EF5_IPCC_2019_TABLE_11_3
    N_leaching, method = _get_N_leaching_IPCC_2019_eq10_27(is_lactating, nitrogen_excretion, manure_management_system, nitrogen_input, FRACleach)
    indirect_N2O_leaching = [nl * EF5 * 44/28 for nl in N_leaching]
    METHOD = ", ".join([method, "IPCC (2019) Eq. 10.29"])
    return indirect_N2O_leaching, METHOD


def _get_N_volatilisation_IPCC_2019_eq10_26(is_lactating: list[bool], nitrogen_excretion: list[float], manure_management_system: ManureManagementSystem, nitrogen_input: list[float] | None = None, FRACgas: list[float] | None = None) -> tuple[list[float], str]:
    """Predict daily nitrogen losses due to volatilisation from manure management of cattle based on nitrogen excretion, manure management system, and nitrogen input.

    For the equation used, see IPCC (2019) "2019 Refinement to the 2006 IPCC Guidelines for National Greenhouse Gas Inventories", Equation 10.26. This equation has been modified to allow daily animal-level predictions.

    Parameters
    ----------
    is_lactating : list of bool
        Daily time series of whether the animal is lactating.
    nitrogen_excretion : list of float
        Daily time series of nitrogen excretion of the animal in kg N/day.
    manure_management_system : ManureManagementSystem
        Manure management system used for the animal, as defined by IPCC (2019) Table 10.17 and Table 10.21.
    nitrogen_input : list of float or None
        Daily time series of nitrogen input via co-digestate to the manure management system in kg N/day. Required if the manure management system involves anaerobic digestion.
    FRACgas : list of float or None
        Daily time series of fraction of nitrogen lost as ammonia (NH3) and nitrogen oxides (NOx) to the atmosphere in the manure management system. If None, the function will look up the value based on the lactation status and manure management system as defined by IPCC (2019) Table 10.22. If provided, the function will use the provided value and ignore the lookup. This allows for user-provided values when the default values are not applicable or when country-specific values are available.

    Returns
    -------
    list of float
        Estimated indirect nitrous oxide emissions from manure management of the animal in kg N/day.
    str
        Method used for the calculation.

    Raises
    ------
    ValueError
        If nitrogen excretion, manure management system, or lactation status is not provided, or if nitrogen input is required (i.e., if manure management system involves anaerobic digestion) but not provided. Also, raises ValueError if FRACgas value is not provided and not found in the lookup table for the given lactation status and manure management system.
    """

    if nitrogen_excretion is None or manure_management_system is None:
        raise ValueError("Nitrogen excretion and manure management system must be provided to calculate indirect nitrous oxide emissions due to volatilisation from manure management using IPCC (2019) Eq. 10.26.")

    fracgas_override = FRACgas is not None
    if not fracgas_override and (is_lactating is None or None in is_lactating):
        raise ValueError("Lactation status must be provided to look up the fraction of nitrogen lost due to volatilisation, as defined by IPCC (2019) Table 10.22.")
    if fracgas_override and None in FRACgas:
        raise ValueError("Fraction of nitrogen lost to the atmosphere (FRACgas) must not contain None values. Set FRACgas = None to use the default IPCC (2019) values.")
    if fracgas_override and len(FRACgas) != len(nitrogen_excretion):
        raise ValueError("Length of FRACgas must match the length of daily nitrogen excretion.")

    is_anaerobic_digestion = _involves_anaerobic_digestion(manure_management_system)
    if is_anaerobic_digestion and nitrogen_input is None:
        raise ValueError("Nitrogen input must be provided when the manure management system involves anaerobic digestion.")

    if not fracgas_override:
        FRACgas= [
            _get_FRACgas_or_FRACleach_IPCC_2019(lactation_status, manure_management_system, "FRACgas")
            for lactation_status in is_lactating]     # May result in None
        if FRACgas is not None and None in FRACgas:
            raise ValueError("FRACgas value is required to calculate indirect nitrous oxide emissions due to volatilisation from manure management using IPCC (2019) Eq. 10.26, but no value was found for the given lactation status and manure management system in Table 10.22, and no user-provided value was given.")

    N_cdg = nitrogen_input if is_anaerobic_digestion else [0.0] * len(nitrogen_excretion)
    indirect_N2O_volatilisation = [
        (ne + nc) * frac_gas
        for ne, nc, frac_gas in zip(nitrogen_excretion, N_cdg, FRACgas)
    ]
    METHOD = "IPCC (2019) Eq. 10.26"
    if fracgas_override:
        if min(FRACgas) == max(FRACgas):
            fracgas_value = FRACgas[0]
        else:
            fracgas_value = f"{min(FRACgas)}..{max(FRACgas)}"
        METHOD += f", FRACgas override={fracgas_value}"
    return indirect_N2O_volatilisation, METHOD


def _get_N_leaching_IPCC_2019_eq10_27(is_lactating: list[bool], nitrogen_excretion: list[float], manure_management_system: ManureManagementSystem, nitrogen_input: list[float] | None = None, FRACleach: list[float] | None = None) -> tuple[list[float], str]:
    """Predict daily nitrogen losses due to leaching from manure management of cattle based on nitrogen excretion, manure management system, and nitrogen input.

    For the equation used, see IPCC (2019) "2019 Refinement to the 2006 IPCC Guidelines for National Greenhouse Gas Inventories", Equation 10.27. This equation has been modified to allow daily animal-level predictions.

    Parameters
    ----------
    is_lactating : list of bool
        Daily time series of whether the animal is lactating.
    nitrogen_excretion : list of float
        Daily time series of nitrogen excretion of the animal in kg N/day.
    manure_management_system : ManureManagementSystem
        Manure management system used for the animal, as defined by IPCC (2019) Table 10.17 and Table 10.21.
    nitrogen_input : list of float or None
        Daily time series of nitrogen input via co-digestate to the manure management system in kg N/day. Required if the manure management system involves anaerobic digestion.
    FRACleach : list of float or None
        Fraction of nitrogen lost as leaching in the manure management system. If None, the function will look up the value based on the lactation status and manure management system as defined by IPCC (2019) Table 10.22. If provided, the function will use the provided value and ignore the lookup. This allows for user-provided values when the default values are not applicable or when country-specific values are available.

    Returns
    -------
    list of float
        Estimated indirect nitrous oxide emissions from manure management of the animal in kg N/day.
    
    Raises
    ------
    ValueError
        If nitrogen excretion, manure management system, or lactation status is not provided, or if nitrogen input is required (i.e., if manure management system involves anaerobic digestion) but not provided.
    """

    if nitrogen_excretion is None or manure_management_system is None:
        raise ValueError("Nitrogen excretion and manure management system must be provided to calculate indirect nitrous oxide emissions due to leaching from manure management using IPCC (2019) Eq. 10.27.")

    fracleach_override = FRACleach is not None
    if not fracleach_override and (is_lactating is None or None in is_lactating):
        raise ValueError("Lactation status must be provided to look up the fraction of nitrogen lost due to leaching, as defined by IPCC (2019) Table 10.22.")
    if fracleach_override and None in FRACleach:
        raise ValueError("Fraction of nitrogen lost due to leaching (FRACleach) must not contain None values. Set FRACleach = None to use the default IPCC (2019) values.")
    if fracleach_override and len(FRACleach) != len(nitrogen_excretion):
        raise ValueError("Length of FRACleach must match the length of daily nitrogen excretion.")

    is_anaerobic_digestion = _involves_anaerobic_digestion(manure_management_system)
    if is_anaerobic_digestion and nitrogen_input is None:
        raise ValueError("Nitrogen input must be provided when the manure management system involves anaerobic digestion.")

    if not fracleach_override:
        FRACleach = [
            _get_FRACgas_or_FRACleach_IPCC_2019(lactation_status, manure_management_system, "FRACleach")
            for lactation_status in is_lactating] 
        if FRACleach is not None and None in FRACleach:
            raise ValueError("FRACleach value is required to calculate indirect nitrous oxide emissions due to volatilisation from manure management using IPCC (2019) Eq. 10.26, but no value was found for the given lactation status and manure management system in Table 10.22, and no user-provided value was given.")
    N_cdg = nitrogen_input if is_anaerobic_digestion else [0.0] * len(nitrogen_excretion)
    indirect_N2O_leaching = [
        (ne + nc) * frac_leach
        for ne, nc, frac_leach in zip(nitrogen_excretion, N_cdg, FRACleach)
    ]
    METHOD = "IPCC (2019) Eq. 10.27"
    if fracleach_override:
        if min(FRACleach) == max(FRACleach):
            fracleach_value = FRACleach[0]
        else:
            fracleach_value = f"{min(FRACleach)}..{max(FRACleach)}"
        METHOD += f", FRACleach override={fracleach_value}"
    return indirect_N2O_leaching, METHOD


def _get_FRACgas_or_FRACleach_IPCC_2019(lactation_status: bool, manure_management_system: ManureManagementSystem, fraction_key: str) -> float | None:
    """Look up the fraction of nitrogen lost due to volatilisation or leaching in the manure management system based on lactation status and manure management system, as defined by IPCC (2019) Table 10.22.
    
    Parameters
    ----------
    lactation_status : bool
        Whether the animal is lactating or not.
    manure_management_system : ManureManagementSystem
        Manure management system used for the animal.
    fraction_key : "FRACgas" or "FRACleach"
        Key to specify whether to look up the fraction of nitrogen lost as gas (ammonia and nitrogen oxides) or as leaching.
    
    Returns
    -------
    float or None
        The fraction of nitrogen lost due to volatilisation or leaching, or None if not found in the IPCC (2019) Table 10.22.
    """
    if fraction_key not in {"FRACgas", "FRACleach"}:
        raise ValueError("fraction_key must be either 'FRACgas' or 'FRACleach'.")
    lactation_key = "lactating" if lactation_status else "not_lactating"
    try:
        FRAC = FRAC_IPCC_2019_TABLE_10_22[lactation_key][manure_management_system][fraction_key]
    except KeyError:
        FRAC = None
    return FRAC

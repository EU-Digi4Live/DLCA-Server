"""Predict daily energy requirements of cattle based on animal characteristics.

Functions:

    IPCC_2019_eq10_3(gender: Gender, live_weight: list[float], is_lactating: list[bool], is_calf: list[bool] | None) -> tuple[list[float], str]
    IPCC_2019_eq10_4(net_energy_maintenance: list[float], activity_level: list[Activity]) -> tuple[list[float], str]
    IPCC_2019_eq10_8(milk_yield: list[float], fat_content: list[float]) -> tuple[list[float], str]
    IPCC_2019_eq10_13(net_energy_maintenance: list[float], is_pregnant: list[bool]) -> tuple[list[float], str]
    IPCC_2019_eq10_16_inverse(gender: Gender, gross_energy_intake: list[float], DE_pct: list[float], net_energy_maintenance: list[float], net_energy_activity: list[float], net_energy_lactation: list[float], net_energy_pregnancy: list[float]) -> tuple[list[float], str]
"""

__all__ = ["IPCC_2019_eq10_3", "IPCC_2019_eq10_4", "IPCC_2019_eq10_8", "IPCC_2019_eq10_13", "IPCC_2019_eq10_16_inverse"]

from dlcattle.enums.IPCC_2019_Ch10_Gender import Gender
from dlcattle.enums.IPCC_2019_Ch10_Activity import Activity
from dlcattle.intakes import gross_energy_intake


# IPCC 2019 Table 10.5
CA_IPCC_2019_COEFFICIENT_10_5 = {
    Activity.STALL: 0,
    Activity.PASTURE: 0.17,
    Activity.GRAZING_LARGE_AREAS: 0.36,
}


def IPCC_2019_eq10_3(gender: Gender, live_weight: list[float], is_lactating: list[bool], is_calf: list[bool] | None = None) -> tuple[list[float], str]:
    """Predict daily net energy requirement for maintenance of cattle from live weight, gender and lactation status of the animal.

    For the equation used, see IPCC (2019) "2019 Refinement to the 2006 IPCC Guidelines for National Greenhouse Gas Inventories", Equation 10.3.

    Parameters
    ----------
    gender : Gender
        Gender of the animal.
    live_weight : list of float
        Daily time series of live weight of the animal in kg.
    is_lactating : list of bool
        Daily time series indicating whether the animal is lactating.
    is_calf : list of bool or None, optional
        Daily time series indicating whether the animal is a calf.
        Required for bulls to distinguish calf vs. adult CF coefficient. If None for a bull, the function will raise a ValueError.
        Not required for cows or castrates, and will be ignored if provided for cows or castrates.

    Returns
    -------
    list of float
        Estimated net energy requirement for maintenance of the animal in MJ/day.
    
    Raises
    ------
    ValueError
        If gender, live weight or lactation status (required only for cows) is not provided.
    """
    if gender is None or live_weight is None or None in live_weight:
        raise ValueError("Gender and live weight must be provided to calculate net energy requirement for maintenance using IPCC (2019) Eq. 10.3.")
    if gender == Gender.FEMALE and is_lactating is None:
        raise ValueError("Lactation status must be provided for cows to calculate net energy requirement for maintenance using IPCC (2019) Eq. 10.3.")
    if gender == Gender.BULL and (is_calf is None or None in is_calf):
        raise ValueError("Calf status must be provided for bulls to calculate net energy requirement for maintenance using IPCC (2019) Eq. 10.3.")

    # IPCC 2019 Table 10.4
    if gender == Gender.CASTRATE:
        CF = [0.322 for _ in live_weight]
    elif gender == Gender.FEMALE:
        CF = [0.386 if lact else 0.322 for lact in is_lactating]
    elif gender == Gender.BULL:
        CF = [0.322 if calf else 0.370 for calf in is_calf]

    NEm_daily = [cf * lw ** 0.75 for cf, lw in zip(CF, live_weight)]
    METHOD = "IPCC (2019) Eq. 10.3"
    return NEm_daily, METHOD


def IPCC_2019_eq10_4(net_energy_maintenance: list[float], activity_level: list[Activity]) -> tuple[list[float], str]:
    """Predict daily net energy requirement for activity of cattle from net energy requirement for maintenance and activity level of the animal.

    For the equation used, see IPCC (2019) "2019 Refinement to the 2006 IPCC Guidelines for National Greenhouse Gas Inventories", Equation 10.4.

    Parameters
    ----------
    net_energy_maintenance : list of float
        Daily time series of net energy requirement for maintenance of the animal in MJ/day.
    activity_level : list of Activity
        Daily time series of activity level of the animal.

    Returns
    -------
    list of float
        Estimated net energy requirement for activity of the animal in MJ/day.
    str
        Method used for the calculation.

    Raises
    ------
    ValueError
        If net energy requirement for maintenance or activity level is not provided.
    """
    if net_energy_maintenance is None or None in net_energy_maintenance:
        raise ValueError("Net energy requirement for maintenance must be provided to calculate net energy requirement for activity using IPCC (2019) Eq. 10.4.")
    if activity_level is None or None in activity_level:
        raise ValueError("Activity level must be provided to calculate net energy requirement for activity using IPCC (2019) Eq. 10.4.")

    CA = [CA_IPCC_2019_COEFFICIENT_10_5[a] for a in activity_level]

    NEa_daily = [ca * nem for ca, nem in zip(CA, net_energy_maintenance)]
    METHOD = "IPCC (2019) Eq. 10.4"
    return NEa_daily, METHOD


def IPCC_2019_eq10_8(milk_yield: list[float], fat_content: list[float]) -> tuple[list[float], str]:
    """Predict daily net energy requirement for lactation from milk yield of the cow.

    For the equation used, see IPCC (2019) "2019 Refinement to the 2006 IPCC Guidelines for National Greenhouse Gas Inventories", Equation 10.8.

    Parameters
    ----------
    milk_yield : list of float
        Daily time series of milk yield of the animal in kg/day.
    fat_content : list of float
        Daily time series of fat content of the milk in percentage.

    Returns
    -------
    list of float
        Estimated net energy requirement for lactation of the animal in MJ/day.
    str
        Method used for the calculation.
    
    Raises
    ------
    ValueError
        If milk yield or fat content is not provided.
    """
    if (milk_yield is None or fat_content is None
      or None in milk_yield or None in fat_content):
        raise ValueError("Milk yield and fat content must be provided to calculate net energy requirement for lactation using IPCC (2019) Eq. 10.8.")

    NEl_daily = [milk * (1.47 + 0.40 * fat) for milk, fat in zip(milk_yield, fat_content)]
    METHOD = "IPCC (2019) Eq. 10.8"
    return NEl_daily, METHOD


def IPCC_2019_eq10_13(net_energy_maintenance: list[float], is_pregnant: list[bool]) -> tuple[list[float], str]:
    """Predict (average) daily net energy requirement for pregnancy of cows from net energy requirement for maintenance. This model spreads the net energy requirement for a 281-day gestation period averaged over an entire year.

    For the equation used, see IPCC (2019) "2019 Refinement to the 2006 IPCC Guidelines for National Greenhouse Gas Inventories", Equation 10.13.

    Parameters
    ----------
    net_energy_maintenance : list of float
        Daily time series of net energy requirement for maintenance of the animal in MJ/day.
    is_pregnant : list of bool
        Daily time series indicating whether the animal is pregnant.

    Returns
    -------
    list of float
        Estimated net energy requirement for pregnancy of the animal in MJ/day.
    str
        Method used for the calculation.
    
    Raises
    ------
    ValueError
        If net energy requirement for maintenance or gestation status is not provided.
    """
    if net_energy_maintenance is None or None in net_energy_maintenance:
        raise ValueError("Net energy requirement for maintenance must be provided to calculate net energy requirement for pregnancy using IPCC (2019) Eq. 10.13.")
    if is_pregnant is None or None in is_pregnant:
        raise ValueError("Gestation status must be provided to calculate net energy requirement for pregnancy using IPCC (2019) Eq. 10.13.")

    Cp = 0.10 / 365 * 281   # Pregnancy coefficient from IPCC (2019) Table 10.6 for cows, averaged over a gestation period of 281 days
    NEp_daily = [
        Cp * nem if gestation else 0.0
        for nem, gestation in zip(net_energy_maintenance, is_pregnant)
    ]
    METHOD = "IPCC (2019) Eq. 10.13"
    return NEp_daily, METHOD


def IPCC_2019_eq10_16_inverse(gender: Gender, gross_energy_intake: list[float], DE_pct: list[float], net_energy_maintenance: list[float], net_energy_activity: list[float], net_energy_lactation: list[float], net_energy_pregnancy: list[float]) -> tuple[list[float], str]:
    """Predict daily net energy intake for growth from dry matter intake, feed digestibility, and other net energy requirements.

    For the equation and default values used, see IPCC (2019) "2019 Refinement to the 2006 IPCC Guidelines for National Greenhouse Gas Inventories", Equation 10.16. This equation has been rearranged to solve for net energy intake for growth instead of gross energy requirement.

    Parameters
    ----------
    gender : Gender
        The gender of the animal.
    gross_energy_intake : list of float
        Daily time series of gross energy intake of the animal in MJ/day.
    DE_pct : list of float
        Daily time series of feed digestibility as the percentage of digestible energy in feed gross energy (0-100).
    net_energy_maintenance : list of float
        Daily time series of net energy requirement for maintenance of the animal in MJ/day.
    net_energy_activity : list of float
        Daily time series of net energy requirement for activity of the animal in MJ/day.
    net_energy_lactation : list of float
        Daily time series of net energy requirement for lactation of the animal in MJ/day.
    net_energy_pregnancy : list of float
        Daily time series of net energy requirement for pregnancy of the animal in MJ/day.
    
    Returns
    -------
    list of float
        Estimated net energy intake for growth of the animal in MJ/day.
    str
        Method used for the calculation.
    
    Raises
    ------
    ValueError
        If any of the required inputs are not provided.
    """
    if (gender is None or gross_energy_intake is None or DE_pct is None
      or net_energy_maintenance is None or net_energy_activity is None
      or None in gross_energy_intake or None in DE_pct
      or None in net_energy_maintenance or None in net_energy_activity):
        raise ValueError("Dry matter intake, gross energy intake, digestible energy, net energy requirements for maintenance and activity must all be provided to calculate net energy intake for growth using IPCC (2019) Eq. 10.16.")
    if (gender is Gender.FEMALE and (
      net_energy_lactation is None or net_energy_pregnancy is None
      or None in net_energy_lactation or None in net_energy_pregnancy)):
        raise ValueError("Net energy requirements for lactation and pregnancy must be provided for cows to calculate net energy intake for growth using IPCC (2019) Eq. 10.16.")

    NEm_total = [
        nem + nea + nel + nep for nem, nea, nel, nep
        in zip(net_energy_maintenance, net_energy_activity, net_energy_lactation, net_energy_pregnancy)
    ]

    DE_frac = [
        de_pct / 100
        for de_pct in DE_pct
    ]

    REM = _get_REM_IPCC_2019_eq10_14([de_pct for de_pct in DE_pct])
    REG = _get_REG_IPCC_2019_eq10_15([de_pct for de_pct in DE_pct])
    NEg_daily = [
        (ge * de_frac - nem_total / rem) * reg
        for ge, nem_total, de_frac, rem, reg
        in zip(gross_energy_intake, NEm_total, DE_frac, REM, REG)
    ]
    METHOD = "IPCC (2019) Eq. 10.16 (inverse)"
    return NEg_daily, METHOD


def _get_REM_IPCC_2019_eq10_14(DE_pct: list[float]) -> list[float]:
    """Calculate the ratio of net energy available in diet for maintenance to digestible energy consumed (REM) from feed digestibility.

    For the equation used, see IPCC (2019) "2019 Refinement to the 2006 IPCC Guidelines for National Greenhouse Gas Inventories", Equation 10.14.

    Parameters
    ----------
    DE_pct : list of float
        Daily time series of feed digestibility as the percentage of digestible energy in feed gross energy (0-100).

    Returns
    -------
    list of float
        Estimated ratio of net energy available for maintenance to digestible energy consumed (REM).
    
    Raises
    ------
    ValueError
        If feed digestibility is not provided.
    """
    if DE_pct is None or None in DE_pct:
        raise ValueError("Feed digestibility must be provided to calculate REM using IPCC (2019) Eq. 10.14.")

    REM = [
        1.123 - (4.092 * 10 ** -3 * de) + (1.126 * 10 ** -5 * de ** 2) - 25.4 / de
        for de in DE_pct
    ]
    return REM


def _get_REG_IPCC_2019_eq10_15(DE_pct: list[float]) -> list[float]:
    """Calculate the ratio of net energy available in diet for growth to digestible energy consumed (REG) from feed digestibility.

    For the equation used, see IPCC (2019) "2019 Refinement to the 2006 IPCC Guidelines for National Greenhouse Gas Inventories", Equation 10.15.

    Parameters
    ----------
    DE_pct : list of float
        Daily time series of feed digestibility as the percentage of digestible energy in feed gross energy (0-100).

    Returns
    -------
    list of float
        Estimated ratio of net energy available for growth to digestible energy consumed (REG).
    
    Raises
    ------
    ValueError
        If feed digestibility is not provided.
    """
    if DE_pct is None or None in DE_pct:
        raise ValueError("Feed digestibility must be provided to calculate REG using IPCC (2019) Eq. 10.15.")

    REG = [
        1.164 - (5.163 * 10 ** -3 * de) + (1.308 * 10 ** -5 * de ** 2) - 37.4 / de
        for de in DE_pct
    ]
    return REG
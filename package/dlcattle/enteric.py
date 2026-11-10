"""Predict daily enteric methane emissions of cattle based on feed intake and feed characteristics.

Functions:

    IPCC_2019_eq10_21(gross_energy_intake: list[float], DE_pct: list[float], is_lactating: list[bool], NDF_g_kgDM: list[float | None] | None = None) -> tuple[list[float], str]
    IPCC_2019_eq10_21a(dry_matter_intake: list[float], DE_pct: list[float], is_lactating: list[bool], NDF_g_kgDM: list[float | None] | None = None) -> tuple[list[float], str]

"""

__all__ = ["IPCC_2019_eq10_21", "IPCC_2019_eq10_21a"]


def IPCC_2019_eq10_21(gross_energy_intake: list[float], DE_pct: list[float], is_lactating: list[bool], NDF_g_kgDM: list[float | None] | None = None) -> tuple[list[float], str]:
    """Predict daily enteric methane emissions of cattle based on gross energy intake and feed quality.

    For the equation used, see IPCC "2019 Refinement to the 2006 IPCC Guidelines for National Greenhouse Gas Inventories", Equation 10.21. This equation has been modified to allow daily animal-level predictions.

    Parameters
    ----------
    gross_energy_intake : list of float
        Daily time series of gross energy intake of the animal in MJ/day.
    DE_pct : list of float
        Daily time series of feed digestibility as the percentage of digestible energy in feed gross energy (0-100).
    is_lactating : list of bool
        Daily time series indicating whether the animal is lactating.
    NDF_g_kgDM : list of float or None | None
        Daily time series of neutral detergent fiber content of the feed in g/kg DM. Needed only for lactating cows; can be omitted (or set to None) for non-lactating animals.

    Returns
    -------
    list of float
        Estimated daily enteric methane emissions of the animal in kg CH4/day.
    str
        Method used for the calculation.
    """
    if (gross_energy_intake is None or DE_pct is None
      or None in gross_energy_intake or None in DE_pct):
        raise ValueError("Gross energy intake must be provided and cannot contain None values to calculate enteric methane emissions using IPCC (2019) Eq. 10.21.")
    if is_lactating is None or None in is_lactating:
        raise ValueError("Lactation status must be provided and cannot contain None values to calculate enteric methane emissions using IPCC (2019) Eq. 10.21.")

    # Convert g/kg to kg/kg
    if NDF_g_kgDM is not None:
        NDF_pct = [ndf / 10 if ndf is not None else None for ndf in NDF_g_kgDM]
    else:
        NDF_pct = [None] * len(gross_energy_intake)

    methane_conversion_factor = [
        _get_MY_or_Ym_IPCC_2019(DE_pct=de_pct, NDF_pct=ndf, is_lactating=lactates, get_MY=False)
        for de_pct, ndf, lactates in zip(DE_pct, NDF_pct, is_lactating)
    ]
    EF_enteric_daily = [
        ge * ym/100 / 55.65
        for ge, ym in zip(gross_energy_intake, methane_conversion_factor)
    ]
    METHOD = "IPCC (2019) Eq. 10.21"
    return EF_enteric_daily, METHOD


def IPCC_2019_eq10_21a(dry_matter_intake: list[float], DE_pct: list[float], is_lactating: list[bool], NDF_g_kgDM: list[float | None] | None = None) -> tuple[list[float], str]:
    """Predict daily enteric methane emissions of cattle based on dry matter intake and feed quality.
    
    For the equation used, see IPCC "2019 Refinement to the 2006 IPCC Guidelines for National Greenhouse Gas Inventories", Equation 10.21a. This equation has been modified to allow daily animal-level predictions.

    Parameters
    ----------
    dry_matter_intake : list of float
        Daily time series of dry matter intake of the animal in kg/day.
    DE_pct : list of float
        Daily time series of feed digestibility as the percentage of digestible energy in feed gross energy (0-100).
    is_lactating : list of bool
        Daily time series indicating whether the animal is lactating.
    NDF_g_kgDM : list of float or None | None
        Daily time series of neutral detergent fiber content of the feed in g/kg DM. Needed only for lactating cows; can be omitted (or set to None) for non-lactating animals.

    Returns
    -------
    list of float
        Estimated daily enteric methane emissions of the animal in kg CH4/day.
    str
        Method used for the calculation.
    """
    if (dry_matter_intake is None or DE_pct is None
      or None in dry_matter_intake or None in DE_pct):
        raise ValueError("Dry matter intake and digestibility must be provided and cannot contain None values to calculate enteric methane emissions using IPCC (2019) Eq. 10.21a. Please use an appropriate method that can handle missing values, or impute missing values before using this method.")
    if is_lactating is None or None in is_lactating:
        raise ValueError("Lactation status must be provided and cannot contain None values to calculate enteric methane emissions using IPCC (2019) Eq. 10.21a.")

    # Convert g/kg to kg/kg
    if NDF_g_kgDM is not None:
        NDF_pct = [ndf / 10 if ndf is not None else None for ndf in NDF_g_kgDM]
    else:
        NDF_pct = [None] * len(dry_matter_intake)

    methane_conversion_factor = [
        _get_MY_or_Ym_IPCC_2019(DE_pct=de_pct, NDF_pct=ndf, is_lactating=lactates, get_MY=True)
        for de_pct, ndf, lactates in zip(DE_pct, NDF_pct, is_lactating)
    ]
    EF_enteric_daily = [
        dmi * my/1000
        for dmi, my in zip(dry_matter_intake, methane_conversion_factor)
    ]
    METHOD = "IPCC (2019) Eq. 10.21a"

    return EF_enteric_daily, METHOD


def _get_MY_or_Ym_IPCC_2019(DE_pct: float, NDF_pct: float | None, is_lactating: bool, get_MY: bool) -> float:
    """Fetch methane conversion factor (MY or Ym) from IPCC "2019 Refinement to the 2006 IPCC Guidelines for National Greenhouse Gas Inventories" Table 10.12.
    
    Parameters
    ----------
    DE_pct : float
        Digestible energy content as a percentage of digestible energy in feed gross energy (0-100).
    NDF_pct : float | None
        Neutral detergent fiber content in kg/kg DM as a percentage (0-100). Can be None for non-lactating animals, but must be provided for lactating animals.
    is_lactating : bool
        Whether the animal is lactating.
    get_MY : bool
        Whether to return MY (True) or Ym (False).
    
    Returns
    -------
    float
        Methane conversion factor in g CH4/kg DMI (MY) or percentage (Ym). If get_MY is True, returns MY; otherwise returns Ym.
    """
    if DE_pct is None:
        raise ValueError("Digestibility (DE) must be provided to fetch methane conversion factor from IPCC (2019) Table 10.12.")
    if is_lactating and NDF_pct is None:
        raise ValueError("Neutral detergent fiber content (NDF) must be provided for lactating animals to fetch methane conversion factor from IPCC (2019) Table 10.12.")

    MY = None
    Ym = None
    if is_lactating and NDF_pct is not None:    # IPCC (2019) Table 10.12
        if DE_pct >= 70:
            MY = 19.0 if NDF_pct <= 35 else 20.0
            Ym = 5.7 if NDF_pct <= 35 else 6.0
        elif DE_pct <= 62 and NDF_pct > 38:
            MY = 21.4
            Ym = 6.5
        elif 63 <= DE_pct < 70 and NDF_pct > 37:
            MY = 21.0
            Ym = 6.3
    elif not is_lactating:
        if DE_pct >= 75:
            MY = 10.0
            Ym = 3.0
        elif DE_pct >= 72:
            MY = 13.6
            Ym = 4.0
        elif 62 < DE_pct <= 71:
            MY = 21.0
            Ym = 6.3
        else:   # DE <= 62
            MY = 23.3
            Ym = 7.0

    if MY is None or Ym is None:
        raise ValueError("Unable to determine methane conversion factor from IPCC (2019) Table 10.12 with the provided DE and NDF values. Please check the input values and ensure they fall within the ranges specified in the table.")

    return MY if get_MY else Ym

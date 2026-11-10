"""Predict daily feed intake of cattle based on feed and animal characteristics.

Functions:

    TDMI_Huuskonen_2013(gender: Gender, live_weight: list[float], NDF_g_kgDM: list[float]) -> tuple[list[float], str]
    gross_energy_intake(dmi: list[float], GE_MJ_kgDM: list[float]) -> tuple[list[float], str]
    nitrogen_intake(dry_matter_intake: list[float], CP_g_kgDM: list[float]) -> tuple[list[float], str]

"""

__all__ = ["TDMI_Huuskonen_2013", "gross_energy_intake", "nitrogen_intake"]


from dlcattle.enums.IPCC_2019_Ch10_Gender import Gender


def TDMI_Huuskonen_2013(gender: Gender, live_weight: list[float], NDF_g_kgDM: list[float]) -> tuple[list[float], str]:
    """Predict daily total dry matter intake (TDMI) of a growing bull from live weight and NDF content of feed.
     
    For the equation used, see Huuskonen, A., Huhtanen, P., Joki-Tokola, E. (2013) "The development of a model to predict feed intake by growing cattle", equation 5.

    Parameters
    ----------
    live_weight : list of float
        Daily time series of live weight of the animal in kg.
    NDF_g_kgDM : list of float
        Daily time series of neutral detergent fiber content of the feed in g/kg DM.

    Returns
    -------
    list of float
        Estimated total dry matter intake of the animal in kg/day.
    str
        Method used for the calculation.

    Raises
    ------
    ValueError
        If the gender is not a bull.
    """

    if gender is None:
        raise ValueError("Gender must be provided to use TDMI_Huuskonen_2013.")
    if gender != Gender.BULL:
        raise ValueError("TDMI_Huuskonen_2013 is only applicable for bulls. Please use an appropriate method for cows or heifers.")
    if None in live_weight or None in NDF_g_kgDM:
        raise ValueError("Live weight and NDF content must not contain None values for TDMI_Huuskonen_2013. Please use an appropriate method that can handle missing values, or impute missing values before using this method.")

    NDF_content_fraction = [ndf / 1000 for ndf in NDF_g_kgDM]  # Convert g/kg to kg/kg
    centered_NDF_content = [ndf - 0.4 for ndf in NDF_content_fraction]  # Center NDF content around 0.4 kg/kg DM
    predicted_TDMI = [
        (0.209 - 0.489 * ndf) * lw ** (0.614 + 0.397 * ndf)
        for lw, ndf in zip(live_weight, centered_NDF_content)
    ]
    METHOD = "Huuskonen et al. (2013)"
    return predicted_TDMI, METHOD


def gross_energy_intake(dmi: list[float], GE_MJ_kgDM: list[float]) -> tuple[list[float], str]:
    """Calculate gross energy intake from dry matter intake and energy density of feed.

    Parameters
    ----------
    dmi : list of float
        Daily time series of dry matter intake of the animal in kg/day.
    GE_MJ_kgDM : list of float
        Daily time series of energy density of the feed in MJ/kg DM.

    Returns
    -------
    list of float
        Estimated gross energy intake of the animal in MJ/day.
    str
        Method used for the calculation.
    
    Raises
    ------
    ValueError
        If dry matter intake or energy density is not provided or contains None values
    """
    if dmi is None or GE_MJ_kgDM is None or None in dmi or None in GE_MJ_kgDM:
        raise ValueError("Dry matter intake and energy density of feed must be provided and must not contain None values to calculate gross energy intake.")
    gei = [d * e for d, e in zip(dmi, GE_MJ_kgDM)]
    METHOD = "Gross energy intake calculated as dry matter intake multiplied by energy density of feed."
    return gei, METHOD


def nitrogen_intake(dry_matter_intake: list[float], CP_g_kgDM: list[float]) -> tuple[list[float], str]:
    """Calculate nitrogen intake from dry matter intake and crude protein content of feed.

    Parameters
    ----------
    dry_matter_intake : list of float
        Daily time series of dry matter intake of the animal in kg/day.
    CP_g_kgDM : list of float
        Daily time series of crude protein content of the feed in g/kg DM.

    Returns
    -------
    list of float
        Estimated nitrogen intake of the animal in kg/day.
    str
        Method used for the calculation.
    
    Raises
    ------
    ValueError
        If dry matter intake or crude protein content is not provided or contains None values.
    """
    if (dry_matter_intake is None or CP_g_kgDM is None
      or None in dry_matter_intake or None in CP_g_kgDM):
        raise ValueError("Dry matter intake and crude protein content of feed must be provided and must not contain None values to calculate nitrogen intake.")
    cp_fraction = [cp / 1000 for cp in CP_g_kgDM]  # Convert g/kg to kg/kg
    ni = [dmi * cp / 6.25 for dmi, cp in zip(dry_matter_intake, cp_fraction)]
    METHOD = "Nitrogen intake calculated as NI = DMI * CP% / 100 / 6.25."
    return ni, METHOD

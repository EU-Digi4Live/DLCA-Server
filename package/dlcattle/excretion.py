"""Predict daily excretion of cattle based on feed intake, feed characteristics and animal characteristics.

Functions:

    IPCC_2019_eq10_31A(gender: Gender, nitrogen_intake: list[float], live_weight: list[float], net_energy_growth: list[float], milk_yield: list[float | None] | None = None, milk_protein: list[float | None] | None = None) -> tuple[list[float], str]

"""

__all__ = ["IPCC_2019_eq10_31A"]

from dlcattle.enums.IPCC_2019_Ch10_Gender import Gender


def IPCC_2019_eq10_31A(gender: Gender, nitrogen_intake: list[float], live_weight: list[float], net_energy_growth: list[float], milk_yield: list[float | None] | None = None, milk_protein: list[float | None] | None = None) -> tuple[list[float], str]:
    """Predict daily nitrogen excretion of cattle from nitrogen intake and retention.
     
    For the equation used, see IPCC (2019) "2019 Refinement to the 2006 IPCC Guidelines for National Greenhouse Gas Inventories", Equation 10.31. This equation has been modified to allow daily animal-level predictions.

    Parameters
    ----------
    gender : Gender
        The gender of the animal.
    live_weight : list of float
        Daily time series of live weight of the animal in kg.
    net_energy_growth : list of float
        Daily time series of net energy requirement for growth of the animal in MJ/day.
    nitrogen_intake : list of float
        Daily time series of nitrogen intake of the animal in kg/day.
    milk_yield : list of float or None | None
        Daily time series of milk yield of the animal in kg/day. Can be None if not applicable.
    milk_protein : list of float or None | None
        Daily time series of milk protein content in percent. Can be None if not applicable.

    Returns
    -------
    list of float
        Estimated nitrogen excretion of the animal in kg/day.
    str
        Method used for the calculation.
    
    Raises
    ------
    ValueError
        If gender, live weight or net energy growth is not provided, or if only one of milk yield and milk protein is provided.
    """
    if None in nitrogen_intake:
        raise ValueError("Nitrogen intake must be provided to calculate nitrogen excretion using IPCC (2019) Eq. 10.31.")
    if ((milk_yield is None and milk_protein is not None)
      or (milk_protein is None and milk_yield is not None)):
        raise ValueError("Both milk yield and milk protein must be provided to calculate N retention using IPCC (2019) Eq. 10.33, or both can be None if not applicable.")

    N_retention, method_retention = _get_N_retention_IPCC_2019_eq10_33(gender, live_weight, net_energy_growth, milk_yield, milk_protein)
    N_excretion = [ni - nr for ni, nr in zip(nitrogen_intake, N_retention)]
    METHOD = ", ".join(["IPCC (2019) Eq. 10.31", method_retention])
    return N_excretion, METHOD


def _get_N_retention_IPCC_2019_eq10_33(gender: Gender, live_weight: list[float], net_energy_growth: list[float], milk_yield: list[float | None] | None = None, milk_protein: list[float | None] | None = None) -> tuple[list[float], str]:
    """Predict daily nitrogen retention of cattle from net energy for growth, weight gain, milk yield and milk protein.

    For the equation used, see IPCC (2019) "2019 Refinement to the 2006 IPCC Guidelines for National Greenhouse Gas Inventories", Equation 10.33. This equation has been modified to allow daily animal-level predictions.

    Parameters
    ----------
    gender : Gender
        The gender of the animal.
    live_weight : list of float
        Daily time series of live weight of the animal in kg.
    net_energy_growth : list of float
        Daily time series of net energy requirement for growth of the animal in MJ/day.
    milk_yield : list of float or None | None
        Daily time series of milk yield of the animal in kg/day. Can be None if not applicable.
    milk_protein : list of float or None | None
        Daily time series of milk protein content in percent. Can be None if not applicable.

    Returns
    -------
    list of float
        Estimated nitrogen excretion of the animal in kg/day. The length of the list is one day shorter than the length of the input live_weight list.
    str
        Method used for the calculation.
    """
    if (gender is None or live_weight is None or net_energy_growth is None
      or None in live_weight or None in net_energy_growth):
        raise ValueError("Gender, live weight and net energy growth must be provided to calculate net energy requirement for growth using IPCC (2019) Eq. 10.6.")

    weight_gain = [lw2 - lw1 for lw1, lw2 in zip(live_weight[:-1], live_weight[1:])]

    # Replace None values in milk_yield and milk_protein with 0.0
    if milk_yield is None: milk_yield = [0.0] * len(net_energy_growth)
    if milk_protein is None: milk_protein = [0.0] * len(net_energy_growth)
    milk_yield = [0.0 if milk is None else milk for milk in milk_yield]
    milk_protein = [0.0 if milk_pr is None else milk_pr for milk_pr in milk_protein]

    N_retention = [
        ((milk if milk is not None else 0 * (milk_pr if milk_pr is not None else 0 / 100) * 6.38)
         + ((wg * (268 - (7.03 * neg) / wg)) / 1000 / 6.25) if wg > 0 else 0.0)
        for milk, milk_pr, wg, neg in zip(milk_yield, milk_protein, weight_gain, net_energy_growth)
    ]
    METHOD = "IPCC (2019) Eq. 10.33"
    return N_retention, METHOD

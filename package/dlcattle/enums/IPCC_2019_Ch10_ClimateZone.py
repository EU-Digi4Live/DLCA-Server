
from enum import Enum

class ClimateZone(str, Enum):    # IPCC (2019) Table 10.17
    COOL_MOIST = "Cool Moist"
    COOL_DRY = "Cool Dry"
    BOREAL_MOIST = "Boreal Moist"
    BOREAL_DRY = "Boreal Dry"
    WARM_MOIST = "Warm Moist"
    WARM_DRY = "Warm Dry"
    TROPICAL_MONTANE = "Tropical Montane"
    TROPICAL_WET = "Tropical Wet"
    TROPICAL_MOIST = "Tropical Moist"
    TROPICAL_DRY = "Tropical Dry"

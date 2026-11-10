
from enum import Enum

class Activity(str, Enum):    # IPCC (2019) Table 10.5
    STALL = "Stall"
    PASTURE = "Pasture"
    GRAZING_LARGE_AREAS = "Grazing large areas"

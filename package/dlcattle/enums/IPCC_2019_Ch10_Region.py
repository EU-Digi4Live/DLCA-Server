
from enum import Enum

class Region(str, Enum):     # IPCC (2019) Table 10.16a
    NORTH_AMERICA = "North America"
    WESTERN_EUROPE = "Western Europe"
    EASTERN_EUROPE = "Eastern Europe"
    OCEANIA = "Oceania"
    OTHER_REGION = "Other region"


from enum import Enum

class Gender(str, Enum):    # IPCC (2019) Equation 10.6
    FEMALE = "Female"
    CASTRATE = "Castrate"
    BULL = "Bull"

from dataclasses import dataclass
from typing import Dict, Tuple, Optional

from TI.models import ShipType


@dataclass(frozen=True)
class ShipStats:
    to_hit: int          # roll >= to_hit to score a hit
    dice: int = 1        # most ships roll 1 die; War Sun is often 3, but keep simple for now


# Base stats you provided
BASE_TO_HIT: Dict[ShipType, int] = {
    ShipType.FIGHTER: 9,
    ShipType.CARRIER: 9,
    ShipType.DESTROYER: 9,
    ShipType.CRUISER: 7,
    ShipType.DREADNOUGHT: 5,
    ShipType.WAR_SUN: 3,
    # ShipType.FLAGSHIP: ??? (add later if you want)
}

# Optional upgrade overrides.
# Leave empty until you decide upgrade values per ship.
UPGRADED_TO_HIT: Dict[ShipType, int] = {
    # e.g. ShipType.DESTROYER: 8,
    # e.g. ShipType.CRUISER: 6,
}

# Full lookup: (ship_type, upgraded) -> ShipStats
SHIP_STATS: Dict[Tuple[ShipType, bool], ShipStats] = {}

for ship_type, base_hit in BASE_TO_HIT.items():
    SHIP_STATS[(ship_type, False)] = ShipStats(to_hit=base_hit, dice=1)

for ship_type, up_hit in UPGRADED_TO_HIT.items():
    SHIP_STATS[(ship_type, True)] = ShipStats(to_hit=up_hit, dice=1)


def get_stats(ship_type: ShipType, upgraded: bool) -> ShipStats:
    """
    Returns stats for a ship. If upgraded stats aren't defined yet,
    falls back to base stats so your sim still runs.
    """
    if (ship_type, upgraded) in SHIP_STATS:
        return SHIP_STATS[(ship_type, upgraded)]

    # fallback: use base stats until upgrade table is filled out
    if (ship_type, False) in SHIP_STATS:
        return SHIP_STATS[(ship_type, False)]

    raise KeyError(f"No stats defined for ship_type={ship_type}, upgraded={upgraded}")

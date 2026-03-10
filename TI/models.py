from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Iterable, List, Dict


class ShipType(str, Enum):
    FIGHTER = "fighter"
    DESTROYER = "destroyer"
    CRUISER = "cruiser"
    CARRIER = "carrier"
    DREADNOUGHT = "dreadnought"
    WARSUN = "warsun"
    FLAGSHIP = "flagship"
    PDS = "pds"


# This is the contract for your array format.
# Keep it in one place so everything stays consistent.
SHIP_TYPE_ORDER: List[ShipType] = [
    ShipType.FIGHTER,
    ShipType.DESTROYER,
    ShipType.CRUISER,
    ShipType.CARRIER,
    ShipType.DREADNOUGHT,
    ShipType.WARSUN,
    ShipType.FLAGSHIP,
]


@dataclass(frozen=True)
class Ship:
    ship_type: ShipType
    # Placeholder for later (combat values, capacity, sustain, etc.)
    # For now, the type alone is enough.


@dataclass
class Fleet:
    ships: List[Ship] = field(default_factory=list)

    @classmethod
    def from_counts(cls, counts: Iterable[int]) -> "Fleet":
        counts_list = list(counts)

        if len(counts_list) != len(SHIP_TYPE_ORDER):
            raise ValueError(
                f"Expected {len(SHIP_TYPE_ORDER)} counts, got {len(counts_list)}: {counts_list}"
            )

        ships: List[Ship] = []
        for ship_type, n in zip(SHIP_TYPE_ORDER, counts_list):
            if not isinstance(n, int):
                raise TypeError(f"Count for {ship_type} must be int, got {type(n).__name__}: {n}")
            if n < 0:
                raise ValueError(f"Count for {ship_type} cannot be negative: {n}")

            ships.extend(Ship(ship_type) for _ in range(n))

        return cls(ships=ships)

    def counts(self) -> Dict[ShipType, int]:
        out: Dict[ShipType, int] = {t: 0 for t in SHIP_TYPE_ORDER}
        for s in self.ships:
            out[s.ship_type] += 1
        return out

    def summary(self) -> str:
        c = self.counts()
        parts = [f"{c[t]} {t.value}" for t in SHIP_TYPE_ORDER if c[t] > 0]
        return ", ".join(parts) if parts else "(empty)"

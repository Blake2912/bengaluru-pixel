from dataclasses import dataclass
from typing import Literal

@dataclass
class Building:
    geometry: object
    height_m: float
    levels: int | None
    category: str
    height_source: Literal[
        "osm_height",
        "osm_levels",
        "default"
    ]

@dataclass
class ExtrudedBuilding:
    roof: object
    walls: list
    shadow: object
    category: str
    height_m: float
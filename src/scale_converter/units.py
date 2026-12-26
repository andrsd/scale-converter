"""Unit and Scale definitions for Scale Converter."""

from enum import Enum
from typing import NamedTuple, Optional


class UnitSystem(str, Enum):
    METRIC = "metric"
    IMPERIAL = "imperial"


class UnitDefinition(NamedTuple):
    name: str
    symbol: str
    system: UnitSystem
    to_meters: float


UNITS: dict[str, UnitDefinition] = {
    "millimeter": UnitDefinition("millimeter", "mm", UnitSystem.METRIC, 0.001),
    "centimeter": UnitDefinition("centimeter", "cm", UnitSystem.METRIC, 0.01),
    "meter": UnitDefinition("meter", "m", UnitSystem.METRIC, 1.0),
    "kilometer": UnitDefinition("kilometer", "km", UnitSystem.METRIC, 1000.0),
    "inch": UnitDefinition("inch", "in", UnitSystem.IMPERIAL, 0.0254),
    "feet": UnitDefinition("feet", "ft", UnitSystem.IMPERIAL, 0.3048),
    "yard": UnitDefinition("yard", "yd", UnitSystem.IMPERIAL, 0.9144),
    "mile": UnitDefinition("mile", "mi", UnitSystem.IMPERIAL, 1609.344),
}

ORDERED_UNITS = [
    "millimeter",
    "centimeter",
    "meter",
    "kilometer",
    "inch",
    "feet",
    "yard",
    "mile",
]


class ScalePreset(NamedTuple):
    id: str
    label: str
    ratio: Optional[float]


SCALE_PRESETS: list[ScalePreset] = [
    ScalePreset("1:1", "No scale: 1:1", 1.0),
    ScalePreset("HO", "HO: 1:87", 87.0),
    ScalePreset("TT", "TT: 1:120", 120.0),
    ScalePreset("N", "N: 1:160", 160.0),
    ScalePreset("O", "O: 1:48", 48.0),
    ScalePreset("custom", "Custom", None),
]

"""BindingMode enumeration for PyFluentUI data binding."""

from __future__ import annotations

from enum import Enum


class BindingMode(str, Enum):
    """Data flow direction between binding source and target."""

    ONE_WAY = "one_way"
    TWO_WAY = "two_way"
    ONE_TIME = "one_time"
    ONE_WAY_TO_SOURCE = "one_way_to_source"

    @classmethod
    def coerce(cls, value: BindingMode | str) -> BindingMode:
        if isinstance(value, cls):
            return value
        if isinstance(value, str):
            norm = value.strip().lower().replace("-", "_")
            aliases = {
                "oneway": cls.ONE_WAY,
                "twoway": cls.TWO_WAY,
                "onetime": cls.ONE_TIME,
                "onewaytosource": cls.ONE_WAY_TO_SOURCE,
            }
            if norm in aliases:
                return aliases[norm]
            for m in cls:
                if m.value == norm or m.name.lower() == norm:
                    return m
        raise ValueError(f"Invalid BindingMode: {value!r}")

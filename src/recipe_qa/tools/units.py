"""Allowlisted cooking-unit conversion tool backed by pint."""

from __future__ import annotations

from functools import lru_cache

from .base import ToolError
from .schemas import ConvertUnitsArgs

_ALLOWED_UNITS = {
    "cup": "cup",
    "cups": "cup",
    "tablespoon": "tablespoon",
    "tablespoons": "tablespoon",
    "tbsp": "tablespoon",
    "teaspoon": "teaspoon",
    "teaspoons": "teaspoon",
    "tsp": "teaspoon",
    "pound": "pound",
    "pounds": "pound",
    "lb": "pound",
    "lbs": "pound",
    "ounce": "ounce",
    "ounces": "ounce",
    "oz": "ounce",
    "gram": "gram",
    "grams": "gram",
    "g": "gram",
    "kilogram": "kilogram",
    "kilograms": "kilogram",
    "kg": "kilogram",
    "milliliter": "milliliter",
    "milliliters": "milliliter",
    "ml": "milliliter",
    "liter": "liter",
    "liters": "liter",
    "l": "liter",
    "pint": "pint",
    "pints": "pint",
    "quart": "quart",
    "quarts": "quart",
    "gallon": "gallon",
    "gallons": "gallon",
    "fluid_ounce": "fluid_ounce",
    "fluid_ounces": "fluid_ounce",
    "fluid ounce": "fluid_ounce",
    "fluid ounces": "fluid_ounce",
    "fl oz": "fluid_ounce",
}


@lru_cache(maxsize=1)
def _registry():
    import pint

    return pint.UnitRegistry()


def _canonical_unit(value: str) -> str:
    key = " ".join(str(value).strip().lower().split())
    unit = _ALLOWED_UNITS.get(key)
    if unit is None:
        raise ToolError(f"unit not allowed: {value}")
    return unit


class ConvertUnitsTool:
    name = "convert_units"

    def run(self, args: dict) -> dict:
        parsed = ConvertUnitsArgs.model_validate(args)
        source = _canonical_unit(parsed.from_unit)
        target = _canonical_unit(parsed.to_unit)
        registry = _registry()
        try:
            quantity = parsed.amount * registry(source)
            converted = quantity.to(target)
        except Exception as exc:
            raise ToolError(f"unit conversion failed: {exc}") from exc
        amount = round(float(converted.magnitude), 6)
        return {
            "amount": amount,
            "from_amount": parsed.amount,
            "from_unit": parsed.from_unit,
            "to_unit": parsed.to_unit,
            "formatted": f"{amount:g} {parsed.to_unit}",
        }

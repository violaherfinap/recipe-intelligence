"""JSON schemas and argument validation for B6 tools."""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator

from .base import ToolError


class _Args(BaseModel):
    model_config = ConfigDict(extra="forbid")


class SearchRecipesArgs(_Args):
    query: str = Field(min_length=1, max_length=300)
    year_min: int | None = Field(default=None, ge=1000, le=2100)
    year_max: int | None = Field(default=None, ge=1000, le=2100)
    book: str | None = Field(default=None, min_length=1, max_length=120)
    top_k: int = Field(default=10, ge=1, le=20)

    @field_validator("year_max")
    @classmethod
    def _year_order(cls, value: int | None, info):
        year_min = info.data.get("year_min")
        if value is not None and year_min is not None and value < year_min:
            raise ValueError("year_max must be >= year_min")
        return value


class GetRecipeArgs(_Args):
    doc_id: str = Field(min_length=1, max_length=200)


class ConvertUnitsArgs(_Args):
    amount: float = Field(gt=0)
    from_unit: str = Field(min_length=1, max_length=40)
    to_unit: str = Field(min_length=1, max_length=40)


class CompareYearsArgs(_Args):
    dish: str = Field(min_length=1, max_length=160)
    years: list[int] = Field(min_length=2, max_length=4)

    @field_validator("years")
    @classmethod
    def _valid_years(cls, value: list[int]):
        if any(year < 1000 or year > 2100 for year in value):
            raise ValueError("years must be between 1000 and 2100")
        if len(set(value)) != len(value):
            raise ValueError("years must be unique")
        return value


TOOL_ARG_MODELS = {
    "search_recipes": SearchRecipesArgs,
    "get_recipe": GetRecipeArgs,
    "convert_units": ConvertUnitsArgs,
    "compare_years": CompareYearsArgs,
}

TOOL_SCHEMAS: dict[str, dict] = {
    name: model.model_json_schema() for name, model in TOOL_ARG_MODELS.items()
}

ToolName = Literal["search_recipes", "get_recipe", "convert_units", "compare_years"]


def validate_tool_args(tool_name: str, args: dict) -> tuple[dict | None, str | None]:
    model = TOOL_ARG_MODELS.get(tool_name)
    if model is None:
        return None, f"unknown tool: {tool_name}"
    if not isinstance(args, dict):
        return None, "arguments must be a JSON object"
    cleaned = dict(args)
    cleaned.pop("title", None)
    cleaned.pop("type", None)
    try:
        parsed = model.model_validate(cleaned)
    except Exception as exc:
        return None, str(exc)
    return parsed.model_dump(exclude_none=True), None


def tool_schema_block() -> str:
    import json

    lines = []
    for name, schema in TOOL_SCHEMAS.items():
        lines.append(f"{name}: {json.dumps(schema, separators=(',', ':'))}")
    return "\n".join(lines)


def tool_error(message: str) -> ToolError:
    return ToolError(message)

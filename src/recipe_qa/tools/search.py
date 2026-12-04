"""Read-only recipe passage search tool."""

from __future__ import annotations

from .base import ToolError
from .schemas import SearchRecipesArgs


class SearchRecipesTool:
    name = "search_recipes"

    def __init__(self, retriever) -> None:
        self.retriever = retriever

    def run(self, args: dict) -> dict:
        if self.retriever is None:
            raise ToolError("search index is unavailable")
        parsed = SearchRecipesArgs.model_validate(args)
        filter_spec: dict[str, object] = {}
        if parsed.year_min is not None:
            filter_spec["year_min"] = parsed.year_min
        if parsed.year_max is not None:
            filter_spec["year_max"] = parsed.year_max
        if parsed.book is not None:
            filter_spec["book"] = parsed.book
        hits = self.retriever.retrieve(parsed.query, filter_spec=filter_spec or None)
        selected = hits[: parsed.top_k]
        return {
            "query": parsed.query,
            "filters": filter_spec,
            "results": [hit.to_dict() for hit in selected],
            "hits": [hit.to_dict() for hit in selected],
        }

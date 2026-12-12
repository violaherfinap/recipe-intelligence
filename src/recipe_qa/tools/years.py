"""Read-only temporal comparison tool."""

from __future__ import annotations

from .schemas import CompareYearsArgs
from .search import SearchRecipesTool


class CompareYearsTool:
    name = "compare_years"

    def __init__(self, search_tool: SearchRecipesTool) -> None:
        self.search_tool = search_tool

    def run(self, args: dict) -> dict:
        parsed = CompareYearsArgs.model_validate(args)
        by_year: dict[str, list[dict]] = {}
        flat_hits: list[dict] = []
        seen: set[str] = set()
        for year in parsed.years:
            result = self.search_tool.run(
                {
                    "query": parsed.dish,
                    "year_min": year,
                    "year_max": year,
                    "top_k": 3,
                }
            )
            hits = result.get("hits", [])
            by_year[str(year)] = hits
            for hit in hits:
                passage_id = str(hit.get("passage_id"))
                if passage_id in seen:
                    continue
                seen.add(passage_id)
                item = dict(hit)
                item["year"] = year
                flat_hits.append(item)
        return {
            "dish": parsed.dish,
            "years": parsed.years,
            "by_year": by_year,
            "hits": flat_hits,
        }

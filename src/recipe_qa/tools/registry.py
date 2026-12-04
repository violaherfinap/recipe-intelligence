"""Tool registry used by the B6 controller."""

from __future__ import annotations

from pathlib import Path

from .base import ToolResult
from .recipe import GetRecipeTool
from .schemas import TOOL_SCHEMAS, validate_tool_args
from .search import SearchRecipesTool
from .store import DEFAULT_DOCS_PATH, DEFAULT_PASSAGES_PATH, CorpusStore
from .units import ConvertUnitsTool
from .years import CompareYearsTool


class AgentToolbox:
    def __init__(
        self,
        retriever,
        docs_path: Path = DEFAULT_DOCS_PATH,
        passages_path: Path = DEFAULT_PASSAGES_PATH,
    ) -> None:
        self.store = CorpusStore(docs_path=docs_path, passages_path=passages_path)
        search = SearchRecipesTool(retriever)
        self.tools = {
            "search_recipes": search,
            "get_recipe": GetRecipeTool(self.store),
            "convert_units": ConvertUnitsTool(),
            "compare_years": CompareYearsTool(search),
        }
        self.schemas = TOOL_SCHEMAS

    def validate(self, name: str, args: dict) -> tuple[dict | None, str | None]:
        return validate_tool_args(name, args)

    def execute(self, name: str, args: dict) -> dict:
        tool = self.tools.get(name)
        if tool is None:
            raise KeyError(f"unknown tool: {name}")
        return tool.run(args)

    def result(self, name: str, data: dict, **kwargs) -> ToolResult:
        return ToolResult(name=name, ok=True, data=data, **kwargs)

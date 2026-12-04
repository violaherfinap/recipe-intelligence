"""Read-only structured recipe lookup tool."""

from __future__ import annotations

from .schemas import GetRecipeArgs
from .store import CorpusStore


class GetRecipeTool:
    name = "get_recipe"

    def __init__(self, store: CorpusStore) -> None:
        self.store = store

    def run(self, args: dict) -> dict:
        parsed = GetRecipeArgs.model_validate(args)
        doc = self.store.get_doc(parsed.doc_id)
        passages = self.store.passages_for_doc(parsed.doc_id)
        hits = []
        for index, passage in enumerate(passages, start=1):
            hits.append(
                {
                    "rank": index,
                    "passage_id": passage.get("passage_id"),
                    "doc_id": passage.get("doc_id"),
                    "score": 1.0,
                    "section": passage.get("section"),
                    "source_year": passage.get("source_year"),
                    "source_title": passage.get("source_title", ""),
                    "split": passage.get("split"),
                    "text": passage.get("text", ""),
                }
            )
        return {
            "doc_id": parsed.doc_id,
            "title": doc.get("title"),
            "source_title": doc.get("source_title"),
            "source_year": doc.get("source_year"),
            "author": doc.get("author"),
            "sections": doc.get("sections", {}),
            "hits": hits,
        }

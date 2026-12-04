"""Read-only corpus access used by B6 tools."""

from __future__ import annotations

from collections import defaultdict
from pathlib import Path

from ..corpus.build import read_jsonl
from .base import ToolError, ensure_doc_id

DEFAULT_DOCS_PATH = Path("data/processed/docs.jsonl")
DEFAULT_PASSAGES_PATH = Path("data/processed/passages.jsonl")


class CorpusStore:
    def __init__(
        self,
        docs_path: Path = DEFAULT_DOCS_PATH,
        passages_path: Path = DEFAULT_PASSAGES_PATH,
    ) -> None:
        self.docs_path = Path(docs_path)
        self.passages_path = Path(passages_path)
        self._docs: dict[str, dict] | None = None
        self._passages_by_doc: dict[str, list[dict]] | None = None

    def _load(self) -> None:
        if self._docs is not None:
            return
        docs: dict[str, dict] = {}
        if self.docs_path.exists():
            for row in read_jsonl(self.docs_path):
                doc_id = row.get("doc_id")
                if doc_id:
                    docs[str(doc_id)] = row
        passages: dict[str, list[dict]] = defaultdict(list)
        if self.passages_path.exists():
            for row in read_jsonl(self.passages_path):
                doc_id = row.get("doc_id")
                if doc_id:
                    passages[str(doc_id)].append(row)
        for items in passages.values():
            items.sort(key=lambda row: (int(row.get("char_start") or 0), row.get("passage_id", "")))
        self._docs = docs
        self._passages_by_doc = dict(passages)

    def get_doc(self, doc_id: str) -> dict:
        checked = ensure_doc_id(doc_id)
        self._load()
        assert self._docs is not None
        doc = self._docs.get(checked)
        if doc is None:
            raise ToolError(f"unknown doc_id: {checked}")
        return doc

    def passages_for_doc(self, doc_id: str) -> list[dict]:
        checked = ensure_doc_id(doc_id)
        self._load()
        assert self._passages_by_doc is not None
        return list(self._passages_by_doc.get(checked, []))

    def has_doc(self, doc_id: str) -> bool:
        self._load()
        assert self._docs is not None
        return str(doc_id) in self._docs

from __future__ import annotations

import re
from dataclasses import dataclass

from ..index.build import STOPWORDS

YEAR_RE = re.compile(r"\b(1[5-9]\d{2}|20\d{2})\b")
WORD_RE = re.compile(r"[a-z]+")
NUMBER_RE = re.compile(r"\d+(?:\.\d+)?|[a-z]+(?:-[a-z]+)*")
MEASURE_RE = re.compile(
    r"\b(how long|how much|how many|how hot|temperature|degrees?)\b",
    re.I,
)
DURATION_RE = re.compile(r"\bhow long\b", re.I)
QUANTITY_RE = re.compile(r"\bhow (?:much|many)\s+([a-z]+)", re.I)
COOK_RE = re.compile(
    r"\b(?:bake|baked|baking|boil|boiled|boiling|simmer|simmered|steam|steamed"
    r"|stew|stewed|roast|roasted|broil|broiled|fry|fried|scald|scalded)\b",
    re.I,
)
AGGREGATE_RE = re.compile(r"\b(both|all|each|which two)\b", re.I)
DIFFERENCE_RE = re.compile(
    r"\b(differ|differs|differed|difference|differences|change|changed|changes"
    r"|compare|compared|versus|vs)\b",
    re.I,
)
LONG_UNIT_RE = re.compile(r"\b(months?|years?)\b", re.I)

_UNITS = {
    "one": 1,
    "two": 2,
    "three": 3,
    "four": 4,
    "five": 5,
    "six": 6,
    "seven": 7,
    "eight": 8,
    "nine": 9,
    "ten": 10,
    "eleven": 11,
    "twelve": 12,
    "thirteen": 13,
    "fourteen": 14,
    "fifteen": 15,
    "sixteen": 16,
    "seventeen": 17,
    "eighteen": 18,
    "nineteen": 19,
}
_TENS = {
    "twenty": 20,
    "thirty": 30,
    "forty": 40,
    "fifty": 50,
    "sixty": 60,
    "seventy": 70,
    "eighty": 80,
    "ninety": 90,
}
_SCALE = {"hundred": 100, "thousand": 1000}
_FRACTIONS = {"half": 0.5, "quarter": 0.25, "third": 1 / 3, "fourth": 0.25}


@dataclass(frozen=True)
class ClaimScope:
    measurement: bool
    duration: bool
    head_noun: str | None
    years: tuple[int, ...]
    needs_docs: bool
    needs_years: bool
    difference: bool


def _canon(value: float) -> str:
    return f"{value:g}"


def numbers(text: str) -> set[str]:
    found: set[str] = set()
    for raw in NUMBER_RE.findall(text.lower()):
        if raw[0].isdigit():
            try:
                found.add(_canon(float(raw)))
            except ValueError:
                continue
            continue
        total = 0.0
        seen = False
        for part in raw.split("-"):
            if part in _FRACTIONS:
                total += _FRACTIONS[part]
                seen = True
            elif part in _UNITS:
                total += _UNITS[part]
                seen = True
            elif part in _TENS:
                total += _TENS[part]
                seen = True
            elif part in _SCALE:
                total = max(total, 1.0) * _SCALE[part]
                seen = True
        if seen:
            found.add(_canon(total))
    return found


def _stem(word: str) -> str:
    for suffix in ("ing", "ed", "es", "s"):
        if word.endswith(suffix) and len(word) - len(suffix) >= 3:
            return word[: -len(suffix)]
    return word


def content_tokens(text: str) -> set[str]:
    tokens: set[str] = set()
    for word in WORD_RE.findall(text.lower()):
        if len(word) < 3 or word in STOPWORDS:
            continue
        tokens.add(_stem(word))
    return tokens


def _matches(left: str, right: str) -> bool:
    if left == right:
        return True
    if len(left) < 3 or len(right) < 3:
        return False
    return left.startswith(right) or right.startswith(left)


def _overlap(left: set[str], right: set[str]) -> int:
    return sum(1 for token in left if any(_matches(token, other) for other in right))


def _hit_year(hit) -> int | None:
    year = hit.passage.get("source_year")
    if year is None:
        return None
    try:
        return int(year)
    except (TypeError, ValueError):
        return None


def analyze(question: str, claim: str) -> ClaimScope:
    years = tuple(sorted({int(year) for year in YEAR_RE.findall(question)}))
    quantity = QUANTITY_RE.search(question)
    head = quantity.group(1).lower() if quantity else None
    if head in STOPWORDS:
        head = None
    aggregate = bool(AGGREGATE_RE.search(claim)) or bool(AGGREGATE_RE.search(question))
    return ClaimScope(
        measurement=bool(MEASURE_RE.search(question)),
        duration=bool(DURATION_RE.search(question)),
        head_noun=head,
        years=years,
        needs_docs=aggregate or len(years) >= 2,
        needs_years=len(years) >= 2,
        difference=bool(DIFFERENCE_RE.search(question)),
    )


def violation(claim: str, question: str, supporting: list) -> str | None:
    scope = analyze(question, claim)
    stripped = claim.strip()
    if stripped.startswith("[") or "', '" in claim:
        return "not_a_claim"
    claim_numbers = numbers(claim)
    if scope.measurement and not claim_numbers:
        return "missing_measurement"
    if scope.head_noun and not _overlap({_stem(scope.head_noun)}, content_tokens(claim)):
        return "missing_head_noun"
    if scope.measurement and claim_numbers:
        supported_numbers: set[str] = set()
        for hit in supporting:
            supported_numbers |= numbers(str(hit.passage.get("text", "")))
        if not claim_numbers & supported_numbers:
            return "ungrounded_number"
    if scope.duration and COOK_RE.search(question) and LONG_UNIT_RE.search(claim):
        return "long_unit"
    if scope.needs_years:
        covered = {_hit_year(hit) for hit in supporting} & set(scope.years)
        if len(covered) < 2:
            return "years"
    if scope.difference and scope.years:
        claim_years = {int(year) for year in YEAR_RE.findall(claim)}
        if len(set(scope.years) & claim_years) < 2:
            return "single_side"
    if scope.needs_docs:
        docs = {hit.doc_id for hit in supporting}
        if len(docs) < 2:
            return "docs"
    return None

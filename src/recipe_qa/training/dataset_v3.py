"""Build the Week 3 LoRA dataset v3 with benchmark-style question types."""

from __future__ import annotations

import json
import random
import re
from collections import Counter, defaultdict
from pathlib import Path

from ..generation.prompt import format_evidence, render_prompt
from .dataset import (
    DEFAULT_REGISTRY,
    FICTIONAL_DISHES,
    _answer_directions,
    _answer_ingredients,
    _candidate_docs,
    _clean_item,
    _group_passages,
    _items,
    _target,
    write_dataset,
)

KIND_ORDER = (
    "ingredients",
    "directions",
    "metadata",
    "duration",
    "quantity",
    "multi_hop",
    "temporal",
    "no_recipe",
    "out_of_period",
)

DEFAULT_QUOTAS = {
    "ingredients": 140,
    "directions": 140,
    "metadata": 80,
    "duration": 80,
    "quantity": 60,
    "multi_hop": 60,
    "temporal": 60,
    "no_recipe": 40,
    "out_of_period": 40,
}

TEMPLATES = {
    "ingredients": (
        ("ingredients_what", "What ingredients are used in {title}?"),
        ("ingredients_which", "Which ingredients does {title} require?"),
        ("ingredients_list", "List the ingredients for {title}."),
        ("ingredients_goes_into", "What goes into {title}?"),
        ("ingredients_contain", "What does {title} contain?"),
        ("ingredients_needed", "What ingredients are needed for {title}?"),
    ),
    "directions": (
        ("directions_prepared", "How is {title} prepared?"),
        ("directions_steps", "What are the steps to make {title}?"),
        ("directions_method", "Describe the method for {title}."),
        ("directions_cook", "How do you cook {title}?"),
        ("directions_make", "How do you make {title}?"),
        ("directions_process", "What is the process for making {title}?"),
    ),
    "metadata": (
        ("metadata_year_book", "In which year and book was {title} published?"),
        ("metadata_when_book", "When was {title} published, and in which book?"),
        (
            "metadata_source",
            "What is the publication year and source book for {title}?",
        ),
        ("metadata_cookbook", "In what year and cookbook did {title} appear?"),
        ("metadata_published", "When and where was {title} published?"),
        ("metadata_source_title", "What book and year are the source for {title}?"),
    ),
    "duration": (
        ("duration_cook", "How long does {title} take to cook?"),
        ("duration_time", "How much time does {title} need?"),
        ("duration_cooking_time", "What is the cooking time for {title}?"),
        ("duration_cooked", "How long should {title} be cooked?"),
        ("duration_for", "For how long is {title} cooked?"),
        ("duration_given", "What duration is given for {title}?"),
    ),
    "quantity": (
        ("quantity_what", "What quantity of {term} does {title} use?"),
        ("quantity_how_much", "How much {term} does {title} use?"),
        ("quantity_used", "How much {term} is used in {title}?"),
        ("quantity_require", "What amount of {term} does {title} require?"),
        ("quantity_needed", "How much {term} is needed for {title}?"),
        ("quantity_contains", "What quantity of {term} does {title} contain?"),
    ),
    "multi_hop": (
        ("multi_hop_which", "Which two {year} recipes use both {a} and {b}?"),
        ("multi_hop_name", "Name two {year} recipes that use both {a} and {b}."),
        ("multi_hop_pair", "Which pair of {year} recipes includes both {a} and {b}?"),
        ("multi_hop_find", "Find two {year} recipes that contain both {a} and {b}."),
        ("multi_hop_dishes", "Which two {year} dishes use {a} and {b}?"),
        ("multi_hop_what", "What are two {year} recipes that use both {a} and {b}?"),
    ),
    "temporal": (
        ("temporal_both", "Did {title1} ({year1}) and {title2} ({year2}) both use {term}?"),
        ("temporal_do_both", "Do both {title1} and {title2} use {term}?"),
        ("temporal_is_used", "Is {term} used in both {title1} and {title2}?"),
        ("temporal_include", "Did both recipes, {title1} and {title2}, include {term}?"),
        ("temporal_was_used", "Was {term} used in both {title1} and {title2}?"),
        ("temporal_contain", "Do {title1} and {title2} both contain {term}?"),
    ),
    "no_recipe": (
        ("no_recipe_what", "What ingredients are used in {dish}?"),
        ("no_recipe_which", "Which ingredients does {dish} require?"),
        ("no_recipe_list", "List the ingredients for {dish}."),
        ("no_recipe_goes_into", "What goes into {dish}?"),
        ("no_recipe_contain", "What does {dish} contain?"),
        ("no_recipe_needed", "What ingredients are needed for {dish}?"),
    ),
    "out_of_period": (
        ("out_of_period_prepared", "How was {title} prepared in 1900?"),
        ("out_of_period_steps", "What were the steps to make {title} in 1900?"),
        ("out_of_period_method", "Describe the method for {title} in 1900."),
        ("out_of_period_cook", "How do you cook {title} in 1900?"),
        ("out_of_period_make", "How do you make {title} in 1900?"),
        ("out_of_period_process", "What is the process for making {title} in 1900?"),
    ),
}

INGREDIENT_TERMS = (
    "almonds",
    "allspice",
    "apples",
    "baking powder",
    "beef",
    "brandy",
    "bread",
    "butter",
    "cheese",
    "cherries",
    "chicken",
    "chocolate",
    "cinnamon",
    "citron",
    "cloves",
    "corn",
    "cream",
    "currants",
    "eggs",
    "fish",
    "flour",
    "ginger",
    "ham",
    "honey",
    "lard",
    "lemon",
    "mace",
    "milk",
    "molasses",
    "nutmeg",
    "oats",
    "onions",
    "orange",
    "peaches",
    "pears",
    "pepper",
    "plums",
    "potatoes",
    "raisins",
    "raspberries",
    "rice",
    "rose water",
    "rose-water",
    "salt",
    "strawberries",
    "suet",
    "sugar",
    "treacle",
    "vanilla",
    "water",
    "wine",
    "yeast",
)

TIME_RE = re.compile(
    r"\b(?:about\s+|another\s+|nearly\s+|over\s+)?"
    r"((?:\d+(?:\.\d+)?|one|two|three|four|five|six|seven|eight|nine|ten|"
    r"eleven|twelve|half|quarter|a|an)(?:\s+and\s+a\s+half)?)"
    r"\s+(minutes?|hours?|days?|weeks?|months?)\b",
    re.IGNORECASE,
)
COOK_VERB_RE = re.compile(
    r"\b(bake|boil|steam|simmer|stew|cook|fry|roast|chill|set|stand|"
    r"soak|rest|infuse|brown|scald)\b",
    re.IGNORECASE,
)
QUANTITY_RE = re.compile(
    r"^\s*(?:\d|a\b|an\b|one\b|two\b|three\b|four\b|five\b|six\b|"
    r"seven\b|eight\b|nine\b|ten\b|half\b|quarter\b|dozen\b)",
    re.IGNORECASE,
)
QUANTITY_HINT_RE = re.compile(
    r"\b(cup|cups|spoon|spoonful|spoonfuls|pound|pounds|ounce|ounces|"
    r"quart|quarts|pint|pints|gill|gills|glass|glasses|handful|"
    r"piece|pieces|dozen)\b",
    re.IGNORECASE,
)


def _pick_template(kind: str, counter: int) -> tuple[str, str]:
    templates = TEMPLATES[kind]
    return templates[(counter - 1) % len(templates)]


def ingredient_terms(text: str) -> set[str]:
    lower = text.lower()
    return {
        term
        for term in INGREDIENT_TERMS
        if re.search(rf"(?<![a-z]){re.escape(term)}(?![a-z])", lower)
    }


def _doc_terms(doc: dict) -> set[str]:
    lines = (doc.get("sections") or {}).get("ingredients") or []
    return ingredient_terms("\n".join(str(line) for line in lines))


def extract_duration(doc: dict) -> str | None:
    for raw in (doc.get("sections") or {}).get("directions") or []:
        text = _clean_item(str(raw))
        if not COOK_VERB_RE.search(text):
            continue
        if TIME_RE.search(text):
            return text
    return None


def extract_quantity(doc: dict) -> tuple[str, str] | None:
    for raw in (doc.get("sections") or {}).get("ingredients") or []:
        text = _clean_item(str(raw))
        if not text or not QUANTITY_RE.search(text):
            continue
        if not QUANTITY_HINT_RE.search(text):
            continue
        terms = ingredient_terms(text)
        if not terms:
            continue
        lower = text.lower()
        term = min(terms, key=lambda value: lower.find(value))
        return text, term
    return None


def _make_example(
    *,
    example_id: str,
    kind: str,
    doc: dict,
    evidence_passages: list[dict],
    question: str,
    template_id: str,
    as_of: int | None,
    target: dict,
    registry: Path,
    split: str,
) -> dict:
    evidence = format_evidence(evidence_passages)
    prompt, prompt_meta = render_prompt(
        registry,
        question,
        as_of,
        evidence,
        few_shot=False,
    )
    return {
        "example_id": example_id,
        "kind": kind,
        "split": split,
        "source_doc_id": str(doc["doc_id"]),
        "source_title": str(doc.get("source_title") or ""),
        "source_year": int(doc.get("source_year") or 0),
        "query": question,
        "template_id": template_id,
        "as_of": as_of,
        "evidence_passage_ids": [
            str(passage["passage_id"]) for passage in evidence_passages
        ],
        "evidence_sections": [
            str(passage.get("section") or "") for passage in evidence_passages
        ],
        "prompt_id": prompt_meta.get("id"),
        "prompt_version": prompt_meta.get("version"),
        "prompt": prompt,
        "target": target,
        "target_json": json.dumps(target, ensure_ascii=False, separators=(",", ":")),
    }


def _distractor(
    rng: random.Random,
    distractor_ids: list[str],
    passages_by_id: dict[str, dict],
    own_ids: set[str],
) -> dict:
    while True:
        passage_id = rng.choice(distractor_ids)
        if passage_id not in own_ids:
            return passages_by_id[passage_id]


def _build_simple(
    *,
    kind: str,
    docs: dict[str, dict],
    by_doc: dict[str, dict[str, dict]],
    candidates: list[str],
    rng: random.Random,
    quota: int,
    distractor_ids: list[str],
    passages_by_id: dict[str, dict],
    registry: Path,
    split: str,
) -> list[dict]:
    examples: list[dict] = []
    counter = 0
    for doc_id in candidates:
        if len(examples) >= quota:
            break
        doc = docs[doc_id]
        sections = by_doc[doc_id]
        title = str(doc.get("title") or doc_id)
        source_year = int(doc.get("source_year") or 0)
        counter += 1
        template_id, template = _pick_template(kind, counter)
        own_ids = {str(passage["passage_id"]) for passage in sections.values()}

        if kind == "ingredients":
            evidence = sections["ingredients"]
            items = _items((doc.get("sections") or {}).get("ingredients"), limit=8)
            try:
                answer = _answer_ingredients(title, items)
            except ValueError:
                continue
            target = _target(
                answer=answer,
                abstain=False,
                abstain_reason=None,
                confidence=0.85,
            )
            question = template.format(title=title)
            as_of = source_year
        elif kind == "directions":
            evidence = sections["directions"]
            items = _items((doc.get("sections") or {}).get("directions"), limit=3)
            try:
                answer = _answer_directions(title, items)
            except ValueError:
                continue
            target = _target(
                answer=answer,
                abstain=False,
                abstain_reason=None,
                confidence=0.8,
            )
            question = template.format(title=title)
            as_of = source_year
        elif kind == "metadata":
            evidence = sections["directions"]
            answer = (
                f"{title} was published in {source_year} in "
                f"{doc.get('source_title')}."
            )
            target = _target(
                answer=answer,
                abstain=False,
                abstain_reason=None,
                confidence=0.9,
            )
            question = template.format(title=title)
            as_of = source_year
        elif kind == "duration":
            line = extract_duration(doc)
            if line is None:
                continue
            evidence = sections["directions"]
            answer = f"According to the directions: {line}"
            target = _target(
                answer=answer,
                abstain=False,
                abstain_reason=None,
                confidence=0.75,
            )
            question = template.format(title=title)
            as_of = source_year
        else:
            extracted = extract_quantity(doc)
            if extracted is None:
                continue
            line, term = extracted
            evidence = sections["ingredients"]
            answer = f"The ingredients list says: {line}"
            target = _target(
                answer=answer,
                abstain=False,
                abstain_reason=None,
                confidence=0.75,
            )
            question = template.format(title=title, term=term)
            as_of = source_year

        evidence_passages = [evidence]
        if kind in {"ingredients", "directions", "metadata", "duration", "quantity"}:
            evidence_passages.append(
                _distractor(rng, distractor_ids, passages_by_id, own_ids)
            )

        examples.append(
            _make_example(
                example_id=f"{kind}_{counter:04d}",
                kind=kind,
                doc=doc,
                evidence_passages=evidence_passages,
                question=question,
                template_id=template_id,
                as_of=as_of,
                target=target,
                registry=registry,
                split=split,
            )
        )
    return examples


def _build_multi_hop(
    *,
    docs: dict[str, dict],
    by_doc: dict[str, dict[str, dict]],
    candidates: list[str],
    rng: random.Random,
    quota: int,
    registry: Path,
    split: str,
) -> list[dict]:
    by_year: dict[int, list[tuple[str, set[str]]]] = defaultdict(list)
    for doc_id in candidates:
        doc = docs[doc_id]
        terms = _doc_terms(doc)
        if len(terms) >= 2:
            by_year[int(doc.get("source_year") or 0)].append((doc_id, terms))

    pairs: list[tuple[int, str, str, list[str]]] = []
    for year, items in by_year.items():
        for first in range(len(items)):
            for second in range(first + 1, len(items)):
                doc_a, terms_a = items[first]
                doc_b, terms_b = items[second]
                common = sorted(terms_a & terms_b)
                title_a = str(docs[doc_a].get("title") or doc_a)
                title_b = str(docs[doc_b].get("title") or doc_b)
                if len(common) < 2 or title_a.lower() == title_b.lower():
                    continue
                pairs.append((year, doc_a, doc_b, common[:2]))
    rng.shuffle(pairs)

    examples: list[dict] = []
    counter = 0
    for year, doc_a, doc_b, common in pairs:
        if len(examples) >= quota:
            break
        doc = docs[doc_a]
        title_a = str(doc.get("title") or doc_a)
        title_b = str(docs[doc_b].get("title") or doc_b)
        counter += 1
        template_id, template = _pick_template("multi_hop", counter)
        question = template.format(year=year, a=common[0], b=common[1])
        answer = f"The two recipes are {title_a} and {title_b}."
        target = _target(
            answer=answer,
            abstain=False,
            abstain_reason=None,
            confidence=0.8,
        )
        examples.append(
            _make_example(
                example_id=f"multi_hop_{counter:04d}",
                kind="multi_hop",
                doc=doc,
                evidence_passages=[
                    by_doc[doc_a]["ingredients"],
                    by_doc[doc_b]["ingredients"],
                ],
                question=question,
                template_id=template_id,
                as_of=year,
                target=target,
                registry=registry,
                split=split,
            )
        )
    return examples


def _build_temporal(
    *,
    docs: dict[str, dict],
    by_doc: dict[str, dict[str, dict]],
    candidates: list[str],
    rng: random.Random,
    quota: int,
    registry: Path,
    split: str,
) -> list[dict]:
    usable = [
        doc_id
        for doc_id in candidates
        if (docs[doc_id].get("sections") or {}).get("ingredients")
    ]
    examples: list[dict] = []
    seen: set[tuple[str, str, str, str]] = set()
    attempts = 0
    counter = 0
    while len(examples) < quota and attempts < 20000:
        attempts += 1
        if len(usable) < 2:
            break
        doc_a, doc_b = rng.sample(usable, 2)
        doc_a, doc_b = docs[doc_a], docs[doc_b]
        year_a = int(doc_a.get("source_year") or 0)
        year_b = int(doc_b.get("source_year") or 0)
        if year_a == year_b:
            continue
        terms_a = _doc_terms(doc_a)
        terms_b = _doc_terms(doc_b)
        common = sorted(terms_a & terms_b)
        only_a = sorted(terms_a - terms_b)
        only_b = sorted(terms_b - terms_a)
        if common:
            term = common[0]
            expected = "yes"
        elif only_a:
            term = only_a[0]
            expected = "no"
        elif only_b:
            term = only_b[0]
            expected = "no"
        else:
            continue
        title_a = str(doc_a.get("title") or doc_a["doc_id"])
        title_b = str(doc_b.get("title") or doc_b["doc_id"])
        if title_a.lower() == title_b.lower():
            continue
        key = (doc_a["doc_id"], doc_b["doc_id"], term, expected)
        if key in seen:
            continue
        seen.add(key)
        counter += 1
        template_id, template = _pick_template("temporal", counter)
        question = template.format(
            title1=title_a,
            title2=title_b,
            year1=year_a,
            year2=year_b,
            term=term,
        )
        if expected == "yes":
            answer = f"Yes. Both {title_a} and {title_b} use {term}."
        else:
            answer = f"No. {title_a} uses {term}, but {title_b} does not."
        target = _target(
            answer=answer,
            abstain=False,
            abstain_reason=None,
            confidence=0.75,
        )
        examples.append(
            _make_example(
                example_id=f"temporal_{counter:04d}",
                kind="temporal",
                doc=doc_a,
                evidence_passages=[
                    by_doc[doc_a["doc_id"]]["ingredients"],
                    by_doc[doc_b["doc_id"]]["ingredients"],
                ],
                question=question,
                template_id=template_id,
                as_of=max(year_a, year_b),
                target=target,
                registry=registry,
                split=split,
            )
        )
    return examples


def _build_abstain(
    *,
    kind: str,
    docs: dict[str, dict],
    by_doc: dict[str, dict[str, dict]],
    candidates: list[str],
    rng: random.Random,
    quota: int,
    distractor_ids: list[str],
    passages_by_id: dict[str, dict],
    registry: Path,
    split: str,
) -> list[dict]:
    examples: list[dict] = []
    counter = 0
    for doc_id in candidates:
        if len(examples) >= quota:
            break
        doc = docs[doc_id]
        sections = by_doc[doc_id]
        title = str(doc.get("title") or doc_id)
        counter += 1
        template_id, template = _pick_template(kind, counter)
        own_ids = {str(passage["passage_id"]) for passage in sections.values()}

        if kind == "no_recipe":
            dish = FICTIONAL_DISHES[(counter - 1) % len(FICTIONAL_DISHES)]
            evidence_a = _distractor(
                rng, distractor_ids, passages_by_id, own_ids
            )
            evidence_b = _distractor(
                rng,
                distractor_ids,
                passages_by_id,
                own_ids | {str(evidence_a["passage_id"])},
            )
            target = _target(
                answer="",
                abstain=True,
                abstain_reason="no_recipe",
                confidence=0.0,
            )
            question = template.format(dish=dish)
            as_of = None
            source_doc = docs[str(evidence_a["doc_id"])]
        else:
            evidence_a = sections["directions"]
            evidence_b = _distractor(
                rng, distractor_ids, passages_by_id, own_ids
            )
            target = _target(
                answer="",
                abstain=True,
                abstain_reason="out_of_period",
                confidence=0.0,
            )
            question = template.format(title=title)
            as_of = 1900
            source_doc = doc

        examples.append(
            _make_example(
                example_id=f"{kind}_{counter:04d}",
                kind=kind,
                doc=source_doc,
                evidence_passages=[evidence_a, evidence_b],
                question=question,
                template_id=template_id,
                as_of=as_of,
                target=target,
                registry=registry,
                split=split,
            )
        )
    return examples


def build_examples_v3(
    docs: dict[str, dict],
    passages: list[dict],
    *,
    seed: int = 42,
    quotas: dict[str, int] | None = None,
    exclude_year: int = 1824,
    split: str = "train",
    registry: Path = DEFAULT_REGISTRY,
) -> list[dict]:
    quotas = dict(quotas or DEFAULT_QUOTAS)
    if set(quotas) != set(KIND_ORDER):
        raise ValueError(f"quotas must define exactly {KIND_ORDER}")

    by_doc, allowed_ids = _group_passages(
        passages,
        split=split,
        exclude_year=exclude_year,
    )
    candidates = _candidate_docs(
        docs,
        by_doc,
        split=split,
        exclude_year=exclude_year,
    )
    size = sum(quotas.values())
    if len(candidates) < size:
        raise ValueError(f"need {size} candidate docs, found {len(candidates)}")

    rng = random.Random(seed)
    rng.shuffle(candidates)
    distractor_ids = sorted(allowed_ids)
    passages_by_id = {str(passage["passage_id"]): passage for passage in passages}

    examples: list[dict] = []
    for kind in ("ingredients", "directions", "metadata", "duration", "quantity"):
        examples.extend(
            _build_simple(
                kind=kind,
                docs=docs,
                by_doc=by_doc,
                candidates=candidates,
                rng=rng,
                quota=quotas[kind],
                distractor_ids=distractor_ids,
                passages_by_id=passages_by_id,
                registry=registry,
                split=split,
            )
        )
    examples.extend(
        _build_multi_hop(
            docs=docs,
            by_doc=by_doc,
            candidates=candidates,
            rng=rng,
            quota=quotas["multi_hop"],
            registry=registry,
            split=split,
        )
    )
    examples.extend(
        _build_temporal(
            docs=docs,
            by_doc=by_doc,
            candidates=candidates,
            rng=rng,
            quota=quotas["temporal"],
            registry=registry,
            split=split,
        )
    )
    for kind in ("no_recipe", "out_of_period"):
        examples.extend(
            _build_abstain(
                kind=kind,
                docs=docs,
                by_doc=by_doc,
                candidates=candidates,
                rng=rng,
                quota=quotas[kind],
                distractor_ids=distractor_ids,
                passages_by_id=passages_by_id,
                registry=registry,
                split=split,
            )
        )

    counts = Counter(row["kind"] for row in examples)
    missing = {
        kind: quota - counts.get(kind, 0)
        for kind, quota in quotas.items()
        if counts.get(kind, 0) < quota
    }
    if missing:
        raise ValueError(f"could not fill quotas: {missing}")

    examples.sort(key=lambda row: row["example_id"])
    return examples


def build_result(
    docs: dict[str, dict],
    passages: list[dict],
    *,
    out_path: Path,
    audit_path: Path,
    sha256_path: Path,
    seed: int = 42,
    quotas: dict[str, int] | None = None,
    exclude_year: int = 1824,
    split: str = "train",
    registry: Path = DEFAULT_REGISTRY,
):
    examples = build_examples_v3(
        docs,
        passages,
        seed=seed,
        quotas=quotas,
        exclude_year=exclude_year,
        split=split,
        registry=registry,
    )
    allowed_ids = {
        str(passage["passage_id"])
        for passage in passages
        if passage.get("split") == split
        and int(passage.get("source_year") or 0) != exclude_year
    }
    source_doc_ids = {
        str(doc["doc_id"])
        for doc in docs.values()
        if doc.get("split") == split
        and int(doc.get("source_year") or 0) != exclude_year
    }
    return write_dataset(
        examples,
        out_path=out_path,
        audit_path=audit_path,
        sha256_path=sha256_path,
        allowed_ids=allowed_ids,
        source_doc_ids=source_doc_ids,
        exclude_year=exclude_year,
    )

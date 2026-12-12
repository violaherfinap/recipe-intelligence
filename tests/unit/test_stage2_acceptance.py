"""Stage 2 acceptance: the q099 and q062 failure patterns stay closed.

Both tests use a permissive scorer so only the alignment rules (not NLI) can
block the claim. `q099` false-confident was a claim about how to roast that
never answered the asked temperature; `q062` false-confident was a "both"
claim whose second side did not mention the asked action.
"""

from __future__ import annotations

from recipe_qa.generation.schema import AnswerPayload, Claim
from recipe_qa.retrieval.types import Hit
from recipe_qa.verify.claims import verify_claims
from recipe_qa.verify.nli import NliScores


class PremiseScorer:
    def __init__(self, mapping: dict[str, tuple[float, float]]) -> None:
        self.mapping = mapping

    def __call__(self, premise: str, hypothesis: str) -> NliScores:
        entailment, contradiction = self.mapping[premise]
        return NliScores(
            entailment=entailment,
            contradiction=contradiction,
            neutral=max(0.0, 1.0 - entailment - contradiction),
        )


def _hit(
    passage_id: str,
    text: str,
    year: int,
    doc_id: str,
) -> Hit:
    return Hit(
        passage_id=passage_id,
        doc_id=doc_id,
        score=1.0,
        passage={
            "passage_id": passage_id,
            "doc_id": doc_id,
            "text": text,
            "source_year": year,
        },
        rank=1,
    )


def _payload(claim_text: str) -> AnswerPayload:
    return AnswerPayload(
        query_id="q000",
        answer=claim_text,
        claims=[Claim(claim_id="c1", claim=claim_text, verdict="SUPPORTED")],
    )


def test_q099_pattern_temperature_question_without_temperature_abstains():
    question = "What internal temperature should the 1851 roast beef reach?"
    claim_text = (
        "Set the roaster at a tolerable distance and let the meat heat gradually."
    )
    evidence = (
        "Set the roaster at a tolerable distance from the fire and let the meat "
        "heat gradually."
    )
    payload, report = verify_claims(
        _payload(claim_text),
        [_hit("p1", evidence, year=1851, doc_id="doc:beef")],
        PremiseScorer({evidence: (0.95, 0.0)}),
        model="fake",
        query_text=question,
    )
    assert report.supported == 0
    assert report.dropped == 1
    assert report.abstained
    assert payload.abstain
    assert payload.answer == ""


def test_q062_pattern_aggregate_needs_attribute_on_both_sides():
    question = (
        "Did the 1851 and 1871 baked apple recipes both instruct the cook to "
        "peel the apples?"
    )
    claim_text = "Yes, both recipes instruct the cook to peel the apples."
    peel = "Peel the apples and bake them in a slow oven."
    core = "Core the apples and bake them in a slow oven."
    hits = [
        _hit("p1", peel, year=1851, doc_id="doc:1851"),
        _hit("p2", core, year=1871, doc_id="doc:1871"),
    ]
    payload, report = verify_claims(
        _payload(claim_text),
        hits,
        # Both passages mention the apples, but only 1851 mentions peeling.
        PremiseScorer({peel: (0.95, 0.0), core: (0.05, 0.0)}),
        model="fake",
        query_text=question,
    )
    assert report.supported == 0
    assert report.dropped == 1
    assert report.abstained
    assert payload.abstain

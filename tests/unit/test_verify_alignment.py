from __future__ import annotations

from recipe_qa.retrieval.types import Hit
from recipe_qa.verify.alignment import analyze, numbers, violation


def _hit(
    text: str,
    year: int | None = 1871,
    doc_id: str = "ye-old-american:recipe",
) -> Hit:
    return Hit(
        passage_id=f"{doc_id}#directions#0",
        doc_id=doc_id,
        score=1.0,
        passage={
            "passage_id": f"{doc_id}#directions#0",
            "doc_id": doc_id,
            "text": text,
            "source_year": year,
        },
        rank=1,
    )


def test_numbers_normalizes_words_and_digits():
    assert numbers("twenty-four hours") == {"24"}
    assert numbers("forty-five to fifty minutes") == {"45", "50"}
    assert numbers("3 eggs") == {"3"}
    assert {"1", "0.5"} <= numbers("one and a half hours")


def test_analyze_marks_measurement_and_multi_year_scope():
    scope = analyze(
        "Did the 1851 and 1871 baked apple recipes both instruct the cook to peel?",
        "Yes, both recipes instruct the cook to peel the apples.",
    )
    assert scope.measurement is False
    assert scope.needs_years is True
    assert scope.needs_docs is True
    assert scope.years == (1851, 1871)

    temperature = analyze(
        "What internal temperature should the 1851 roast beef reach?",
        "The meat should be allowed to heat gradually.",
    )
    assert temperature.measurement is True


def test_violation_rejects_measurement_without_number():
    claim = "After setting the roaster at a tolerable distance, the meat should heat gradually."
    question = "What internal temperature should the 1851 roast beef reach?"
    assert violation(claim, question, [_hit(claim)]) == "missing_measurement"


def test_violation_rejects_storage_duration_for_cooking_time():
    question = "How long are the sealed bottles of damsons kept in slowly boiling water?"
    claim = "The sealed bottles of damsons were kept in slowly boiling water for twelve months."
    text = (
        "4. Put the bottles into cold water, hang them over the fire\n"
        "5. Let them heat slowly, let the water boil slowly for half an hour\n"
        "8. They will keep twelve months if the bottles are stopped tight"
    )
    assert violation(claim, question, [_hit(text, year=1796)]) == "long_unit"


def test_violation_accepts_grounded_duration():
    question = "How long are the 1871 quinces steamed in the oven?"
    claim = "The quinces were steamed in the oven for 1 hour."
    text = "1. Steam the quinces in the oven for one hour."
    assert violation(claim, question, [_hit(text)]) is None


def test_violation_rejects_two_year_answer_with_one_year_evidence():
    question = "How did the liquid in stewed oysters differ between the 1851 and 1871 recipes?"
    claim = "The 1851 stewed oysters were simmered for approximately five minutes."
    text = "1. Stew the oysters five minutes."
    assert violation(claim, question, [_hit(text, year=1851)]) == "years"


def test_violation_rejects_aggregate_claim_with_one_document():
    question = "Which two 1851 recipes use both cloves and nutmeg?"
    claim = "The 1851 Mulled Wine and Quince Cordial both use cloves and nutmeg."
    text = "1. Boil nutmeg, cinnamon and cloves in wine."
    assert violation(claim, question, [_hit(text, year=1851)]) == "docs"


def test_violation_rejects_quantity_about_another_ingredient():
    question = "How much butter is added to a pound of potatoes?"
    claim = "1 pound of mashed potatoes."
    text = "- 1 pound of mashed potatoes"
    assert violation(claim, question, [_hit(text)]) == "missing_head_noun"


def test_violation_rejects_number_absent_from_evidence():
    question = "How long is the cake baked?"
    claim = "The cake is baked for 45 minutes."
    assert violation(claim, question, [_hit("Bake for one hour.")]) == "ungrounded_number"


def test_violation_rejects_one_sided_comparison():
    question = "How did the scalloped clams differ between the 1871 and 1887 recipes?"
    claim = "The 1871 recipe involved chopping the clams finely."
    hits = [
        _hit("1. Chop the clams finely.", year=1871, doc_id="doc:a"),
        _hit("2. Add minced celery and bacon.", year=1887, doc_id="doc:b"),
    ]
    assert violation(claim, question, hits) == "single_side"


def test_violation_rejects_serialized_list_claim():
    question = "Which two 1851 recipes use both cloves and nutmeg?"
    claim = "['Boil nutmeg and cloves in wine', 'Mix two ounces of sugar']"
    assert violation(claim, question, [_hit("Boil nutmeg and cloves in wine.")]) == "not_a_claim"

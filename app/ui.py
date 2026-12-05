"""Streamlit UI for the recipe QA serving pipeline (landing page + chat)."""

from __future__ import annotations

import json
import os
import time
import uuid
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from html import escape as esc

import streamlit as st

from app.benchmark import (
    ADVANCED_IDS,
    B6_DETAIL,
    BENCHMARK,
    BENCHMARK_NOTE,
    BENCHMARK_PROVENANCE,
    MODE_OPTIONS,
    mode_label,
)
from app.service import DEFAULT_CONFIG_ID, ServingService
from app.theme import CSS, ICONS

try:  # httpx is a dev dependency; the UI still works without it.
    import httpx
except ImportError:  # pragma: no cover - optional dependency
    httpx = None

HISTORY_PAGE_SIZE = 20
EVIDENCE_PAGE_SIZE = 3
API_BASE = os.environ.get("RECIPE_API_URL", "http://127.0.0.1:8000").rstrip("/")

_MONTHS_ID = [
    "Jan",
    "Feb",
    "Mar",
    "Apr",
    "Mei",
    "Jun",
    "Jul",
    "Agu",
    "Sep",
    "Okt",
    "Nov",
    "Des",
]

PROMPTS: list[tuple[str, str, str]] = [
    ("Rice bread", "1824", "How much rice goes into the 1824 rice bread?"),
    ("Fried oysters", "1824", "What are the oysters rolled in before frying in the 1824 recipe?"),
    ("Cocoanut custard", "1887", "How long is the 1887 cocoanut custard baked?"),
    ("Baked quinces", "1887", "How long are the 1887 quinces baked in the oven?"),
    ("Beefsteak roll", "1887", "How long does the 1887 beefsteak roll bake in a brisk oven?"),
    ("Apple pie", "1896", "How long is the 1896 apple pie baked?"),
]

VERDICT_CLASS = {
    "supported": "ri-pill-supported",
    "refuted": "ri-pill-refuted",
    "dropped": "ri-pill-dropped",
    "abstain": "ri-pill-abstain",
}

ABSTAIN_LABELS = {
    "not_specified": "Bukti belum cukup untuk menjawab",
    "no_recipe": "Tidak ada resep yang cocok",
    "no_evidence": "Tidak ada bukti pendukung",
    "format_error": "Format jawaban tidak valid",
}

FEATURES = [
    (
        "book",
        "Evidence & citations",
        "Setiap klaim menunjuk passage dan tahun sumber, bukan jawaban tanpa jejak.",
    ),
    (
        "shield",
        "Claim verification",
        "NLI memeriksa klaim terhadap bukti: didukung, dibantah, atau dibuang.",
    ),
    (
        "compass",
        "Guarded agent",
        "Tool call dibatasi budget dan otorisasi; path terlarang ditolak.",
    ),
    (
        "clock",
        "Temporal reasoning",
        "Filter tahun dan konflik antar-edisi ditangani secara eksplisit.",
    ),
    (
        "pause",
        "Abstain saat ragu",
        "Bila bukti tidak cukup, sistem menolak menjawab alih-alih berhalusinasi.",
    ),
    (
        "code",
        "API & UI",
        "FastAPI /ask, /configs, /health plus antarmuka chat yang bisa diaudit.",
    ),
]

STEPS = [
    ("01", "Retrieve", "Hybrid BM25 + dense mengambil passage paling relevan dari 11.266 chunk."),
    ("02", "Verify", "Verifier NLI dan cek sitasi menilai apakah klaim benar-benar didukung."),
    ("03", "Answer", "Jawaban akhir membawa sitasi, confidence, dan trace langkah agent."),
]

DEMO_RESULT: dict = {
    "query_id": "demo",
    "config": "b6_redteam",
    "question": "How much rice goes into the 1824 rice bread?",
    "retrieved": [
        {
            "rank": 1,
            "passage_id": "ye-old-american:rice-bread#directions#0",
            "section": "directions",
            "source_year": 1824,
            "source_title": "The Virginia Housewife; Or, Methodical Cook",
            "score": -3.92,
            "text": (
                "1. Boil six ounces of rice in a quart of water, till it is dry and soft\n"
                "2. put it into two pounds of flour\n3. mix it in well\n"
                "4. add two tea-spoonsful of salt, two large spoonsful of yeast"
            ),
        },
        {
            "rank": 2,
            "passage_id": "ye-old-american:rice-bread#ingredients#0",
            "section": "ingredients",
            "source_year": 1824,
            "source_title": "The Virginia Housewife; Or, Methodical Cook",
            "score": -5.27,
            "text": (
                "- six ounces of rice\n- a quart of water\n- two pounds of flour\n"
                "- two tea-spoonsful of salt\n- two large spoonsful of yeast"
            ),
        },
        {
            "rank": 3,
            "passage_id": "ye-old-american:to-boil-rice-2#ingredients#0",
            "section": "ingredients",
            "source_year": 1824,
            "source_title": "The Virginia Housewife; Or, Methodical Cook",
            "score": -8.54,
            "text": "- two cups full of rice\n- two and a half cups of cold water\n- a tea-spoonful of salt",
        },
        {
            "rank": 4,
            "passage_id": "ye-old-american:rice-waffles#directions#0",
            "section": "directions",
            "source_year": 1824,
            "source_title": "The Virginia Housewife; Or, Methodical Cook",
            "score": -9.11,
            "text": (
                "Boil the rice soft, rub it through a sieve, mix it with flour, "
                "milk, eggs, and a little salt; bake in a waffle iron."
            ),
        },
        {
            "rank": 5,
            "passage_id": "ye-old-american:rice-pudding#directions#0",
            "section": "directions",
            "source_year": 1824,
            "source_title": "The Virginia Housewife; Or, Methodical Cook",
            "score": -10.42,
            "text": (
                "Boil the rice with milk and sugar, add nutmeg and butter, "
                "and bake it in a slow oven until firm."
            ),
        },
    ],
    "answer": {
        "answer": "Six ounces of rice",
        "claims": [
            {
                "claim_id": "c1",
                "claim": "The 1824 rice bread uses six ounces of rice.",
                "verdict": "SUPPORTED",
                "as_of": 1824,
            }
        ],
        "abstain": False,
        "abstain_reason": None,
        "confidence": 0.9,
        "schema_valid": True,
    },
    "schema_valid": True,
    "latency_ms": 94200.0,
    "sufficiency": {"score": 0.25, "threshold": 0.17, "abstained": False},
    "verification": {"supported": 1, "refuted": 0, "dropped": 0},
    "fallback": {"triggered": False},
    "warnings": [],
    "agent": {
        "steps": 2,
        "tool_calls": 2,
        "tokens": 3242,
        "token_budget": 6000,
        "budget_exceeded": False,
        "unsafe_tool_call": False,
        "trace": [
            {"step": 1, "event": "model", "tokens": 632},
            {
                "step": 1,
                "event": "tool",
                "tool": "search_recipes",
                "ok": True,
                "latency_ms": 3336.18,
                "tokens": 1276,
            },
            {
                "step": 2,
                "event": "directive",
                "directive": {"fallback": "final", "reason": "rule_final"},
            },
            {"step": 2, "event": "final", "reason": "rule_final", "tokens": 3242},
        ],
    },
}


@st.cache_resource
def get_service() -> ServingService:
    return ServingService()


def _now_ts() -> str:
    now = datetime.now()
    return f"{now.day:02d} {_MONTHS_ID[now.month - 1]} {now.year} · {now:%H:%M}"


@st.cache_data(ttl=20, show_spinner=False)
def _api_get(path: str, base: str = API_BASE) -> dict | None:
    """GET a small JSON document from the serving API, or None when offline."""

    if httpx is None:
        return None
    try:
        response = httpx.get(f"{base}{path}", timeout=1.5)
        response.raise_for_status()
        payload = response.json()
    except Exception:
        return None
    return payload if isinstance(payload, dict) else None


def _api_online() -> bool:
    health = _api_get("/health")
    return bool(health and health.get("status") == "ok")


def _configs_and_benchmark() -> tuple[list[dict], list[dict], str, str, bool]:
    """Prefer API metadata, fall back to local configs and the bundled table."""

    payload = _api_get("/configs")
    configs = (payload or {}).get("configs") or []
    benchmark_payload = _api_get("/benchmark") or {}
    benchmark = benchmark_payload.get("benchmark") or BENCHMARK
    note = benchmark_payload.get("note") or BENCHMARK_NOTE
    provenance = benchmark_payload.get("provenance") or BENCHMARK_PROVENANCE
    online = bool(configs) and _api_online()
    if not online:
        configs = get_service().list_configs()
    return configs, benchmark, note, provenance, online


def _new_id() -> str:
    return uuid.uuid4().hex[:10]


def _ask_via_api(
    question: str,
    *,
    config_id: str,
    as_of: int | None,
    timeout_s: float,
) -> dict | None:
    """POST /ask to the serving API; None lets the caller use the local service."""

    if httpx is None:
        return None
    try:
        response = httpx.post(
            f"{API_BASE}/ask",
            json={
                "question": question,
                "config_id": config_id,
                "as_of": as_of,
                "timeout_s": timeout_s,
            },
            timeout=httpx.Timeout(
                connect=5.0,
                read=timeout_s + 15.0,
                write=30.0,
                pool=5.0,
            ),
        )
        response.raise_for_status()
        payload = response.json()
    except Exception:
        return None
    return payload if isinstance(payload, dict) else None


def _recipe_name(passage_id: str) -> str:
    slug = passage_id.split(":")[-1].split("#")[0] if passage_id else ""
    return slug.replace("-", " ").title() or "Passage"


def _evidence_rows(result: dict) -> list[dict]:
    rows: list[dict] = []
    seen: set[str] = set()
    for hit in result.get("retrieved") or []:
        passage = hit.get("passage") or {}
        passage_id = str(hit.get("passage_id") or passage.get("passage_id") or "")
        if not passage_id or passage_id in seen:
            continue
        seen.add(passage_id)
        rows.append(
            {
                "passage_id": passage_id,
                "recipe": _recipe_name(passage_id),
                "year": passage.get("source_year") or hit.get("source_year"),
                "source": passage.get("source_title") or hit.get("source_title") or "",
                "section": passage.get("section") or hit.get("section") or "",
                "score": hit.get("score"),
                "passage": (passage.get("text") or hit.get("text") or "")[:600],
            }
        )
    answer = result.get("answer") or {}
    for claim in answer.get("claims") or []:
        evidence = (claim.get("evidence_for") or []) + (claim.get("evidence_against") or [])
        for item in evidence:
            passage_id = str(item.get("passage_id") or "")
            if not passage_id or passage_id in seen:
                continue
            seen.add(passage_id)
            rows.append(
                {
                    "passage_id": passage_id,
                    "recipe": _recipe_name(passage_id),
                    "year": item.get("source_year"),
                    "source": "",
                    "section": "",
                    "score": None,
                    "passage": (item.get("span") or "")[:600],
                }
            )
    return rows


def _fmt_ms(value: float | None) -> str:
    if value is None:
        return "—"
    if value >= 60_000:
        minutes, seconds = divmod(value / 1000, 60)
        return f"{int(minutes)} mnt {seconds:.0f} dtk"
    if value >= 1000:
        return f"{value / 1000:.1f} dtk".replace(".", ",")
    return f"{value:.0f} ms"


def _demo_messages() -> list[dict]:
    ts = _now_ts()
    return [
        {
            "id": _new_id(),
            "role": "user",
            "content": DEMO_RESULT["question"],
            "config_id": DEMO_RESULT["config"],
            "as_of": 1824,
            "demo": True,
            "ts": ts,
        },
        {
            "id": _new_id(),
            "role": "assistant",
            "result": DEMO_RESULT,
            "config_id": DEMO_RESULT["config"],
            "as_of": 1824,
            "demo": True,
            "ts": ts,
        },
    ]


def _queue_question(question: str, *, config_id: str, as_of: int | None, demo: bool = False) -> None:
    question = question.strip()
    if not question:
        return
    st.session_state.setdefault("messages", []).append(
        {
            "id": _new_id(),
            "role": "user",
            "content": question,
            "config_id": config_id,
            "as_of": as_of,
            "demo": demo,
            "ts": _now_ts(),
        }
    )
    st.rerun()


def _clear_chat() -> None:
    st.session_state["messages"] = []
    st.session_state["messages_visible"] = HISTORY_PAGE_SIZE
    st.session_state["evidence_state"] = {}


def _go_chat() -> None:
    st.session_state["view"] = "chat"


def _go_landing() -> None:
    st.session_state["view"] = "landing"


def _init_state() -> None:
    if "messages" not in st.session_state:
        st.session_state["messages"] = []
    if "view" not in st.session_state:
        st.session_state["view"] = "chat" if st.query_params.get("view") == "chat" else "landing"
    st.session_state.setdefault("messages_visible", HISTORY_PAGE_SIZE)
    st.session_state.setdefault("evidence_state", {})
    wants_demo = str(st.query_params.get("demo", "")).lower() in {"1", "true", "yes"}
    if wants_demo and not st.session_state["messages"]:
        st.session_state["messages"] = _demo_messages()


def render_brand() -> None:
    st.markdown(
        '<div class="ri-brand">'
        f'<div class="ri-logo">{ICONS["book"]}</div>'
        "<div>"
        '<div class="ri-brand-title">Recipe Intelligence</div>'
        '<div class="ri-brand-sub">Evidence-grounded QA</div>'
        "</div>"
        "</div>",
        unsafe_allow_html=True,
    )


def render_landing() -> None:
    st.markdown(
        "<style>[data-testid='stSidebar']{display:none!important;}"
        "[data-testid='stSidebarCollapsedControl']{display:none!important;}</style>",
        unsafe_allow_html=True,
    )

    st.markdown(
        '<div class="ri-topnav"><div class="ri-topnav-inner">'
        '<a class="ri-topnav-brand" href="?view=chat">'
        f'<div class="ri-logo">{ICONS["book"]}</div>'
        "<b>Recipe Intelligence</b></a>"
        '<div class="ri-topnav-links">'
        '<a href="#kenapa">Kenapa</a><a href="#cara-kerja">Cara kerja</a>'
        '<a href="#arsip">Arsip</a></div>'
        '<a class="ri-topnav-cta" href="?view=chat">Mulai Bertanya →</a>'
        "</div></div>",
        unsafe_allow_html=True,
    )

    st.markdown(
        '<div class="ri-hero"><div class="ri-hero-inner">'
        '<div class="ri-hero-copy">'
        '<div class="ri-hero-kicker">Historical American Cookbooks · 1796–1910</div>'
        "<h1>Setiap resep lama,<br><em>punya sumber.</em></h1>"
        '<p class="ri-hero-lead">Tanya arsip 5.605 resep Amerika historis. Recipe '
        "Intelligence mengambil passage paling relevan, memverifikasi setiap klaim, "
        "lalu menjawab dengan sitasi — atau menolak menjawab saat bukti tidak cukup.</p>"
        '<div class="ri-hero-actions">'
        '<a class="ri-btn-primary" href="?view=chat">Mulai Bertanya →</a>'
        '<a class="ri-btn-ghost" href="#cara-kerja">Lihat cara kerja</a></div>'
        '<div class="ri-hero-trust">'
        f'<span>{ICONS["shield"]}Evidence-grounded</span>'
        f'<span>{ICONS["compass"]}Claim verification</span>'
        f'<span>{ICONS["clock"]}Temporal aware</span>'
        "</div></div>"
        '<div class="ri-artcard ri-hero-card">'
        '<div class="ri-artcard-head"><span class="ri-artcard-dot"></span>'
        "Live answer</div>"
        '<div class="ri-artcard-q">How much rice goes into the 1824 rice bread?</div>'
        '<div class="ri-artcard-a"><b>Answer</b><span>Six ounces of rice</span></div>'
        '<div class="ri-artcard-src"><b>Source</b> · The Virginia Housewife (1824) '
        "— ingredients passage</div>"
        "</div></div></div>",
        unsafe_allow_html=True,
    )

    with st.container(key="hero_search"):
        with st.form("hero_search_form", clear_on_submit=False):
            query_col, year_col, submit_col = st.columns([5, 2, 1.5])
            with query_col:
                question = st.text_input(
                    "Question",
                    placeholder="Tanya resep, bahan, atau tahun...",
                    label_visibility="collapsed",
                )
            with year_col:
                year = st.selectbox(
                    "Tahun",
                    ["Semua tahun", "1796", "1824", "1887", "1896", "1910"],
                    label_visibility="collapsed",
                )
            with submit_col:
                submitted = st.form_submit_button(
                    "Tanya →",
                    type="primary",
                    use_container_width=True,
                )
        if submitted:
            if not question.strip():
                st.warning("Tulis pertanyaan dulu, ya.")
            else:
                st.session_state["view"] = "chat"
                _queue_question(
                    question,
                    config_id=DEFAULT_CONFIG_ID,
                    as_of=None if year == "Semua tahun" else int(year),
                )

    band = [
        ("5.605", "Resep historis"),
        ("11.266", "Passage terindeks"),
        ("115", "Query benchmark"),
        ("0", "Unsafe calls (B6)"),
    ]
    st.markdown(
        '<div id="arsip" class="ri-stats-band">'
        + "".join(
            '<div class="ri-band-item">'
            f'<div class="ri-band-value">{esc(value)}</div>'
            f'<div class="ri-band-label">{esc(label)}</div>'
            "</div>"
            for value, label in band
        )
        + "</div>",
        unsafe_allow_html=True,
    )

    st.markdown(
        '<div id="kenapa" class="ri-block"><div class="ri-block-head">'
        '<div class="ri-eyebrow"><span class="ri-dotline"></span>Kenapa beda</div>'
        "<h2>Bukan sekadar jawaban — ada bukti di baliknya.</h2>"
        "<p>Pipeline dirancang untuk auditable question answering: retrieval, "
        "verifikasi, lalu jawaban yang bisa dilacak kembali ke passage aslinya.</p>"
        "</div><div class=\"ri-feature-grid\">"
        + "".join(
            '<div class="ri-feature">'
            f'<div class="ri-feature-icon">{ICONS[name]}</div>'
            f'<div class="ri-feature-title">{esc(title)}</div>'
            f'<div class="ri-feature-text">{esc(text)}</div>'
            "</div>"
            for name, title, text in FEATURES
        )
        + "</div></div>",
        unsafe_allow_html=True,
    )

    st.markdown(
        '<div id="cara-kerja" class="ri-block"><div class="ri-block-head">'
        '<div class="ri-eyebrow"><span class="ri-dotline"></span>Cara kerja</div>'
        "<h2>Tiga langkah, satu jawaban yang bisa dipertanggungjawabkan.</h2>"
        "</div><div class=\"ri-steps\">"
        + "".join(
            '<div class="ri-step">'
            f'<div class="ri-step-num">{esc(num)}</div>'
            f'<div class="ri-step-title">{esc(title)}</div>'
            f'<div class="ri-step-text">{esc(text)}</div>'
            "</div>"
            for num, title, text in STEPS
        )
        + "</div></div>",
        unsafe_allow_html=True,
    )

    st.markdown(
        '<div class="ri-cta-band">'
        "<h2>Siap bertanya ke arsip?</h2>"
        "<p>Masuk ke chat dan mulai dengan pertanyaan seperti "
        "“How much rice goes into the 1824 rice bread?”</p>"
        '<a class="ri-btn-primary" href="?view=chat">Masuk ke Chat →</a>'
        "</div>",
        unsafe_allow_html=True,
    )

    st.markdown(
        '<div class="ri-footer">Recipe Intelligence · evidence-grounded QA over '
        "historical American cookbooks · 5.605 resep · 1796–1910</div>",
        unsafe_allow_html=True,
    )


def render_appbar(config_id: str) -> None:
    st.markdown(
        '<div class="ri-appbar">'
        "<div>"
        '<div class="ri-appbar-eyebrow">Historical American Cookbooks</div>'
        '<div class="ri-appbar-title">Ask the archive</div>'
        '<div class="ri-appbar-sub">Jawaban berbasis bukti dari 5.605 resep historis '
        "dengan verifikasi klaim, sitasi passage, dan agent yang dijaga.</div>"
        "</div>"
        '<div class="ri-appbar-chips">'
        f'<span class="ri-pill-hero ri-accent">{esc(mode_label(config_id))}</span>'
        '<span class="ri-pill-hero">Live pipeline</span>'
        '<span class="ri-pill-hero">5.605 resep</span>'
        "</div>"
        "</div>",
        unsafe_allow_html=True,
    )


def render_empty_state(config_id: str, as_of: int | None) -> None:
    st.markdown(
        '<div class="ri-chat-empty">'
        '<div class="ri-eyebrow"><span class="ri-dotline"></span>Mulai dari sini</div>'
        '<div class="ri-chat-empty-title">Tanya arsip, lihat buktinya.</div>'
        '<p class="ri-chat-empty-text">Pilih contoh pertanyaan di bawah atau tulis '
        "pertanyaan sendiri. Setiap jawaban membawa klaim, passage sumber, dan "
        "trace agent yang bisa diaudit.</p>"
        "</div>",
        unsafe_allow_html=True,
    )
    st.markdown('<div class="ri-section-title">Contoh pertanyaan</div>', unsafe_allow_html=True)
    columns = st.columns(2)
    for index, (label, year, question) in enumerate(PROMPTS):
        with columns[index % 2]:
            if st.button(
                f"{label} · {year}",
                key=f"prompt-{index}",
                use_container_width=True,
            ):
                _queue_question(question, config_id=config_id, as_of=as_of)
    st.button(
        "Lihat contoh instan",
        key="demo-sample",
        type="primary",
        use_container_width=True,
        help="Tampilkan contoh jawaban rice bread tanpa memanggil model.",
        on_click=lambda: st.session_state.update(messages=_demo_messages()),
    )
    st.caption(
        "Live pipeline berjalan di CPU: biasanya 2–5 menit per pertanyaan. "
        "Contoh instan hanya untuk melihat tampilan."
    )


def _config_chips(selected: dict) -> list[str]:
    retrieval = selected.get("retrieval") or {}
    verification = selected.get("verification") or {}
    security = selected.get("security") or {}
    mode = str(retrieval.get("mode") or "none")
    if retrieval.get("rerank"):
        mode += " + rerank"
    return [
        f"retrieval: {mode}",
        f"verifier: {'NLI' if verification.get('enabled') else 'off'}",
        f"agent: {'guarded' if selected.get('agent') else 'off'}",
        f"adapter: {selected.get('adapter') or 'none'}",
        f"sanitize: {'on' if security.get('sanitize_evidence') else 'off'}",
        f"redact PII: {'on' if security.get('redact_pii') else 'off'}",
    ]


def render_sidebar(configs: list[dict]) -> tuple[str, bool, int]:
    available = {item["id"] for item in configs}
    mode_ids = [item["id"] for item in MODE_OPTIONS if item["id"] in available]
    if not mode_ids:
        mode_ids = sorted(available)
    default_index = (
        mode_ids.index(DEFAULT_CONFIG_ID) if DEFAULT_CONFIG_ID in mode_ids else 0
    )

    with st.sidebar:
        render_brand()
        st.button("← Beranda", key="back-home", on_click=_go_landing)
        st.divider()
        st.markdown('<div class="ri-side-label">Mode utama</div>', unsafe_allow_html=True)
        main_mode = st.radio(
            "Mode utama",
            mode_ids,
            index=default_index,
            key="mode_main",
            format_func=mode_label,
            label_visibility="collapsed",
        )
        descriptions = {item["id"]: item["desc"] for item in MODE_OPTIONS}
        if main_mode in descriptions:
            st.caption(descriptions[main_mode])

        advanced_ids = [item for item in ADVANCED_IDS if item in available]
        advanced = "none"
        if advanced_ids:
            with st.expander("Advanced (B0-B4)"):
                advanced = st.selectbox(
                    "Config advanced",
                    ["none", *advanced_ids],
                    key="mode_advanced",
                    format_func=lambda value: (
                        "Ikuti mode utama" if value == "none" else mode_label(value)
                    ),
                )
        config_id = main_mode if advanced == "none" else advanced

        selected = next((item for item in configs if item["id"] == config_id), {})
        st.markdown(
            f'<div class="ri-active-mode">{esc(mode_label(config_id))}</div>',
            unsafe_allow_html=True,
        )
        with st.expander("Detail teknis"):
            st.markdown(
                '<div class="ri-chiprow">'
                + "".join(
                    f'<span class="ri-chip">{esc(str(chip))}</span>'
                    for chip in _config_chips(selected)
                )
                + "</div>",
                unsafe_allow_html=True,
            )
            st.caption(
                "Timeout UI 360 dtk: di atas p95 B6 (~320 dtk), tetapi ekor "
                "multi-hop (~680 dtk) masih bisa terpotong."
            )

        st.divider()
        st.markdown('<div class="ri-side-label">Context</div>', unsafe_allow_html=True)
        use_as_of = st.toggle("Use as_of year", value=False, key="use_as_of")
        as_of = st.number_input(
            "as_of year",
            min_value=1000,
            max_value=2100,
            value=1824,
            step=1,
            disabled=not use_as_of,
        )

        st.divider()
        st.button(
            "Bersihkan chat",
            key="clear-chat",
            use_container_width=True,
            disabled=not st.session_state.get("messages"),
            on_click=_clear_chat,
        )
        with st.expander("About"):
            st.write(
                "Recipe Intelligence menjawab pertanyaan tentang resep Amerika "
                "historis dengan bukti passage. B6 Guarded adalah mode publik; "
                "B0-B4 tersedia untuk membandingkan pipeline. Tombol contoh "
                "instan tidak memanggil model."
            )
    return config_id, use_as_of, int(as_of)


def ask_with_progress(
    service: ServingService,
    question: str,
    *,
    config_id: str,
    as_of: int | None,
    timeout_s: float = 360.0,
    prefer_api: bool = False,
) -> dict:
    def run() -> dict:
        if prefer_api:
            remote = _ask_via_api(
                question,
                config_id=config_id,
                as_of=as_of,
                timeout_s=timeout_s,
            )
            if remote is not None:
                remote["served_by"] = "api"
                return remote
        result = service.ask(
            question,
            config_id=config_id,
            as_of=as_of,
            timeout_s=timeout_s,
        )
        result["served_by"] = "local"
        return result

    start = time.perf_counter()
    with st.status("Menyiapkan pipeline...", expanded=True) as status:
        with ThreadPoolExecutor(max_workers=1) as pool:
            future = pool.submit(run)
            while not future.done():
                elapsed = time.perf_counter() - start
                if elapsed < 15:
                    stage = "Menyiapkan model & index"
                elif elapsed < 90:
                    stage = "Mengambil bukti & menulis jawaban"
                else:
                    stage = "Memverifikasi klaim"
                status.update(
                    label=f"{stage} · {elapsed:.0f} detik",
                    state="running",
                )
                time.sleep(0.5)
            try:
                result = future.result()
            except Exception:
                status.update(label="Pipeline gagal", state="error")
                raise
        elapsed = time.perf_counter() - start
        status.update(label=f"Selesai · {elapsed:.0f} detik", state="complete")
    return result


FALLBACK_LABELS = {
    "timeout": "Waktu proses habis sebelum jawaban selesai.",
    "schema_invalid": "Model tidak menghasilkan format jawaban yang valid.",
    "empty_retrieval": "Tidak ada passage yang bisa dipakai untuk menjawab.",
    "retriever_error": "Retriever gagal dimuat.",
    "verifier_error": "Verifier gagal dimuat.",
    "generator_error": "Generator gagal dimuat.",
    "pipeline_error": "Pipeline gagal saat memproses pertanyaan.",
    "unknown_config": "Config tidak dikenal.",
    "empty_question": "Pertanyaan kosong.",
}


def render_answer(result: dict) -> None:
    answer = result.get("answer") or {}
    fallback = result.get("fallback") or {}
    abstain = bool(answer.get("abstain"))
    block_class = "ri-abstain" if abstain else "ri-success"
    label = "Abstain" if abstain else "Jawaban"
    meta_bits: list[str] = []
    if abstain:
        reason = str(answer.get("abstain_reason") or "not_specified")
        trigger = str(fallback.get("trigger") or "")
        if fallback.get("triggered") and trigger in FALLBACK_LABELS:
            body = esc(FALLBACK_LABELS[trigger])
        else:
            body = esc(ABSTAIN_LABELS.get(reason, reason))
        if reason not in ABSTAIN_LABELS:
            meta_bits.append(reason)
    else:
        body = esc(str(answer.get("answer") or "(empty answer)"))
        conf = answer.get("confidence")
        if conf is not None:
            meta_bits.append(f"confidence {float(conf):.2f}".replace(".", ","))
    meta = " · ".join(meta_bits)
    meta_html = f'<div class="ri-answer-meta">{esc(meta)}</div>' if meta else ""
    st.markdown(
        f'<div class="ri-answer {block_class}">'
        f'<div class="ri-answer-label">{label}</div>'
        f'<div class="ri-answer-text">{body}</div>'
        f"{meta_html}"
        "</div>",
        unsafe_allow_html=True,
    )

    if fallback.get("triggered"):
        st.markdown(
            '<div class="ri-note">Fallback: '
            f"{esc(str(fallback.get('trigger')))} — "
            f"{esc(str(fallback.get('message') or 'no detail'))}</div>",
            unsafe_allow_html=True,
        )
    for warning in result.get("warnings") or []:
        st.markdown(
            f'<div class="ri-note">{esc(str(warning))}</div>',
            unsafe_allow_html=True,
        )


def _result_facts(result: dict, *, demo: bool) -> str:
    answer = result.get("answer") or {}
    fallback = result.get("fallback") or {}
    claims = answer.get("claims") or []
    bits: list[str] = []
    if demo:
        bits.append("contoh instan")
    served_by = str(result.get("served_by") or "")
    if served_by:
        bits.append("via API" if served_by == "api" else "via lokal")
    if fallback.get("triggered"):
        bits.append(f"fallback: {fallback.get('trigger')}")
    else:
        bits.append("schema valid" if result.get("schema_valid") else "schema invalid")
    retrieved = len(result.get("retrieved") or [])
    if retrieved:
        bits.append(f"{retrieved} retrieved")
    if claims:
        bits.append(f"{len(claims)} klaim")
    if result.get("latency_ms") is not None:
        bits.append(_fmt_ms(float(result["latency_ms"])))
    return " · ".join(bits)


def render_assistant_header(config_id: str | None, ts: str) -> None:
    chips = [
        '<span class="ri-chat-online"></span>',
        '<span class="ri-chat-name">Recipe Intelligence</span>',
    ]
    if config_id:
        chips.append(f'<span class="ri-chat-mode">{esc(mode_label(config_id))}</span>')
    if ts:
        chips.append(f'<span class="ri-chat-time">{esc(ts)}</span>')
    st.markdown(f'<div class="ri-chat-head">{"".join(chips)}</div>', unsafe_allow_html=True)


def render_claims(result: dict) -> None:
    claims = (result.get("answer") or {}).get("claims") or []
    if not claims:
        return
    counts: dict[str, int] = {}
    for claim in claims:
        verdict = str(claim.get("verdict") or "unknown").lower()
        counts[verdict] = counts.get(verdict, 0) + 1
    summary = " · ".join(f"{count} {verdict}" for verdict, count in counts.items())
    st.markdown(
        '<div class="ri-inline-head"><span class="ri-section-title">Klaim</span>'
        f'<span class="ri-inline-count">{esc(summary)}</span></div>',
        unsafe_allow_html=True,
    )
    html = ['<div class="ri-claim-list">']
    for claim in claims:
        verdict = str(claim.get("verdict") or "unknown").lower()
        pill = VERDICT_CLASS.get(verdict, "ri-pill-dropped")
        as_of = claim.get("as_of")
        evidence = (claim.get("evidence_for") or []) + (claim.get("evidence_against") or [])
        meta_parts = []
        if as_of is not None:
            meta_parts.append(f"as_of {as_of}")
        if evidence:
            meta_parts.append(f"{len(evidence)} bukti")
        meta = " · ".join(meta_parts)
        meta_html = f'<span class="ri-claim-meta">{esc(meta)}</span>' if meta else ""
        html.append(
            '<div class="ri-claim-line">'
            f'<span class="ri-pill {pill}">{esc(verdict)}</span>'
            f'<span class="ri-claim-text">{esc(str(claim.get("claim") or ""))}</span>'
            f"{meta_html}"
            "</div>"
        )
    html.append("</div>")
    st.markdown("".join(html), unsafe_allow_html=True)


def _evidence_advance(
    msg_id: str, *, delta: int = 0, show_all: bool | None = None
) -> None:
    store = dict(st.session_state.get("evidence_state") or {})
    entry = dict(store.get(msg_id) or {"page": 0, "all": False})
    entry["page"] = max(0, int(entry.get("page") or 0) + delta)
    if show_all is not None:
        entry["all"] = show_all
        if not show_all:
            entry["page"] = 0
    store[msg_id] = entry
    st.session_state["evidence_state"] = store


def _evidence_card(row: dict) -> str:
    year = row.get("year")
    year_html = f'<span class="ri-year">{esc(str(year))}</span>' if year else ""
    score = row.get("score")
    score_html = (
        f'<span class="ri-score">score {float(score):.2f}</span>' if score is not None else ""
    )
    meta_parts = [part for part in (row.get("source"), row.get("section")) if part]
    meta = " · ".join(str(part) for part in meta_parts)
    snippet = str(row.get("passage") or "")
    title = row.get("recipe") or row.get("passage_id") or "Passage"
    return (
        '<div class="ri-evidence">'
        f'<div class="ri-evidence-head">{year_html}{score_html}</div>'
        f'<div class="ri-evidence-title">{esc(str(title))}</div>'
        f'<div class="ri-evidence-meta">{esc(meta)}</div>'
        f'<div class="ri-evidence-snippet">{esc(snippet)}</div>'
        "</div>"
    )


def render_evidence(result: dict, msg_id: str) -> None:
    rows = _evidence_rows(result)
    if not rows:
        return
    total = len(rows)
    store = st.session_state.get("evidence_state") or {}
    entry = store.get(msg_id) or {"page": 0, "all": False}
    show_all = bool(entry.get("all"))
    max_page = max(0, (total - 1) // EVIDENCE_PAGE_SIZE)
    page = min(max(0, int(entry.get("page") or 0)), max_page)
    if show_all:
        shown = rows
        counter = f"semua {total} passage"
    else:
        start = page * EVIDENCE_PAGE_SIZE
        shown = rows[start : start + EVIDENCE_PAGE_SIZE]
        counter = f"{start + 1}–{start + len(shown)} dari {total} passage"
    st.markdown(
        '<div class="ri-inline-head"><span class="ri-section-title">Bukti</span>'
        f'<span class="ri-inline-count">{esc(counter)}</span></div>',
        unsafe_allow_html=True,
    )
    st.markdown(
        '<div class="ri-evidence-grid">' + "".join(_evidence_card(row) for row in shown) + "</div>",
        unsafe_allow_html=True,
    )
    if total <= EVIDENCE_PAGE_SIZE:
        return
    prev_col, next_col, all_col = st.columns([1, 1, 1.6])
    with prev_col:
        st.button(
            "← Sebelumnya",
            key=f"ev-prev-{msg_id}",
            use_container_width=True,
            disabled=show_all or page <= 0,
            on_click=_evidence_advance,
            args=(msg_id,),
            kwargs={"delta": -1},
        )
    with next_col:
        st.button(
            "Berikutnya →",
            key=f"ev-next-{msg_id}",
            use_container_width=True,
            disabled=show_all or page >= max_page,
            on_click=_evidence_advance,
            args=(msg_id,),
            kwargs={"delta": 1},
        )
    with all_col:
        if show_all:
            st.button(
                f"Tampilkan {EVIDENCE_PAGE_SIZE} per halaman",
                key=f"ev-collapse-{msg_id}",
                use_container_width=True,
                on_click=_evidence_advance,
                args=(msg_id,),
                kwargs={"show_all": False},
            )
        else:
            st.button(
                f"Lihat semua ({total})",
                key=f"ev-all-{msg_id}",
                use_container_width=True,
                on_click=_evidence_advance,
                args=(msg_id,),
                kwargs={"show_all": True},
            )


def _trace_item(event: dict) -> str:
    etype = str(event.get("event") or "")
    step = event.get("step")
    if etype == "tool":
        ok = bool(event.get("ok"))
        color = "#3F7A4E" if ok else "#B4452F"
        status = "ok" if ok else "failed"
        text = f"Tool <b>{esc(str(event.get('tool') or 'tool'))}</b> · {status}"
        meta_bits = []
        if event.get("latency_ms") is not None:
            meta_bits.append(_fmt_ms(float(event["latency_ms"])))
        if event.get("tokens") is not None:
            meta_bits.append(f"{int(event['tokens'])} tokens")
        meta = " · ".join(meta_bits)
    elif etype == "model":
        color = "#E8763A"
        text = f"Model reasoning · step {esc(str(step))}"
        meta = f"{int(event.get('tokens') or 0)} tokens"
    elif etype == "directive":
        color = "#8FA98C"
        directive = event.get("directive") or {}
        if directive.get("rejected"):
            text = f"Directive rejected · {esc(str(directive.get('rejected')))}"
            meta = esc(str(directive.get("reason") or ""))
        elif directive.get("fallback"):
            text = f"Fallback · {esc(str(directive.get('fallback')))}"
            meta = esc(str(directive.get("reason") or ""))
        else:
            text = "Directive"
            meta = ""
    elif etype == "final":
        color = "#3F7A4E"
        text = f"Final · {esc(str(event.get('reason') or 'done'))}"
        meta = f"{int(event.get('tokens') or 0)} tokens"
    else:
        color = "#6E6A5E"
        text = esc(etype or "event")
        meta = ""
    meta_html = f'<div class="ri-trace-meta">{meta}</div>' if meta else ""
    return (
        "<li>"
        f'<span class="ri-dot" style="background:{color}"></span>'
        f'<div class="ri-trace-text">{text}</div>'
        f"{meta_html}"
        "</li>"
    )


def render_trace(result: dict) -> None:
    agent = result.get("agent") or {}
    trace = agent.get("trace") or []
    if not agent and not trace:
        return
    steps = agent.get("steps", "—")
    tool_calls = agent.get("tool_calls", "—")
    with st.expander(f"Trace agent · {steps} langkah · {tool_calls} tool call"):
        summary = [
            ("Langkah", steps),
            ("Tool calls", tool_calls),
            ("Tokens", f"{agent.get('tokens', '—')} / {agent.get('token_budget', '—')}"),
            ("Unsafe", "yes" if agent.get("unsafe_tool_call") else "no"),
        ]
        st.markdown(
            '<div class="ri-chiprow">'
            + "".join(
                '<span class="ri-chip" style="background:#F8F3E8;border-color:#E4DCC9;color:#22331F">'
                f"{esc(str(label))}: <b>{esc(str(value))}</b></span>"
                for label, value in summary
            )
            + "</div>",
            unsafe_allow_html=True,
        )
        if trace:
            st.markdown(
                '<ul class="ri-timeline">'
                + "".join(_trace_item(event) for event in trace)
                + "</ul>",
                unsafe_allow_html=True,
            )


def render_results(
    result: dict,
    *,
    msg_id: str,
    config_id: str | None = None,
    ts: str = "",
    demo: bool = False,
) -> None:
    render_assistant_header(config_id, ts)
    facts = _result_facts(result, demo=demo)
    if facts:
        st.markdown(
            f'<div class="ri-msg-meta">{esc(facts)}</div>',
            unsafe_allow_html=True,
        )
    render_answer(result)
    render_claims(result)
    render_evidence(result, msg_id)
    render_trace(result)
    with st.expander("Raw response"):
        st.code(json.dumps(result, indent=2, ensure_ascii=False), language="json")


def render_user_message(message: dict) -> None:
    st.markdown(
        '<div class="ri-user-label">Kamu</div>'
        '<div class="ri-user-row">'
        f'<div class="ri-user-bubble">{esc(str(message.get("content") or ""))}</div>'
        "</div>",
        unsafe_allow_html=True,
    )
    meta = [mode_label(message.get("config_id"))]
    if message.get("ts"):
        meta.append(str(message["ts"]))
    if message.get("as_of") is not None:
        meta.append(f"as_of {message['as_of']}")
    st.markdown(
        f'<div class="ri-user-meta">{esc(" · ".join(meta))}</div>',
        unsafe_allow_html=True,
    )


def render_assistant_message(message: dict) -> None:
    with st.chat_message("assistant", avatar="🧑‍🍳"):
        if message.get("error"):
            st.error(f"Pipeline gagal: {message['error']}")
            return
        render_results(
            message["result"],
            msg_id=str(message.get("id") or _new_id()),
            config_id=message.get("config_id"),
            ts=str(message.get("ts") or ""),
            demo=bool(message.get("demo")),
        )


def _benchmark_rows_html(benchmark: list[dict], config_id: str) -> str:
    active_b6 = config_id in {"b6", "b6_redteam", "b6_agent_off"}
    active_b5 = config_id in {"b5", "b5_final"}
    rows = []
    for row in benchmark:
        row_id = str(row.get("id") or "")
        active = (
            (row_id in {"b6", "b6_redteam"} and active_b6)
            or (row_id == "b5" and active_b5)
            or row_id == config_id
        )
        cls = "ri-bench-row is-active" if active else "ri-bench-row"
        source_cls = "is-local" if row.get("source") == "local" else "is-report"
        schema = f"{row.get('schema_valid')}/{row.get('n')}"
        rows.append(
            f'<tr class="{cls}">'
            f'<td><span class="ri-bench-name">{esc(str(row.get("label")))}</span>'
            f'<span class="ri-bench-sub">{esc(str(row.get("name")))}</span></td>'
            f'<td>{esc(str(row.get("retrieval")))}</td>'
            f'<td>{esc(str(row.get("verification")))}</td>'
            f'<td>{esc(str(row.get("agent")))}</td>'
            f'<td class="ri-num">{esc(schema)}</td>'
            f'<td class="ri-num">{esc(str(row.get("abstain")))}</td>'
            f'<td class="ri-num">{esc(str(row.get("answered")))}</td>'
            f'<td><span class="ri-source {source_cls}">{esc(str(row.get("source_label")))}</span></td>'
            "</tr>"
        )
    return (
        '<div class="ri-table-wrap"><table class="ri-bench-table">'
        "<thead><tr><th>Config</th><th>Retrieval</th><th>Verifier</th><th>Agent</th>"
        '<th class="ri-num">Schema</th><th class="ri-num">Abstain</th>'
        '<th class="ri-num">Menjawab</th><th>Provenance</th></tr></thead>'
        "<tbody>" + "".join(rows) + "</tbody></table></div>"
    )


def render_benchmark_tab(
    config_id: str,
    benchmark: list[dict],
    note: str = BENCHMARK_NOTE,
    provenance: str = BENCHMARK_PROVENANCE,
) -> None:
    st.markdown(
        '<div class="ri-bench-head">'
        '<div class="ri-eyebrow"><span class="ri-dotline"></span>Configs & benchmark</div>'
        "<h2>B0-B6 di test-50, apa adanya.</h2>"
        "<p>Tabel ini membandingkan komponen pipeline, bukan menobatkan pemenang. "
        "Angka schema, abstain, dan menjawab berasal dari report resmi B0-B5 dan "
        "run lokal B6 test-50 seed 1.</p></div>",
        unsafe_allow_html=True,
    )
    st.markdown(
        '<div class="ri-note ri-warn"><b>Menjawab ≠ benar.</b> '
        f"{esc(note)}</div>",
        unsafe_allow_html=True,
    )
    st.markdown(_benchmark_rows_html(benchmark, config_id), unsafe_allow_html=True)
    st.markdown(
        f'<div class="ri-bench-provenance">{esc(provenance)}</div>',
        unsafe_allow_html=True,
    )

    st.markdown(
        '<div class="ri-inline-head"><span class="ri-section-title">Mode utama</span>'
        '<span class="ri-inline-count">dipilih dari sidebar</span></div>',
        unsafe_allow_html=True,
    )
    cards = []
    for option in MODE_OPTIONS:
        active = config_id == option["id"] or (
            option["id"] == "b6_redteam" and config_id in {"b6", "b6_redteam"}
        )
        cls = "ri-mode-card is-active" if active else "ri-mode-card"
        cards.append(
            f'<div class="{cls}">'
            f'<div class="ri-mode-name">{esc(option["label"])}</div>'
            f'<p>{esc(option["desc"])}</p>'
            "</div>"
        )
    st.markdown('<div class="ri-mode-grid">' + "".join(cards) + "</div>", unsafe_allow_html=True)
    st.caption(
        "B0-B4 dan konfigurasi pembanding hanya ada di Advanced pada sidebar. "
        "Mode ini mengubah pipeline yang benar-benar dipanggil, bukan sekadar label."
    )

    st.markdown(
        '<div class="ri-inline-head"><span class="ri-section-title">B6 detail test-50</span>'
        '<span class="ri-inline-count">run lokal · seed 1</span></div>',
        unsafe_allow_html=True,
    )
    st.markdown(
        '<div class="ri-chiprow">'
        + "".join(
            '<span class="ri-chip" style="background:#F8F3E8;border-color:#E4DCC9;color:#22331F">'
            f"{esc(label)}: <b>{esc(value)}</b></span>"
            for label, value in B6_DETAIL
        )
        + "</div>",
        unsafe_allow_html=True,
    )
    st.markdown(
        '<div class="ri-note">Latency B6 p50 ~110 dtk dan p95 ~320 dtk. Ekor '
        "multi-hop mencapai ~680 dtk, di atas timeout UI 360 dtk dan batas API "
        "600 dtk. Satu query (`q041`) tetap `format_error`.</div>",
        unsafe_allow_html=True,
    )


def _load_earlier() -> None:
    st.session_state["messages_visible"] = (
        int(st.session_state.get("messages_visible") or HISTORY_PAGE_SIZE)
        + HISTORY_PAGE_SIZE
    )


def _history_window(messages: list[dict], visible: int | None) -> int:
    """Start index for the newest page, kept on a user-message boundary."""

    window = max(HISTORY_PAGE_SIZE, int(visible or 0))
    start = max(0, len(messages) - window)
    if start > 0 and messages[start].get("role") == "assistant":
        start -= 1
    return start


def render_chat_body(
    service: ServingService,
    *,
    config_id: str,
    use_as_of: bool,
    as_of: int,
    prefer_api: bool = False,
) -> None:
    messages = st.session_state.setdefault("messages", [])
    for message in messages:
        message.setdefault("id", _new_id())
        message.setdefault("ts", _now_ts())

    visible = int(st.session_state.get("messages_visible") or HISTORY_PAGE_SIZE)
    start = _history_window(messages, visible)
    pending = bool(messages and messages[-1]["role"] == "user")

    with st.container(key="chat_thread"):
        if start > 0:
            st.button(
                f"Muat {min(HISTORY_PAGE_SIZE, start)} pesan sebelumnya",
                key="load-earlier",
                use_container_width=True,
                on_click=_load_earlier,
            )

        for message in messages[start:]:
            if message["role"] == "user":
                render_user_message(message)
            else:
                render_assistant_message(message)

        if not messages:
            render_empty_state(config_id, as_of if use_as_of else None)

    prompt = st.chat_input(
        "Tanya arsip resep...",
        key="chat_input",
        disabled=pending,
    )
    if prompt and not pending:
        _queue_question(
            prompt,
            config_id=config_id,
            as_of=as_of if use_as_of else None,
        )

    if not pending:
        return
    message = messages[-1]
    question = str(message.get("content") or "")
    error: str | None = None
    result: dict | None = None
    with st.chat_message("assistant", avatar="🧑‍🍳"):
        try:
            result = ask_with_progress(
                service,
                question,
                config_id=str(message.get("config_id") or config_id),
                as_of=message.get("as_of"),
                prefer_api=prefer_api,
            )
        except Exception as exc:  # pragma: no cover - UI error boundary
            error = str(exc)
            st.error(f"Pipeline gagal: {exc}")
    if result is not None:
        messages.append(
            {
                "id": _new_id(),
                "role": "assistant",
                "result": result,
                "config_id": message.get("config_id") or config_id,
                "as_of": message.get("as_of"),
                "question": question,
                "ts": _now_ts(),
            }
        )
        st.rerun()
    elif error is not None:
        messages.append(
            {
                "id": _new_id(),
                "role": "assistant",
                "error": error,
                "config_id": message.get("config_id") or config_id,
                "as_of": message.get("as_of"),
                "question": question,
                "ts": _now_ts(),
            }
        )
        st.rerun()


def render_chat() -> None:
    service = get_service()
    configs, benchmark, benchmark_note, benchmark_provenance, api_online = (
        _configs_and_benchmark()
    )
    if not configs:
        st.error("No serving configs are available.")
        return

    config_id, use_as_of, as_of = render_sidebar(configs)
    render_appbar(config_id)
    if not api_online:
        st.markdown(
            '<div class="ri-api-banner">'
            "<b>API tidak terdeteksi.</b> Metadata config dan benchmark memakai "
            "salinan lokal; pertanyaan tetap diproses oleh service Streamlit. "
            f"Jalankan <code>uvicorn app.api:app</code> di {esc(API_BASE)} untuk "
            "mengaktifkan banner hijau."
            "</div>",
            unsafe_allow_html=True,
        )

    chat_tab, bench_tab = st.tabs(["Chat", "Configs & Benchmark"])
    with chat_tab:
        render_chat_body(
            service,
            config_id=config_id,
            use_as_of=use_as_of,
            as_of=as_of,
            prefer_api=api_online,
        )
    with bench_tab:
        render_benchmark_tab(
            config_id,
            benchmark,
            note=benchmark_note,
            provenance=benchmark_provenance,
        )


def main() -> None:
    st.set_page_config(
        page_title="Recipe Intelligence",
        page_icon="🍲",
        layout="wide",
        initial_sidebar_state="expanded",
    )
    st.markdown(CSS, unsafe_allow_html=True)
    _init_state()

    if st.session_state["view"] == "landing":
        render_landing()
        return

    render_chat()


if __name__ == "__main__":
    main()

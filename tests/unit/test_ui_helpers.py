"""Unit tests for pure UI helpers (no Streamlit session required)."""

from __future__ import annotations

from types import SimpleNamespace

import app.ui as ui
from app.ui import HISTORY_PAGE_SIZE, _ask_via_api, _build_filters, _history_window


def _conversation(turns: int) -> list[dict]:
    messages: list[dict] = []
    for index in range(turns):
        messages.append({"role": "user", "content": f"q{index}"})
        messages.append({"role": "assistant", "content": f"a{index}"})
    return messages


def test_history_window_keeps_user_boundary() -> None:
    messages = _conversation(30)
    start = _history_window(messages, HISTORY_PAGE_SIZE)

    assert start == len(messages) - HISTORY_PAGE_SIZE
    assert messages[start]["role"] == "user"


def test_history_window_backs_up_over_pending_user() -> None:
    messages = _conversation(22) + [{"role": "user", "content": "pending"}]
    start = _history_window(messages, HISTORY_PAGE_SIZE)

    assert len(messages) - start == HISTORY_PAGE_SIZE + 1
    assert messages[start]["role"] == "user"


def test_history_window_shows_everything_when_short() -> None:
    messages = _conversation(5)

    assert _history_window(messages, HISTORY_PAGE_SIZE) == 0
    assert _history_window(messages, 40) == 0


def test_build_filters_pins_year_when_set() -> None:
    assert _build_filters(1887) == {"year_min": 1887, "year_max": 1887}


def test_build_filters_is_none_without_year() -> None:
    assert _build_filters(None) is None


def _fake_httpx(monkeypatch) -> dict:
    captured: dict = {}

    def post(url: str, *, json: dict, timeout) -> SimpleNamespace:
        captured["url"] = url
        captured["json"] = json
        return SimpleNamespace(
            raise_for_status=lambda: None,
            json=lambda: {"answer": {"answer": "ok"}},
        )

    monkeypatch.setattr(
        ui,
        "httpx",
        SimpleNamespace(post=post, Timeout=lambda **_: None),
    )
    return captured


def test_ask_via_api_sends_filters(monkeypatch) -> None:
    captured = _fake_httpx(monkeypatch)

    result = _ask_via_api(
        "q028",
        config_id="b6_redteam",
        as_of=1887,
        timeout_s=360.0,
        filters={"year_min": 1887, "year_max": 1887},
    )

    assert result == {"answer": {"answer": "ok"}}
    assert captured["url"].endswith("/ask")
    assert captured["json"]["filters"] == {"year_min": 1887, "year_max": 1887}
    assert captured["json"]["as_of"] == 1887


def test_ask_via_api_omits_filters_when_absent(monkeypatch) -> None:
    captured = _fake_httpx(monkeypatch)

    _ask_via_api("q008", config_id="b6_redteam", as_of=None, timeout_s=360.0)

    assert "filters" not in captured["json"]

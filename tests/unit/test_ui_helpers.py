"""Unit tests for pure UI helpers (no Streamlit session required)."""

from __future__ import annotations

from app.ui import HISTORY_PAGE_SIZE, _history_window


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

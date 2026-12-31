"""Tests with a fake model, so they are free and need no token.

Run:  uv run pytest
"""

import httpx
import pytest
from fastapi.testclient import TestClient

import answer
from main import app

client = TestClient(app)
GOOD = '{"found": true, "answer": "12 euros", "sources": ["shipping.md"]}'


@pytest.fixture
def fake_model(monkeypatch):
    """Give it the replies the model should send, in order. Returns the calls made."""
    def setup(*replies):
        calls, queue = [], list(replies)

        def call_model(messages):
            calls.append(messages)
            reply = queue.pop(0)
            if isinstance(reply, Exception):
                raise reply
            return reply

        monkeypatch.setattr(answer, "HF_TOKEN", "fake")
        monkeypatch.setattr(answer, "call_model", call_model)
        return calls
    return setup


def ask(question="How much does express shipping cost?"):
    return client.post("/ask", json={"question": question})


def test_answer_with_source(fake_model):
    fake_model(f"```json\n{GOOD}\n```")
    assert ask().json() == {"found": True, "answer": "12 euros", "sources": ["shipping.md"]}


def test_bad_json_is_retried(fake_model):
    calls = fake_model("It costs 12 euros.", GOOD)
    assert ask().json()["answer"] == "12 euros"
    assert len(calls) == 2


def test_invented_source_is_rejected(fake_model):
    fake_model(GOOD.replace("shipping.md", "invented.md"), GOOD)
    assert ask().json()["sources"] == ["shipping.md"]


def test_gives_up_after_two_bad_replies(fake_model):
    fake_model("bad", "still bad")
    assert ask().status_code == 502


def test_network_error_is_502(fake_model):
    fake_model(httpx.ConnectError("no network"))
    assert ask().status_code == 502


def test_no_match_skips_the_model(fake_model):
    calls = fake_model()
    assert ask("Who won the world cup?").json()["found"] is False
    assert calls == []


def test_empty_question_is_422():
    assert ask("").status_code == 422

"""Tests for the HTTP layer. These are what CI runs on every pull request."""
import pytest
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app, raise_server_exceptions=False)


def test_health_reports_what_is_loaded():
    body = client.get("/api/health").json()
    assert body["ok"] is True
    assert body["documents"] > 0
    assert body["chunks"] > 0
    assert body["mode"] in {"demo", "model"}


def test_ask_returns_an_answer_and_its_sources():
    body = client.post("/api/ask", json={"question": "how should I name my branch?"}).json()
    assert body["answer"]
    assert "git-workflow.md" in body["sources"]


def test_ask_rejects_an_empty_question():
    assert client.post("/api/ask", json={"question": "   "}).status_code == 400


def test_ask_rejects_a_very_long_question():
    assert client.post("/api/ask", json={"question": "a" * 600}).status_code == 413


def test_ask_rejects_a_body_that_is_not_json():
    assert client.post("/api/ask", content="not json").status_code == 422


def test_off_topic_question_is_refused_not_invented():
    body = client.post("/api/ask", json={"question": "what is the capital of France?"}).json()
    assert body["sources"] == []
    assert "could not find" in body["answer"].lower()


def test_search_shows_the_chunks_without_calling_a_model():
    body = client.get("/api/search", params={"q": "merge conflict"}).json()
    assert body["results"]
    assert body["results"][0]["source"] == "git-workflow.md"


def test_search_with_no_query_is_empty_not_an_error():
    assert client.get("/api/search").json()["results"] == []


def test_reindex_rebuilds():
    body = client.post("/api/reindex").json()
    assert body["ok"] is True and body["documents"] > 0

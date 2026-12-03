"""The agent starts before Agent Management attaches its LLM provider and MCP server.

AGENTS.md creates the agent first, with nothing bound, so its first deploy runs without
LLM_PROVIDER_URL or PRODUCTS_MCP_URL. It must start, and a chat must say what isn't connected yet.
Run from the agent folder with: python -m pytest tests
"""

from __future__ import annotations

import importlib
import os
import sys

import pytest
from fastapi.testclient import TestClient

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config import Config  # noqa: E402

BOUND = {
    "PRODUCTS_MCP_URL",
    "MCP_API_KEY",
    "PRODUCTS_MCP_API_KEY",
    "LLM_PROVIDER_URL",
    "LLM_PROVIDER_KEY",
    "LLM_PROVIDER_API_KEY",
    "LLM_PROVIDER_PROVIDER",
    "LLM_PROVIDER",
    "USE_LLM_PROVIDER",
}


@pytest.fixture()
def unbound(monkeypatch):
    for name in BOUND:
        monkeypatch.delenv(name, raising=False)
    return monkeypatch


def _chat(monkeypatch) -> tuple[int, str]:
    sys.modules.pop("main", None)
    main = importlib.import_module("main")
    with TestClient(main.app) as client:
        res = client.post("/chat", json={"message": "Is the Trailblazer jacket in stock in size M?"})
    return res.status_code, res.json()["detail"]


def test_it_starts_with_nothing_bound(unbound):
    cfg = Config.from_env()
    assert (cfg.llm_provider_url, cfg.llm_provider_key, cfg.products_mcp_url) == (None, "", None)


def test_a_chat_says_the_llm_provider_is_not_connected_yet(unbound):
    assert _chat(unbound) == (503, "LLM provider not connected yet")


def test_with_the_provider_only_a_chat_says_the_catalog_is_not_connected_yet(unbound):
    unbound.setenv("LLM_PROVIDER_URL", "http://127.0.0.1:1/llm")
    unbound.setenv("LLM_PROVIDER_API_KEY", "gateway-test-key")
    assert _chat(unbound) == (503, "product catalog not connected yet")


def test_an_invalid_provider_url_is_still_refused(unbound):
    unbound.setenv("LLM_PROVIDER_URL", "not a url")
    unbound.setenv("LLM_PROVIDER_API_KEY", "gateway-test-key")
    with pytest.raises(RuntimeError, match="LLM_PROVIDER_URL must be an HTTP"):
        Config.from_env()


def test_a_provider_url_without_its_key_is_refused(unbound):
    unbound.setenv("LLM_PROVIDER_URL", "http://127.0.0.1:1/llm")
    with pytest.raises(RuntimeError, match="Missing required env var: LLM_PROVIDER_KEY or LLM_PROVIDER_API_KEY"):
        Config.from_env()

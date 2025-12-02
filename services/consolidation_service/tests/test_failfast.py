"""Fail-fast behavior tests for Consolidation service secrets/config."""

import importlib

import pytest


@pytest.mark.parametrize("provider", ["openai", "anthropic"])
def test_fail_fast_missing_llm_key(monkeypatch, provider):
    """Consolidation should raise when LLM key is missing in strict mode."""

    monkeypatch.setenv("CONSOLIDATION_FAIL_ON_MISSING_LLM_KEY", "true")
    monkeypatch.setenv("CONSOLIDATION_LLM__PROVIDER", provider)
    monkeypatch.delenv("CONSOLIDATION_LLM__API_KEY", raising=False)

    import services.consolidation_service.main as main

    with pytest.raises(RuntimeError):
        importlib.reload(main)

    # Reset to a safe, non-strict template provider for downstream imports
    monkeypatch.setenv("CONSOLIDATION_FAIL_ON_MISSING_LLM_KEY", "false")
    monkeypatch.setenv("CONSOLIDATION_LLM__PROVIDER", "template")
    importlib.reload(main)


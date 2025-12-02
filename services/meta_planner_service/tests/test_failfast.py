"""Fail-fast behavior tests for Meta-Planner secrets/config."""

import importlib
import os

import pytest


@pytest.mark.parametrize(
    "provider",
    ["openai", "anthropic"],
)
def test_fail_fast_missing_llm_key(monkeypatch, provider):
    """Meta-Planner should raise when LLM key is missing and strict flag enabled."""

    # Ensure strict mode and provider require a key
    monkeypatch.setenv("META_PLANNER_FAIL_ON_MISSING_LLM_KEY", "true")
    monkeypatch.setenv("META_PLANNER_LLM__PROVIDER", provider)
    monkeypatch.delenv("META_PLANNER_LLM__API_KEY", raising=False)

    import services.meta_planner_service.main as main

    with pytest.raises(RuntimeError):
        importlib.reload(main)

    # Reset to a non-strict, template-friendly state for later imports
    monkeypatch.setenv("META_PLANNER_FAIL_ON_MISSING_LLM_KEY", "false")
    monkeypatch.setenv("META_PLANNER_LLM__PROVIDER", "template")
    importlib.reload(main)


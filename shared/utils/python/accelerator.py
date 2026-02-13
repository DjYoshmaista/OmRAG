"""
Helpers for resolving accelerator devices across services.
"""

from __future__ import annotations

import logging
import os
from typing import Optional


TRUTHY = {"1", "true", "yes", "y", "on"}


def _is_truthy(value: Optional[str]) -> bool:
    if not value:
        return False
    return value.strip().lower() in TRUTHY


def _warn(logger: Optional[logging.Logger], message: str, exc: Optional[Exception] = None) -> None:
    if logger is None:
        return
    if exc is None:
        logger.warning(message)
        return
    try:
        logger.warning(message, error=str(exc))
    except TypeError:
        logger.warning("%s (%s)", message, exc)


def _resolve_cuda(logger: Optional[logging.Logger]) -> str:
    try:
        import torch

        if torch.cuda.is_available():
            return "cuda"
    except Exception as exc:
        _warn(logger, "CUDA requested but torch.cuda is unavailable", exc)
        return "cpu"

    _warn(logger, "CUDA requested but not available; falling back to CPU")
    return "cpu"


def _resolve_mps(logger: Optional[logging.Logger]) -> str:
    try:
        import torch

        if getattr(torch.backends, "mps", None) and torch.backends.mps.is_available():
            return "mps"
    except Exception as exc:
        _warn(logger, "MPS requested but torch.backends.mps is unavailable", exc)
        return "cpu"

    _warn(logger, "MPS requested but not available; falling back to CPU")
    return "cpu"


def _resolve_xpu(logger: Optional[logging.Logger]) -> str:
    try:
        import torch

        if getattr(torch, "xpu", None) and torch.xpu.is_available():
            return "xpu"
    except Exception as exc:
        _warn(logger, "Intel XPU requested but torch.xpu is unavailable", exc)
        return "cpu"

    _warn(logger, "Intel XPU requested but not available; falling back to CPU")
    return "cpu"


def _resolve_auto(prefer_intel: bool, logger: Optional[logging.Logger]) -> str:
    if prefer_intel:
        device = _resolve_xpu(logger)
        if device != "cpu":
            return device
        device = _resolve_cuda(logger)
        if device != "cpu":
            return device
        device = _resolve_mps(logger)
        if device != "cpu":
            return device
        return "cpu"

    device = _resolve_cuda(logger)
    if device != "cpu":
        return device
    device = _resolve_xpu(logger)
    if device != "cpu":
        return device
    device = _resolve_mps(logger)
    if device != "cpu":
        return device
    return "cpu"


def resolve_device(requested: Optional[str], logger: Optional[logging.Logger] = None) -> str:
    """
    Resolve the effective device based on config + environment overrides.

    Environment overrides (highest priority):
    - OMRAG_ACCELERATOR
    - OMRAG_DEVICE
    - OMRAG_INTEL_GPU=1 (implies xpu)
    """
    env_device = (os.getenv("OMRAG_ACCELERATOR") or "").strip()
    if not env_device:
        env_device = (os.getenv("OMRAG_DEVICE") or "").strip()
    if not env_device and _is_truthy(os.getenv("OMRAG_INTEL_GPU")):
        env_device = "xpu"

    device = (env_device or requested or "cpu").strip().lower()

    if not device:
        device = (requested or "cpu").strip().lower()

    if device in {"auto", "gpu"}:
        prefer_intel = _is_truthy(os.getenv("OMRAG_INTEL_GPU")) or env_device == "xpu"
        return _resolve_auto(prefer_intel, logger)

    if device in {"xpu", "intel"}:
        return _resolve_xpu(logger)

    if device == "cuda":
        return _resolve_cuda(logger)

    if device == "mps":
        return _resolve_mps(logger)

    return device

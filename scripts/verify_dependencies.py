#!/usr/bin/env python3
"""
Dependency Verification Script for Omega-RAG

Checks that all required dependencies are installed and working correctly.
Run with: python scripts/verify_dependencies.py
"""

import sys
import os
import importlib
from typing import List, Tuple, Dict
from dataclasses import dataclass


@dataclass
class DependencyCheck:
    """Represents a dependency check result."""
    name: str
    installed: bool
    version: str = ""
    error: str = ""


def check_python_version() -> bool:
    """Check Python version is 3.11+."""
    version = sys.version_info
    if version < (3, 11):
        print(f"❌ Python {version.major}.{version.minor} detected")
        print(f"   Python 3.11+ required")
        return False
    print(f"✅ Python {version.major}.{version.minor}.{version.micro}")
    return True


def check_package(package_name: str, import_name: str = None, show_progress: bool = False, current: int = 0, total: int = 0) -> DependencyCheck:
    """Check if a package is installed."""
    if import_name is None:
        import_name = package_name

    if show_progress:
        print(f"\r🔍 Checking package {current}/{total}: {package_name:30}", end='', flush=True)

    try:
        module = importlib.import_module(import_name)
        version = getattr(module, '__version__', 'unknown')
        return DependencyCheck(package_name, True, version)
    except ImportError as e:
        return DependencyCheck(package_name, False, error=str(e))


def check_core_dependencies() -> List[DependencyCheck]:
    """Check core production dependencies."""
    packages = [
        ('aiohttp', 'aiohttp'),
        ('httpx', 'httpx'),
        ('fastapi', 'fastapi'),
        ('pydantic', 'pydantic'),
        ('redis', 'redis'),
        ('pymilvus', 'pymilvus'),
        ('protobuf', 'google.protobuf'),
        ('grpcio', 'grpc'),
        ('structlog', 'structlog'),
        ('prometheus-client', 'prometheus_client'),
        ('PyJWT', 'jwt'),
        ('bcrypt', 'bcrypt'),
        ('celery', 'celery'),
        ('numpy', 'numpy'),
    ]

    results = []
    total = len(packages)
    for i, (pkg, import_name) in enumerate(packages, 1):
        result = check_package(pkg, import_name, show_progress=True, current=i, total=total)
        results.append(result)
    print()  # Clear progress line
    return results


def check_ml_dependencies() -> List[DependencyCheck]:
    """Check ML/AI dependencies."""
    packages = [
        ('torch', 'torch'),
        ('transformers', 'transformers'),
        ('sentence-transformers', 'sentence_transformers'),
        ('onnx', 'onnx'),
        ('onnxruntime', 'onnxruntime'),
        ('stable-baselines3', 'stable_baselines3'),
        ('scikit-learn', 'sklearn'),
        ('openai', 'openai'),
        ('anthropic', 'anthropic'),
    ]

    accel = (os.getenv("OMRAG_ACCELERATOR") or os.getenv("OMRAG_DEVICE") or "").strip().lower()
    intel_flag = os.getenv("OMRAG_INTEL_GPU", "").strip().lower() in {"1", "true", "yes", "y", "on"}
    if accel == "xpu" or accel == "intel" or intel_flag:
        packages.extend([
            ("intel-extension-for-pytorch", "intel_extension_for_pytorch"),
            ("oneccl_bindings_for_pytorch", "oneccl_bindings_for_pytorch"),
        ])

    results = []
    total = len(packages)
    for i, (pkg, import_name) in enumerate(packages, 1):
        result = check_package(pkg, import_name, show_progress=True, current=i, total=total)
        results.append(result)
    print()  # Clear progress line
    return results


def check_test_dependencies() -> List[DependencyCheck]:
    """Check testing dependencies."""
    packages = [
        ('pytest', 'pytest'),
        ('pytest-asyncio', 'pytest_asyncio'),
        ('pytest-cov', 'pytest_cov'),
        ('pytest-aiohttp', 'pytest_aiohttp'),
    ]

    results = []
    total = len(packages)
    for i, (pkg, import_name) in enumerate(packages, 1):
        result = check_package(pkg, import_name, show_progress=True, current=i, total=total)
        results.append(result)
    print()  # Clear progress line
    return results


def check_dev_dependencies() -> List[DependencyCheck]:
    """Check development dependencies."""
    packages = [
        ('black', 'black'),
        ('flake8', 'flake8'),
        ('mypy', 'mypy'),
        ('pylint', 'pylint'),
        ('bandit', 'bandit'),
    ]

    results = []
    total = len(packages)
    for i, (pkg, import_name) in enumerate(packages, 1):
        result = check_package(pkg, import_name, show_progress=True, current=i, total=total)
        results.append(result)
    print()  # Clear progress line
    return results


def print_results(category: str, results: List[DependencyCheck]) -> Tuple[int, int]:
    """Print check results for a category."""
    print(f"\n{'='*60}")
    print(f"{category}")
    print(f"{'='*60}")

    installed = 0
    missing = 0

    for result in results:
        if result.installed:
            print(f"✅ {result.name:30} {result.version}")
            installed += 1
        else:
            print(f"❌ {result.name:30} NOT INSTALLED")
            missing += 1

    print(f"\nSummary: {installed}/{len(results)} installed")
    return installed, missing


def check_torch_features():
    """Check PyTorch-specific features."""
    try:
        import torch
        print(f"\n{'='*60}")
        print("PyTorch Features")
        print(f"{'='*60}")
        print(f"✅ PyTorch version: {torch.__version__}")
        print(f"   CUDA available: {torch.cuda.is_available()}")
        if getattr(torch, "xpu", None):
            print(f"   XPU available: {torch.xpu.is_available()}")
        if torch.cuda.is_available():
            print(f"   CUDA version: {torch.version.cuda}")
            print(f"   GPU count: {torch.cuda.device_count()}")
            for i in range(torch.cuda.device_count()):
                print(f"   GPU {i}: {torch.cuda.get_device_name(i)}")
        else:
            print(f"   Using CPU only")
        return True
    except ImportError:
        return False


def generate_report() -> Dict[str, int]:
    """Generate complete dependency report."""
    print("="*60)
    print("OMEGA-RAG DEPENDENCY VERIFICATION")
    print("="*60)

    # Check Python version
    if not check_python_version():
        sys.exit(1)

    # Check dependencies by category
    results = {}

    # Core dependencies (required)
    print(f"\n{'='*60}")
    print("Checking Core Dependencies (Required)...")
    print(f"{'='*60}")
    core_results = check_core_dependencies()
    core_installed, core_missing = print_results(
        "Core Dependencies (Required)",
        core_results
    )
    results['core'] = {'installed': core_installed, 'missing': core_missing}

    # ML dependencies (optional)
    print(f"\n{'='*60}")
    print("Checking ML Dependencies (Optional)...")
    print(f"{'='*60}")
    ml_results = check_ml_dependencies()
    ml_installed, ml_missing = print_results(
        "ML Dependencies (Optional)",
        ml_results
    )
    results['ml'] = {'installed': ml_installed, 'missing': ml_missing}

    # Check PyTorch features
    if ml_installed > 0:
        check_torch_features()

    # Test dependencies (optional)
    print(f"\n{'='*60}")
    print("Checking Test Dependencies (Optional)...")
    print(f"{'='*60}")
    test_results = check_test_dependencies()
    test_installed, test_missing = print_results(
        "Test Dependencies (Optional)",
        test_results
    )
    results['test'] = {'installed': test_installed, 'missing': test_missing}

    # Dev dependencies (optional)
    print(f"\n{'='*60}")
    print("Checking Development Dependencies (Optional)...")
    print(f"{'='*60}")
    dev_results = check_dev_dependencies()
    dev_installed, dev_missing = print_results(
        "Development Dependencies (Optional)",
        dev_results
    )
    results['dev'] = {'installed': dev_installed, 'missing': dev_missing}

    return results


def print_summary(results: Dict[str, int]):
    """Print overall summary."""
    print(f"\n{'='*60}")
    print("OVERALL SUMMARY")
    print(f"{'='*60}")

    total_installed = sum(r['installed'] for r in results.values())
    total_missing = sum(r['missing'] for r in results.values())
    total = total_installed + total_missing

    print(f"Total packages checked: {total}")
    print(f"Installed: {total_installed}")
    print(f"Missing: {total_missing}")
    print(f"Coverage: {total_installed/total*100:.1f}%")

    # Core dependencies check
    if results['core']['missing'] > 0:
        print(f"\n❌ CRITICAL: {results['core']['missing']} core dependencies missing!")
        print(f"   Install with: pip install -r requirements.txt")
        return False
    else:
        print(f"\n✅ All core dependencies installed!")

    # Recommendations
    if results['ml']['missing'] > 0:
        print(f"\n💡 {results['ml']['missing']} ML dependencies missing")
        print(f"   For full ML features: pip install -r requirements-ml.txt")

    if results['test']['missing'] > 0:
        print(f"\n💡 {results['test']['missing']} test dependencies missing")
        print(f"   For testing: pip install -r requirements-test.txt")

    if results['dev']['missing'] > 0:
        print(f"\n💡 {results['dev']['missing']} dev dependencies missing")
        print(f"   For development: pip install -r requirements-dev.txt")

    return True


def main():
    """Main entry point."""
    try:
        results = generate_report()
        success = print_summary(results)

        print(f"\n{'='*60}")
        if success:
            print("✅ Verification complete - Ready for production!")
            sys.exit(0)
        else:
            print("❌ Verification failed - Missing critical dependencies")
            sys.exit(1)
    except Exception as e:
        print(f"\n❌ Verification failed with error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()

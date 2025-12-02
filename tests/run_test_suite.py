#!/usr/bin/env python3
"""
O-RAG Comprehensive Test Suite Runner

This script provides a unified interface for running all O-RAG tests with:
- Auto-discovery of all test files
- Comprehensive logging (terminal + file)
- Customizable test selection
- HTML and JSON reports
- Coverage analysis
- Parallel execution support

Usage:
    # Run all tests
    python tests/run_test_suite.py

    # Run with coverage
    python tests/run_test_suite.py --coverage

    # Run specific category
    python tests/run_test_suite.py --category unit
    python tests/run_test_suite.py --category integration

    # Run specific service tests
    python tests/run_test_suite.py --service auth_service
    python tests/run_test_suite.py --service embedding_service

    # Run with custom pytest args
    python tests/run_test_suite.py -- -v -s --tb=short

    # Generate HTML report
    python tests/run_test_suite.py --html-report

    # Run in parallel (4 workers)
    python tests/run_test_suite.py --parallel 4

    # Dry run (show what would be tested)
    python tests/run_test_suite.py --dry-run
"""

import os
import sys
import argparse
import subprocess
import json
from pathlib import Path
from datetime import datetime
from typing import List, Dict, Optional
import logging


class Colors:
    """ANSI color codes for terminal output."""
    HEADER = '\033[95m'
    OKBLUE = '\033[94m'
    OKCYAN = '\033[96m'
    OKGREEN = '\033[92m'
    WARNING = '\033[93m'
    FAIL = '\033[91m'
    ENDC = '\033[0m'
    BOLD = '\033[1m'
    UNDERLINE = '\033[4m'


class TestSuiteRunner:
    """Comprehensive test suite runner for O-RAG."""

    def __init__(self, project_root: Path):
        self.project_root = project_root
        self.tests_dir = project_root / "tests"
        self.services_dir = project_root / "services"
        self.shared_dir = project_root / "shared"
        self.logs_dir = project_root / "test_logs"
        self.reports_dir = project_root / "test_reports"

        # Create directories
        self.logs_dir.mkdir(exist_ok=True)
        self.reports_dir.mkdir(exist_ok=True)

        # Setup logging
        self.setup_logging()

    def setup_logging(self):
        """Setup comprehensive logging."""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        log_file = self.logs_dir / f"test_run_{timestamp}.log"

        # Configure logging
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s [%(levelname)s] %(message)s',
            handlers=[
                logging.FileHandler(log_file),
                logging.StreamHandler(sys.stdout)
            ]
        )

        self.logger = logging.getLogger(__name__)
        self.log_file = log_file

    def discover_tests(self, category: Optional[str] = None, service: Optional[str] = None) -> Dict[str, List[Path]]:
        """
        Discover all test files in the project.

        Returns dict with categories as keys and lists of test file paths as values.
        """
        tests = {
            "zig": [],
            "protobuf": [],
            "shared_utils": [],
            "service_unit": [],
            "integration": [],
        }

        # Zig tests
        zig_tests_dir = self.shared_dir / "zig_libs" / "tests"
        if zig_tests_dir.exists():
            tests["zig"] = list(zig_tests_dir.glob("test_*.zig"))

        # Protocol Buffer tests
        pb_tests_dir = self.shared_dir / "schemas" / "tests"
        if pb_tests_dir.exists():
            tests["protobuf"] = list(pb_tests_dir.glob("test_*.py"))

        # Shared utils tests
        utils_tests_dir = self.shared_dir / "utils" / "python" / "tests"
        if utils_tests_dir.exists():
            tests["shared_utils"] = list(utils_tests_dir.glob("test_*.py"))

        # Service unit tests
        if service:
            service_test_dir = self.services_dir / service / "tests"
            if service_test_dir.exists():
                tests["service_unit"] = list(service_test_dir.glob("test_*.py"))
        else:
            for service_dir in self.services_dir.glob("*/"):
                if service_dir.is_dir():
                    test_dir = service_dir / "tests"
                    if test_dir.exists():
                        tests["service_unit"].extend(test_dir.glob("test_*.py"))

        # Integration tests
        integration_tests_dir = self.tests_dir / "integration"
        if integration_tests_dir.exists():
            tests["integration"] = list(integration_tests_dir.glob("test_*.py"))

        # Filter by category if specified
        if category:
            if category in tests:
                tests = {category: tests[category]}
            elif category == "unit":
                tests = {
                    "zig": tests["zig"],
                    "protobuf": tests["protobuf"],
                    "shared_utils": tests["shared_utils"],
                    "service_unit": tests["service_unit"],
                }
            elif category == "python":
                tests = {
                    "protobuf": tests["protobuf"],
                    "shared_utils": tests["shared_utils"],
                    "service_unit": tests["service_unit"],
                    "integration": tests["integration"],
                }
            elif category == "phase_8_5":
                # Filter services for Phase 8.5
                phase_services = ["llm_config_service", "training_service"]
                phase_tests = []
                for service in phase_services:
                    service_dir = self.services_dir / service / "tests"
                    if service_dir.exists():
                        phase_tests.extend(list(service_dir.glob("test_*.py")))
                
                # Filter integration tests for Phase 8.5
                phase_integration = []
                if tests["integration"]:
                    for test in tests["integration"]:
                        if "llm_config" in test.name or "training" in test.name:
                            phase_integration.append(test)
                            
                tests = {
                    "service_unit": phase_tests,
                    "integration": phase_integration
                }
            else:
                self.logger.warning(f"Unknown category: {category}")
                return {}

        return tests

    def run_zig_tests(self, test_files: List[Path], dry_run: bool = False) -> bool:
        """Run Zig tests."""
        if not test_files:
            return True

        self.logger.info(f"\n{Colors.HEADER}{'=' * 80}{Colors.ENDC}")
        self.logger.info(f"{Colors.HEADER}Running Zig Tests{Colors.ENDC}")
        self.logger.info(f"{Colors.HEADER}{'=' * 80}{Colors.ENDC}\n")

        zig_libs_dir = self.shared_dir / "zig_libs"

        if dry_run:
            self.logger.info(f"{Colors.OKCYAN}[DRY RUN] Would run: zig build test{Colors.ENDC}")
            return True

        try:
            result = subprocess.run(
                ["zig", "build", "test"],
                cwd=zig_libs_dir,
                capture_output=True,
                text=True,
                timeout=300
            )

            self.logger.info(result.stdout)
            if result.stderr:
                self.logger.error(result.stderr)

            if result.returncode == 0:
                self.logger.info(f"{Colors.OKGREEN}✅ Zig tests passed{Colors.ENDC}")
                return True
            else:
                self.logger.error(f"{Colors.FAIL}❌ Zig tests failed{Colors.ENDC}")
                return False

        except subprocess.TimeoutExpired:
            self.logger.error(f"{Colors.FAIL}❌ Zig tests timed out{Colors.ENDC}")
            return False
        except FileNotFoundError:
            self.logger.error(f"{Colors.FAIL}❌ Zig compiler not found{Colors.ENDC}")
            return False

    def run_pytest(self, test_files: List[Path], category: str, pytest_args: List[str],
                   coverage: bool = False, parallel: int = 0, html_report: bool = False,
                   dry_run: bool = False) -> bool:
        """Run pytest tests."""
        if not test_files:
            return True

        self.logger.info(f"\n{Colors.HEADER}{'=' * 80}{Colors.ENDC}")
        self.logger.info(f"{Colors.HEADER}Running {category.replace('_', ' ').title()} Tests{Colors.ENDC}")
        self.logger.info(f"{Colors.HEADER}{'=' * 80}{Colors.ENDC}\n")

        # Build pytest command
        cmd = [sys.executable, "-m", "pytest"] + [str(f) for f in test_files]

        # Add default args
        cmd.extend(["-v", "--tb=short"])

        # Add coverage if requested
        if coverage:
            cmd.extend([
                "--cov=shared",
                "--cov=services",
                f"--cov-report=html:{self.reports_dir / 'coverage'}",
                "--cov-report=term-missing"
            ])

        # Add parallel execution
        if parallel > 0:
            cmd.extend(["-n", str(parallel)])

        # Add HTML report
        if html_report:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            report_file = self.reports_dir / f"report_{category}_{timestamp}.html"
            cmd.extend(["--html", str(report_file), "--self-contained-html"])

        # Add JSON report for statistics
        json_report_file = self.reports_dir / f"report_{category}.json"
        cmd.extend(["--json-report", f"--json-report-file={json_report_file}"])

        # Add custom pytest args
        cmd.extend(pytest_args)

        self.logger.info(f"{Colors.OKCYAN}Command: {' '.join(cmd)}{Colors.ENDC}\n")

        if dry_run:
            self.logger.info(f"{Colors.OKCYAN}[DRY RUN] Would run pytest with {len(test_files)} test files{Colors.ENDC}")
            return True

        try:
            result = subprocess.run(
                cmd,
                cwd=self.project_root,
                timeout=600
            )

            if result.returncode == 0:
                self.logger.info(f"\n{Colors.OKGREEN}✅ {category} tests passed{Colors.ENDC}")
                return True
            else:
                self.logger.error(f"\n{Colors.FAIL}❌ {category} tests failed{Colors.ENDC}")
                return False

        except subprocess.TimeoutExpired:
            self.logger.error(f"{Colors.FAIL}❌ {category} tests timed out{Colors.ENDC}")
            return False
        except FileNotFoundError:
            self.logger.error(f"{Colors.FAIL}❌ pytest not found. Install with: pip install pytest{Colors.ENDC}")
            return False

    def run_all_tests(self, category: Optional[str] = None, service: Optional[str] = None,
                     coverage: bool = False, parallel: int = 0, html_report: bool = False,
                     pytest_args: List[str] = None, dry_run: bool = False) -> Dict[str, bool]:
        """Run all tests and return results."""
        if pytest_args is None:
            pytest_args = []

        self.logger.info(f"\n{Colors.BOLD}{Colors.HEADER}")
        self.logger.info("=" * 80)
        self.logger.info("O-RAG COMPREHENSIVE TEST SUITE")
        self.logger.info("=" * 80)
        self.logger.info(f"{Colors.ENDC}")

        # Discover tests
        self.logger.info(f"{Colors.OKCYAN}Discovering tests...{Colors.ENDC}")
        tests = self.discover_tests(category, service)

        # Print summary
        total_files = sum(len(files) for files in tests.values())
        self.logger.info(f"\n{Colors.OKGREEN}Found {total_files} test files:{Colors.ENDC}")
        for cat, files in tests.items():
            if files:
                self.logger.info(f"  {cat:20s}: {len(files)} files")

        if dry_run:
            self.logger.info(f"\n{Colors.WARNING}[DRY RUN MODE - No tests will be executed]{Colors.ENDC}")

        # Run tests
        results = {}

        # Run Zig tests
        if tests.get("zig"):
            results["zig"] = self.run_zig_tests(tests["zig"], dry_run)

        # Run Python tests
        for cat in ["protobuf", "shared_utils", "service_unit", "integration"]:
            if tests.get(cat):
                results[cat] = self.run_pytest(
                    tests[cat], cat, pytest_args,
                    coverage=coverage,
                    parallel=parallel,
                    html_report=html_report,
                    dry_run=dry_run
                )

        return results

    def print_summary(self, results: Dict[str, bool]):
        """Print test results summary."""
        self.logger.info(f"\n{Colors.BOLD}{Colors.HEADER}")
        self.logger.info("=" * 80)
        self.logger.info("TEST SUMMARY")
        self.logger.info("=" * 80)
        self.logger.info(f"{Colors.ENDC}\n")

        total = len(results)
        passed = sum(1 for r in results.values() if r)
        failed = total - passed

        for category, result in results.items():
            status = f"{Colors.OKGREEN}✅ PASSED{Colors.ENDC}" if result else f"{Colors.FAIL}❌ FAILED{Colors.ENDC}"
            self.logger.info(f"  {category:20s}: {status}")

        self.logger.info(f"\n{Colors.BOLD}")
        self.logger.info(f"Total Test Categories: {total}")
        self.logger.info(f"Passed: {Colors.OKGREEN}{passed}{Colors.ENDC}{Colors.BOLD}")
        self.logger.info(f"Failed: {Colors.FAIL}{failed}{Colors.ENDC}{Colors.BOLD}")
        self.logger.info(f"{Colors.ENDC}")

        if failed == 0:
            self.logger.info(f"\n{Colors.OKGREEN}{Colors.BOLD}🎉 ALL TESTS PASSED! 🎉{Colors.ENDC}\n")
        else:
            self.logger.info(f"\n{Colors.FAIL}{Colors.BOLD}❌ SOME TESTS FAILED{Colors.ENDC}\n")

        self.logger.info(f"{Colors.OKCYAN}Log file: {self.log_file}{Colors.ENDC}")
        self.logger.info(f"{Colors.OKCYAN}Reports directory: {self.reports_dir}{Colors.ENDC}\n")

        return failed == 0


def main():
    parser = argparse.ArgumentParser(
        description="O-RAG Comprehensive Test Suite Runner",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Run all tests
  python tests/run_test_suite.py

  # Run with coverage
  python tests/run_test_suite.py --coverage

  # Run only integration tests
  python tests/run_test_suite.py --category integration

  # Run tests for specific service
  python tests/run_test_suite.py --service auth_service

  # Run in parallel with 4 workers
  python tests/run_test_suite.py --parallel 4

  # Generate HTML report
  python tests/run_test_suite.py --html-report

  # Dry run
  python tests/run_test_suite.py --dry-run

  # Custom pytest args
  python tests/run_test_suite.py -- -k test_health -v -s
        """
    )

    parser.add_argument(
        "--category",
        choices=["zig", "protobuf", "shared_utils", "service_unit", "integration", "unit", "python", "phase_8_5"],
        help="Run specific test category"
    )

    parser.add_argument(
        "--service",
        help="Run tests for specific service (e.g., auth_service)"
    )

    parser.add_argument(
        "--coverage",
        action="store_true",
        help="Generate coverage report"
    )

    parser.add_argument(
        "--parallel",
        type=int,
        default=0,
        metavar="N",
        help="Run tests in parallel with N workers (requires pytest-xdist)"
    )

    parser.add_argument(
        "--html-report",
        action="store_true",
        help="Generate HTML test report (requires pytest-html)"
    )

    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Show what would be tested without running tests"
    )

    parser.add_argument(
        "--list",
        action="store_true",
        help="List all discovered tests and exit"
    )

    # Allow passing through pytest args
    parser.add_argument(
        "pytest_args",
        nargs="*",
        help="Additional arguments to pass to pytest"
    )

    args = parser.parse_args()

    # Get project root
    script_dir = Path(__file__).parent
    project_root = script_dir.parent

    # Create runner
    runner = TestSuiteRunner(project_root)

    # List tests and exit if requested
    if args.list:
        tests = runner.discover_tests(args.category, args.service)
        print("\n📋 Discovered Tests:")
        print("=" * 80)
        for category, files in tests.items():
            if files:
                print(f"\n{category.upper()} ({len(files)} files):")
                for f in files:
                    print(f"  - {f.relative_to(project_root)}")
        print("\n" + "=" * 80)
        return 0

    # Run tests
    results = runner.run_all_tests(
        category=args.category,
        service=args.service,
        coverage=args.coverage,
        parallel=args.parallel,
        html_report=args.html_report,
        pytest_args=args.pytest_args,
        dry_run=args.dry_run
    )

    # Print summary
    success = runner.print_summary(results)

    return 0 if success else 1


if __name__ == "__main__":
    sys.exit(main())

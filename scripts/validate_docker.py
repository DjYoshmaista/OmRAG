#!/usr/bin/env python3
"""
Docker Validation Script
Tests all Docker functionality systematically and logs errors for debugging.

Usage:
    python scripts/validate_docker.py
"""

import subprocess
import sys
import os
import json
import yaml
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Tuple, Optional
import re

# Colors for terminal output
class Colors:
    HEADER = '\033[95m'
    OKBLUE = '\033[94m'
    OKCYAN = '\033[96m'
    OKGREEN = '\033[92m'
    WARNING = '\033[93m'
    FAIL = '\033[91m'
    ENDC = '\033[0m'
    BOLD = '\033[1m'
    UNDERLINE = '\033[4m'

class ValidationLogger:
    """Handles logging to both console and file."""

    def __init__(self, log_file: Path):
        self.log_file = log_file
        self.errors: List[Dict] = []
        self.warnings: List[Dict] = []
        self.successes: List[str] = []

        # Create log directory if needed
        log_file.parent.mkdir(parents=True, exist_ok=True)

        # Initialize log file
        with open(log_file, 'w') as f:
            f.write(f"Docker Validation Log - {datetime.now().isoformat()}\n")
            f.write("=" * 80 + "\n\n")

    def log(self, message: str, level: str = "INFO"):
        """Log message to both console and file."""
        timestamp = datetime.now().strftime("%H:%M:%S")
        log_entry = f"[{timestamp}] [{level}] {message}"

        # Console output with colors
        if level == "ERROR":
            print(f"{Colors.FAIL}❌ {message}{Colors.ENDC}")
        elif level == "WARNING":
            print(f"{Colors.WARNING}⚠️  {message}{Colors.ENDC}")
        elif level == "SUCCESS":
            print(f"{Colors.OKGREEN}✅ {message}{Colors.ENDC}")
        elif level == "INFO":
            print(f"{Colors.OKCYAN}ℹ️  {message}{Colors.ENDC}")
        elif level == "HEADER":
            print(f"\n{Colors.HEADER}{Colors.BOLD}{message}{Colors.ENDC}")
        else:
            print(message)

        # File output
        with open(self.log_file, 'a') as f:
            f.write(log_entry + "\n")

    def log_error(self, component: str, error: str, details: Optional[str] = None):
        """Log an error with structured data."""
        error_entry = {
            "component": component,
            "error": error,
            "details": details,
            "timestamp": datetime.now().isoformat()
        }
        self.errors.append(error_entry)

        self.log(f"{component}: {error}", "ERROR")
        if details:
            self.log(f"  Details: {details}", "ERROR")
            with open(self.log_file, 'a') as f:
                f.write(f"  Details:\n{details}\n")

    def log_warning(self, component: str, warning: str):
        """Log a warning."""
        self.warnings.append({"component": component, "warning": warning})
        self.log(f"{component}: {warning}", "WARNING")

    def log_success(self, message: str):
        """Log a success."""
        self.successes.append(message)
        self.log(message, "SUCCESS")

    def write_summary(self):
        """Write final summary to log file and console."""
        summary = f"""
================================================================================
VALIDATION SUMMARY
================================================================================

Total Checks: {len(self.successes) + len(self.errors) + len(self.warnings)}
✅ Passed: {len(self.successes)}
❌ Failed: {len(self.errors)}
⚠️  Warnings: {len(self.warnings)}

"""

        if self.errors:
            summary += "\n❌ ERRORS:\n"
            for i, error in enumerate(self.errors, 1):
                summary += f"\n{i}. {error['component']}\n"
                summary += f"   Error: {error['error']}\n"
                if error.get('details'):
                    summary += f"   Details: {error['details'][:200]}...\n"

        if self.warnings:
            summary += "\n⚠️  WARNINGS:\n"
            for i, warning in enumerate(self.warnings, 1):
                summary += f"{i}. {warning['component']}: {warning['warning']}\n"

        with open(self.log_file, 'a') as f:
            f.write(summary)

        print(summary)

        return len(self.errors) == 0


class DockerValidator:
    """Validates Docker configuration and builds."""

    def __init__(self, project_root: Path, logger: ValidationLogger):
        self.project_root = project_root
        self.logger = logger
        self.docker_compose_file = project_root / "docker-compose.yml"
        self.services_dir = project_root / "services"

    def run_command(self, cmd: List[str], capture_output: bool = True) -> Tuple[bool, str, str]:
        """Run a shell command and return success, stdout, stderr."""
        try:
            result = subprocess.run(
                cmd,
                capture_output=capture_output,
                text=True,
                timeout=300  # 5 minute timeout
            )
            return result.returncode == 0, result.stdout, result.stderr
        except subprocess.TimeoutExpired:
            return False, "", "Command timed out after 5 minutes"
        except Exception as e:
            return False, "", str(e)

    def check_docker_daemon(self) -> bool:
        """Check if Docker daemon is running."""
        self.logger.log("Checking Docker daemon status...", "HEADER")

        success, stdout, stderr = self.run_command(["docker", "info"])

        if success:
            self.logger.log_success("Docker daemon is running")
            return True
        else:
            self.logger.log_error(
                "Docker Daemon",
                "Docker daemon is not running or not accessible",
                stderr
            )
            return False

    def check_docker_compose(self) -> bool:
        """Check if docker-compose is installed."""
        self.logger.log("Checking Docker Compose installation...", "HEADER")

        success, stdout, stderr = self.run_command(["docker", "compose", "version"])

        if success:
            version = stdout.strip()
            self.logger.log_success(f"Docker Compose is installed: {version}")
            return True
        else:
            self.logger.log_error(
                "Docker Compose",
                "Docker Compose is not installed or not accessible",
                stderr
            )
            return False

    def validate_docker_compose_syntax(self) -> bool:
        """Validate docker-compose.yml syntax."""
        self.logger.log("Validating docker-compose.yml syntax...", "HEADER")

        if not self.docker_compose_file.exists():
            self.logger.log_error(
                "docker-compose.yml",
                "File not found",
                str(self.docker_compose_file)
            )
            return False

        # Try to parse YAML
        try:
            with open(self.docker_compose_file) as f:
                config = yaml.safe_load(f)
            self.logger.log_success("docker-compose.yml is valid YAML")
        except yaml.YAMLError as e:
            self.logger.log_error(
                "docker-compose.yml",
                "Invalid YAML syntax",
                str(e)
            )
            return False

        # Validate with docker-compose config
        success, stdout, stderr = self.run_command(
            ["docker", "compose", "-f", str(self.docker_compose_file), "config"]
        )

        if success:
            self.logger.log_success("docker-compose.yml passed validation")
            return True
        else:
            self.logger.log_error(
                "docker-compose.yml",
                "Failed docker-compose config validation",
                stderr
            )
            return False

    def get_services_from_compose(self) -> List[str]:
        """Extract list of services from docker-compose.yml."""
        try:
            with open(self.docker_compose_file) as f:
                config = yaml.safe_load(f)
            return list(config.get('services', {}).keys())
        except Exception as e:
            self.logger.log_error(
                "docker-compose.yml",
                "Could not extract services list",
                str(e)
            )
            return []

    def check_service_dockerfile(self, service_name: str) -> bool:
        """Check if service Dockerfile exists and is valid."""
        # Skip infrastructure services that use pre-built images
        PREBUILT_SERVICES = {
            'redis', 'milvus-etcd', 'milvus-minio', 'milvus',
            'prometheus', 'grafana', 'loki', 'promtail',
            'redis-exporter', 'alertmanager'
        }

        if service_name in PREBUILT_SERVICES:
            self.logger.log_success(f"{service_name}: Uses pre-built Docker image (no Dockerfile needed)")
            return True

        self.logger.log(f"Checking Dockerfile for {service_name}...", "INFO")

        # Read docker-compose.yml to get Dockerfile path
        try:
            with open(self.docker_compose_file) as f:
                config = yaml.safe_load(f)

            service_config = config.get('services', {}).get(service_name, {})
            build_config = service_config.get('build', {})

            if isinstance(build_config, str):
                # build: ./path/to/dir
                context = Path(build_config)
                dockerfile = context / "Dockerfile"
            else:
                # build: {context: ..., dockerfile: ...}
                context = Path(build_config.get('context', '.'))
                dockerfile_relative = build_config.get('dockerfile', 'Dockerfile')
                dockerfile = context / dockerfile_relative

            # Make paths absolute
            if not context.is_absolute():
                context = self.project_root / context
            if not dockerfile.is_absolute():
                dockerfile = self.project_root / dockerfile

            if not dockerfile.exists():
                self.logger.log_error(
                    service_name,
                    f"Dockerfile not found",
                    f"Expected: {dockerfile}"
                )
                return False

            self.logger.log_success(f"{service_name}: Dockerfile exists at {dockerfile}")

            # Check Dockerfile syntax by reading it
            try:
                with open(dockerfile) as f:
                    content = f.read()

                # Basic validation - must have FROM instruction
                if not re.search(r'^FROM\s+\S+', content, re.MULTILINE):
                    self.logger.log_error(
                        service_name,
                        "Dockerfile missing FROM instruction",
                        str(dockerfile)
                    )
                    return False

                self.logger.log_success(f"{service_name}: Dockerfile syntax looks valid")
                return True

            except Exception as e:
                self.logger.log_error(
                    service_name,
                    "Could not read Dockerfile",
                    str(e)
                )
                return False

        except Exception as e:
            self.logger.log_error(
                service_name,
                "Could not validate Dockerfile",
                str(e)
            )
            return False

    def check_service_dependencies(self, service_name: str) -> bool:
        """Check if required files for service exist."""
        self.logger.log(f"Checking dependencies for {service_name}...", "INFO")

        try:
            with open(self.docker_compose_file) as f:
                config = yaml.safe_load(f)

            service_config = config.get('services', {}).get(service_name, {})
            build_config = service_config.get('build', {})

            if isinstance(build_config, str):
                context = Path(build_config)
                dockerfile = context / "Dockerfile"
            else:
                context = Path(build_config.get('context', '.'))
                dockerfile_relative = build_config.get('dockerfile', 'Dockerfile')
                dockerfile = context / dockerfile_relative

            # Make absolute
            if not context.is_absolute():
                context = self.project_root / context
            if not dockerfile.is_absolute():
                dockerfile = self.project_root / dockerfile

            # Read Dockerfile and check COPY commands
            with open(dockerfile) as f:
                content = f.read()

            copy_commands = re.findall(r'^COPY\s+(.+?)\s+(.+?)$', content, re.MULTILINE)

            issues = []
            for src, dest in copy_commands:
                # Handle --chown and other flags
                src = re.sub(r'--\w+=[^\s]+', '', src).strip()

                # Skip URLs and multi-stage references
                if src.startswith('http') or '--from=' in src:
                    continue

                # Check if source exists relative to context
                src_path = context / src

                # Handle wildcards
                if '*' in src:
                    # Check if parent directory exists
                    parent = src_path.parent
                    if not parent.exists():
                        issues.append(f"COPY source directory not found: {parent}")
                else:
                    if not src_path.exists():
                        issues.append(f"COPY source not found: {src_path}")

            if issues:
                self.logger.log_error(
                    service_name,
                    f"Missing dependencies in Dockerfile",
                    "\n".join(issues)
                )
                return False

            self.logger.log_success(f"{service_name}: All dependencies exist")
            return True

        except Exception as e:
            self.logger.log_warning(
                service_name,
                f"Could not fully validate dependencies: {str(e)}"
            )
            return True  # Don't fail on this

    def test_service_build(self, service_name: str, dry_run: bool = True) -> bool:
        """Test if service can build successfully."""
        self.logger.log(f"Testing build for {service_name}...", "HEADER")

        if dry_run:
            # Just validate, don't actually build
            success, stdout, stderr = self.run_command([
                "docker", "compose", "-f", str(self.docker_compose_file),
                "config", "--services"
            ])

            if success and service_name in stdout:
                self.logger.log_success(f"{service_name}: Build configuration valid")
                return True
            else:
                self.logger.log_error(
                    service_name,
                    "Service not found in docker-compose config",
                    stderr
                )
                return False
        else:
            # Actually build the service
            success, stdout, stderr = self.run_command([
                "docker", "compose", "-f", str(self.docker_compose_file),
                "build", "--no-cache", service_name
            ])

            if success:
                self.logger.log_success(f"{service_name}: Build successful")
                return True
            else:
                self.logger.log_error(
                    service_name,
                    "Build failed",
                    stderr
                )
                return False

    def check_shared_dependencies(self) -> bool:
        """Check if shared directories exist."""
        self.logger.log("Checking shared dependencies...", "HEADER")

        shared_dirs = [
            self.project_root / "shared" / "utils" / "python",
            self.project_root / "shared" / "schemas" / "python",
            self.project_root / "shared" / "zig_libs",
        ]

        all_exist = True
        for shared_dir in shared_dirs:
            if shared_dir.exists():
                self.logger.log_success(f"Shared directory exists: {shared_dir.name}")
            else:
                self.logger.log_error(
                    "Shared Dependencies",
                    f"Directory not found: {shared_dir}",
                    None
                )
                all_exist = False

        return all_exist

    def run_full_validation(self, build_services: bool = False) -> bool:
        """Run complete validation suite."""
        self.logger.log("=" * 80, "HEADER")
        self.logger.log("DOCKER VALIDATION SUITE", "HEADER")
        self.logger.log("=" * 80, "HEADER")

        all_passed = True

        # 1. Check Docker daemon
        if not self.check_docker_daemon():
            return False

        # 2. Check Docker Compose
        if not self.check_docker_compose():
            return False

        # 3. Validate docker-compose.yml
        if not self.validate_docker_compose_syntax():
            all_passed = False

        # 4. Check shared dependencies
        if not self.check_shared_dependencies():
            all_passed = False

        # 5. Get list of services
        services = self.get_services_from_compose()
        self.logger.log(f"\nFound {len(services)} services in docker-compose.yml", "INFO")

        # 6. Check each service
        for service in services:
            self.logger.log(f"\n{'=' * 80}", "HEADER")
            self.logger.log(f"Validating service: {service}", "HEADER")
            self.logger.log(f"{'=' * 80}", "HEADER")

            # Check Dockerfile
            if not self.check_service_dockerfile(service):
                all_passed = False
                continue

            # Check dependencies
            if not self.check_service_dependencies(service):
                all_passed = False
                continue

            # Test build (dry run by default)
            if build_services:
                if not self.test_service_build(service, dry_run=False):
                    all_passed = False
            else:
                if not self.test_service_build(service, dry_run=True):
                    all_passed = False

        # Write summary
        return self.logger.write_summary()


def main():
    """Main entry point."""
    project_root = Path(__file__).parent.parent.resolve()

    # Create log file
    log_dir = project_root / "docker_validation_logs"
    log_file = log_dir / f"validation_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log"

    logger = ValidationLogger(log_file)
    validator = DockerValidator(project_root, logger)

    # Check if user wants to actually build
    build_services = "--build" in sys.argv

    if build_services:
        logger.log("⚠️  Running with --build flag: Will actually build Docker images", "WARNING")
        logger.log("This may take a long time and use significant disk space", "WARNING")
        logger.log("Press Ctrl+C within 5 seconds to cancel...", "WARNING")
        try:
            import time
            time.sleep(5)
        except KeyboardInterrupt:
            logger.log("\nCancelled by user", "INFO")
            return 1

    # Run validation
    success = validator.run_full_validation(build_services=build_services)

    logger.log(f"\n📄 Full log written to: {log_file}", "INFO")

    if success:
        logger.log("\n🎉 All validations passed!", "SUCCESS")
        return 0
    else:
        logger.log("\n❌ Some validations failed. Check log for details.", "ERROR")
        return 1


if __name__ == "__main__":
    sys.exit(main())

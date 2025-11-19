#!/usr/bin/env python3
"""
Diagnostic Script for OmRAG Project Issues

This script probes various failure points in the system to identify:
1. Protobuf duplicate descriptor pool errors
2. Promtail Docker socket connection issues
3. Service connectivity and health
"""

import os
import sys
import subprocess
import json
from pathlib import Path
from typing import Dict, List, Tuple

# ANSI color codes
RED = '\033[0;31m'
GREEN = '\033[0;32m'
YELLOW = '\033[1;33m'
BLUE = '\033[0;34m'
NC = '\033[0m'  # No Color

def print_header(text: str):
    """Print a formatted header."""
    print(f"\n{BLUE}{'=' * 80}{NC}")
    print(f"{BLUE}{text}{NC}")
    print(f"{BLUE}{'=' * 80}{NC}\n")

def print_success(text: str):
    """Print success message."""
    print(f"{GREEN}✅ {text}{NC}")

def print_error(text: str):
    """Print error message."""
    print(f"{RED}❌ {text}{NC}")

def print_warning(text: str):
    """Print warning message."""
    print(f"{YELLOW}⚠️  {text}{NC}")

def run_command(cmd: str) -> Tuple[int, str, str]:
    """Run a shell command and return exit code, stdout, stderr."""
    result = subprocess.run(
        cmd,
        shell=True,
        capture_output=True,
        text=True
    )
    return result.returncode, result.stdout, result.stderr


class ProtobufDiagnostics:
    """Diagnose protobuf-related issues."""

    def __init__(self, project_root: Path):
        self.project_root = project_root
        self.schemas_dir = project_root / "shared" / "schemas" / "python"

    def check_protobuf_files(self):
        """Check if all protobuf files are generated."""
        print_header("PROTOBUF FILES CHECK")

        expected_files = [
            "common_pb2.py",
            "principle_pb2.py",
            "episode_pb2.py",
            "memory_operation_pb2.py",
            "retrieval_request_pb2.py",
            "plan_pb2.py",
            "execution_result_pb2.py",
            "cache_entry_pb2.py",
        ]

        all_exist = True
        for filename in expected_files:
            filepath = self.schemas_dir / filename
            if filepath.exists():
                print_success(f"Found: {filename}")
            else:
                print_error(f"Missing: {filename}")
                all_exist = False

        return all_exist

    def check_import_syntax(self):
        """Check if imports use relative syntax."""
        print_header("PROTOBUF IMPORT SYNTAX CHECK")

        pb2_files = list(self.schemas_dir.glob("*_pb2.py"))

        issues = []
        for pb2_file in pb2_files:
            with open(pb2_file, 'r') as f:
                content = f.read()

            # Check for absolute imports (bad)
            if "import common_pb2" in content and "from . import common_pb2" not in content:
                issues.append(f"{pb2_file.name}: Uses absolute import for common_pb2")
                print_error(f"{pb2_file.name}: Found absolute import")
            else:
                print_success(f"{pb2_file.name}: Uses relative imports")

        return len(issues) == 0, issues

    def check_descriptor_pool_registration(self):
        """Check how descriptor pool registration is done."""
        print_header("DESCRIPTOR POOL REGISTRATION CHECK")

        common_pb2 = self.schemas_dir / "common_pb2.py"

        if not common_pb2.exists():
            print_error("common_pb2.py not found")
            return False

        with open(common_pb2, 'r') as f:
            content = f.read()

        # Check if there's any guard against duplicate registration
        if "_descriptor_pool.Default().AddSerializedFile" in content:
            if "try:" in content or "if" in content:
                print_success("Found guard against duplicate registration")
                return True
            else:
                print_error("No guard against duplicate registration found")
                print_warning("This is the root cause of the duplicate descriptor error")
                return False

        return True

    def test_import_chain(self):
        """Test the import chain that causes the error."""
        print_header("IMPORT CHAIN TEST")

        print(f"{YELLOW}Testing import chain:{NC}")
        print("  1. Import common_pb2")
        print("  2. Import principle_pb2 (which imports common_pb2)")
        print("  3. Import episode_pb2 (which may import common_pb2)")
        print()

        # Create a test script
        test_script = self.project_root / "test_imports.py"
        test_code = """
import sys
sys.path.insert(0, '/home/yosh/gitrepos/OmRAG')

try:
    from shared.schemas.python import common_pb2
    print("✅ Successfully imported common_pb2")
except Exception as e:
    print(f"❌ Error importing common_pb2: {e}")
    sys.exit(1)

try:
    from shared.schemas.python.principle_pb2 import Principle
    print("✅ Successfully imported Principle from principle_pb2")
except Exception as e:
    print(f"❌ Error importing Principle: {e}")
    sys.exit(1)

try:
    from shared.schemas.python.episode_pb2 import Episode
    print("✅ Successfully imported Episode from episode_pb2")
except Exception as e:
    print(f"❌ Error importing Episode: {e}")
    sys.exit(1)

print("✅ All imports successful!")
"""

        with open(test_script, 'w') as f:
            f.write(test_code)

        returncode, stdout, stderr = run_command(f"cd {self.project_root} && python test_imports.py")

        print(stdout)
        if stderr:
            print_error(f"Errors: {stderr}")

        # Clean up
        test_script.unlink()

        return returncode == 0


class PromtailDiagnostics:
    """Diagnose Promtail-related issues."""

    def __init__(self, project_root: Path):
        self.project_root = project_root

    def check_docker_socket(self):
        """Check if Docker socket is accessible."""
        print_header("DOCKER SOCKET CHECK")

        socket_path = "/var/run/docker.sock"

        if os.path.exists(socket_path):
            print_success(f"Docker socket exists at {socket_path}")
        else:
            print_error(f"Docker socket not found at {socket_path}")
            return False

        # Check permissions
        stat_info = os.stat(socket_path)
        print(f"  Permissions: {oct(stat_info.st_mode)[-3:]}")
        print(f"  Owner: {stat_info.st_uid}")
        print(f"  Group: {stat_info.st_gid}")

        # Check if current user can access
        if os.access(socket_path, os.R_OK | os.W_OK):
            print_success("Current user has read/write access to Docker socket")
            return True
        else:
            print_warning("Current user may not have access to Docker socket")
            print("  You may need to add your user to the 'docker' group")
            return False

    def check_docker_compose_config(self):
        """Check docker-compose.yml for Promtail configuration."""
        print_header("DOCKER COMPOSE PROMTAIL CONFIG CHECK")

        compose_file = self.project_root / "docker-compose.yml"

        if not compose_file.exists():
            print_error("docker-compose.yml not found")
            return False

        with open(compose_file, 'r') as f:
            content = f.read()

        # Check if Promtail service exists
        if "promtail:" not in content:
            print_error("Promtail service not defined in docker-compose.yml")
            return False

        print_success("Promtail service defined")

        # Check for Docker socket volume mount
        if "/var/run/docker.sock:/var/run/docker.sock" in content:
            print_success("Docker socket is mounted in Promtail service")
            return True
        else:
            print_error("Docker socket NOT mounted in Promtail service")
            print_warning("This is the root cause of the Promtail connection error")
            return False

    def check_promtail_config_file(self):
        """Check Promtail configuration file."""
        print_header("PROMTAIL CONFIG FILE CHECK")

        config_file = self.project_root / "monitoring" / "promtail" / "promtail-config.yml"

        if not config_file.exists():
            print_error(f"Promtail config not found at {config_file}")
            return False

        print_success(f"Promtail config found at {config_file}")

        with open(config_file, 'r') as f:
            content = f.read()

        # Check for Docker SD config
        if "docker_sd_configs:" in content:
            print_success("Docker service discovery configured")
        else:
            print_warning("Docker service discovery not found in config")

        # Check for correct Docker socket path
        if "unix:///var/run/docker.sock" in content:
            print_success("Docker socket path configured correctly")
            return True
        else:
            print_error("Docker socket path not found in config")
            return False


class ServiceDiagnostics:
    """Diagnose service health and connectivity."""

    def __init__(self):
        pass

    def check_running_containers(self):
        """Check which containers are running."""
        print_header("RUNNING CONTAINERS CHECK")

        returncode, stdout, stderr = run_command("docker compose ps --format json")

        if returncode != 0:
            print_error("Failed to get container status")
            return False

        try:
            containers = [json.loads(line) for line in stdout.strip().split('\n') if line]

            for container in containers:
                name = container.get('Service', container.get('Name', 'Unknown'))
                state = container.get('State', 'Unknown')

                if state == 'running':
                    print_success(f"{name}: {state}")
                else:
                    print_error(f"{name}: {state}")

            return True
        except Exception as e:
            print_error(f"Error parsing container status: {e}")
            return False

    def check_service_logs(self, service_name: str, lines: int = 20):
        """Check recent logs for a specific service."""
        print_header(f"RECENT LOGS FOR {service_name.upper()}")

        cmd = f"docker compose logs {service_name} --tail={lines}"
        returncode, stdout, stderr = run_command(cmd)

        if returncode == 0:
            print(stdout)
            return True
        else:
            print_error(f"Failed to get logs for {service_name}")
            return False


def main():
    """Main diagnostic routine."""
    project_root = Path("/home/yosh/gitrepos/OmRAG")

    print(f"\n{BLUE}{'=' * 80}{NC}")
    print(f"{BLUE}OmRAG PROJECT DIAGNOSTIC SCRIPT{NC}")
    print(f"{BLUE}{'=' * 80}{NC}\n")

    # Track overall status
    all_checks_passed = True
    issues_found = []

    # ========== PROTOBUF DIAGNOSTICS ==========
    pb_diag = ProtobufDiagnostics(project_root)

    if not pb_diag.check_protobuf_files():
        all_checks_passed = False
        issues_found.append("Missing protobuf files")

    syntax_ok, syntax_issues = pb_diag.check_import_syntax()
    if not syntax_ok:
        all_checks_passed = False
        issues_found.extend(syntax_issues)

    if not pb_diag.check_descriptor_pool_registration():
        all_checks_passed = False
        issues_found.append("Descriptor pool registration lacks duplicate guard")

    if not pb_diag.test_import_chain():
        all_checks_passed = False
        issues_found.append("Import chain test failed")

    # ========== PROMTAIL DIAGNOSTICS ==========
    promtail_diag = PromtailDiagnostics(project_root)

    promtail_diag.check_docker_socket()

    if not promtail_diag.check_docker_compose_config():
        all_checks_passed = False
        issues_found.append("Promtail Docker socket not mounted")

    promtail_diag.check_promtail_config_file()

    # ========== SERVICE DIAGNOSTICS ==========
    svc_diag = ServiceDiagnostics()

    svc_diag.check_running_containers()
    svc_diag.check_service_logs("semantic-memory-service", lines=30)

    # ========== SUMMARY ==========
    print_header("DIAGNOSTIC SUMMARY")

    if all_checks_passed:
        print_success("All checks passed!")
    else:
        print_error(f"Found {len(issues_found)} issue(s):")
        for i, issue in enumerate(issues_found, 1):
            print(f"  {i}. {issue}")

    print()
    print(f"{YELLOW}Recommended Actions:{NC}")
    print("  1. Fix protobuf duplicate descriptor pool issue")
    print("  2. Add Docker socket mount to Promtail service")
    print("  3. Rebuild and restart affected services")
    print()


if __name__ == "__main__":
    main()

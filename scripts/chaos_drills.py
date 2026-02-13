"""
Lightweight chaos/load drill helpers.

Designed to mirror the scenarios in RESILIENCE_PLAYBOOK.md without
surprising side effects. By default this script only prints the commands
that would be executed; pass --apply to run them (requires docker + tc).
"""

from __future__ import annotations

import argparse
import subprocess
import sys
from dataclasses import dataclass
from typing import List


@dataclass
class NetemConfig:
    delay_ms: int = 120
    jitter_ms: int = 40
    loss_pct: float = 0.5
    duration_seconds: int = 60


def build_netem_command(container: str, cfg: NetemConfig, clear: bool) -> List[str]:
    """Build the docker exec + tc command for a container."""
    if clear:
        return ["docker", "exec", container, "tc", "qdisc", "del", "dev", "eth0", "root"]

    return [
        "docker",
        "exec",
        container,
        "tc",
        "qdisc",
        "replace",
        "dev",
        "eth0",
        "root",
        "netem",
        "delay",
        f"{cfg.delay_ms}ms",
        f"{cfg.jitter_ms}ms",
        "loss",
        f"{cfg.loss_pct}%",
    ]


def run_command(cmd: List[str], apply: bool) -> None:
    """Run or print a command based on apply flag."""
    cmd_str = " ".join(cmd)
    if not apply:
        print(f"[dry-run] {cmd_str}")
        return

    print(f"[exec] {cmd_str}")
    subprocess.run(cmd, check=True)


def apply_drill(containers: List[str], cfg: NetemConfig, apply: bool, clear: bool) -> None:
    """Apply or clear netem on the provided containers."""
    for container in containers:
        cmd = build_netem_command(container, cfg, clear)
        run_command(cmd, apply)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run small chaos/load drills for Redis/Milvus.")
    parser.add_argument(
        "--containers",
        nargs="+",
        default=["redis", "milvus-standalone"],
        help="Target docker containers (default: redis milvus-standalone)",
    )
    parser.add_argument("--delay-ms", type=int, default=120, help="Injected latency in ms.")
    parser.add_argument("--jitter-ms", type=int, default=40, help="Injected jitter in ms.")
    parser.add_argument("--loss-pct", type=float, default=0.5, help="Packet loss percentage.")
    parser.add_argument("--duration", type=int, default=60, help="Planned drill duration (seconds).")
    parser.add_argument(
        "--apply",
        action="store_true",
        help="Execute commands instead of printing them (requires docker + tc privileges).",
    )
    parser.add_argument(
        "--clear",
        action="store_true",
        help="Remove any existing netem qdisc on the target containers.",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    cfg = NetemConfig(
        delay_ms=args.delay_ms,
        jitter_ms=args.jitter_ms,
        loss_pct=args.loss_pct,
        duration_seconds=args.duration,
    )

    print(
        f"Preparing {'clear' if args.clear else 'chaos'} drill for "
        f"{', '.join(args.containers)} | delay={cfg.delay_ms}ms "
        f"jitter={cfg.jitter_ms}ms loss={cfg.loss_pct}% duration≈{cfg.duration_seconds}s"
    )
    if not args.apply:
        print("Dry-run only. Pass --apply to run commands.")

    try:
        apply_drill(args.containers, cfg, args.apply, args.clear)
    except subprocess.CalledProcessError as exc:
        print(f"Command failed: {exc}", file=sys.stderr)
        return 1

    return 0


if __name__ == "__main__":
    raise SystemExit(main())

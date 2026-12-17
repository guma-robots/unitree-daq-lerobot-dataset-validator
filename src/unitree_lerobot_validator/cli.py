"""CLI entry point for unitree-daq-lerobot-dataset-validator."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import List, Optional

from .profiles import ROBOT_PROFILES
from .validator import EpisodeValidationReport, load_episode_file, validate_episode


def build_demo_payload(profile: str = "g1-29dof") -> dict:
    dof = ROBOT_PROFILES[profile].dof
    return {
        "episode_id": f"demo_{profile}_50hz",
        "robot_profile": profile,
        "container_format": "lerobot",
        "timestamps_s": [round(i * 0.02, 4) for i in range(10)],
        "q_rad": [[round(0.01 * i, 4)] * dof for i in range(10)],
        "stream_drift_ms": [3.2, 4.1, 2.8, 5.0, 3.6, 4.0, 3.1, 4.8, 2.9, 3.5],
    }


def format_text(rep: EpisodeValidationReport) -> str:
    lines = [
        f"Unitree LeRobot/DAQ Validator [{rep.status}]",
        f"  Episode / Format : {rep.episode_id} ({rep.container_format}) | {rep.robot_profile}",
        f"  Frames / FPS     : {rep.frame_count} frames @ {rep.observed_fps:.2f} Hz (target {rep.target_fps:.1f} Hz)",
        f"  Sync Rate/Drift  : {rep.sync_rate_pct:.1f}% synced | peak drift {rep.max_stream_drift_ms:.2f} ms",
        f"  Drops / Spikes   : dropped={rep.dropped_frames}, vel_spikes={rep.velocity_spike_count}, limit_viols={rep.joint_limit_violations}",
    ]
    for w in rep.warnings:
        lines.append(f"  [WARN] {w}")
    for r in rep.reject_reasons:
        lines.append(f"  [REJECT] {r}")
    return "\n".join(lines)


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(
        prog="unitree-lerobot-validate",
        description="Offline Unitree LeRobot / HDF5 / MCAP episode quality & sync validator.",
    )
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_val = sub.add_parser("validate", help="Validate an exported episode JSON or CSV file.")
    p_val.add_argument("--input", required=True, type=Path)
    p_val.add_argument("--profile", default=None, help="g1-29dof, g1-23dof, r1-a7, go2-edu")
    p_val.add_argument("--strict", action="store_true", help="Exit 1 on WARN as well as REJECT.")
    p_val.add_argument("--format", choices=("text", "json"), default="text")
    p_val.add_argument("--out", type=Path, default=None)

    p_demo = sub.add_parser("demo", help="Run validator on a built-in synthetic 50 Hz fixture.")
    p_demo.add_argument("--profile", choices=tuple(ROBOT_PROFILES), default="g1-29dof")
    p_demo.add_argument("--format", choices=("text", "json"), default="text")

    args = parser.parse_args(argv)

    try:
        if args.cmd == "validate":
            payload = load_episode_file(args.input)
            rep = validate_episode(payload, profile_override=args.profile)
        else:
            rep = validate_episode(build_demo_payload(args.profile), profile_override=args.profile)
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2

    rendered = json.dumps(rep.to_dict(), indent=2, ensure_ascii=False) if args.format == "json" else format_text(rep)
    print(rendered)
    if getattr(args, "out", None):
        args.out.write_text(rendered + "\n", encoding="utf-8")

    if rep.status == "REJECT":
        return 1
    if getattr(args, "strict", False) and rep.status != "PASS":
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())

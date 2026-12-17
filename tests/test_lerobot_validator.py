"""Unit tests for unitree_lerobot_validator (zero external dependencies)."""

from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

SRC_DIR = Path(__file__).resolve().parents[1] / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from unitree_lerobot_validator.cli import build_demo_payload, main as cli_main  # noqa: E402
from unitree_lerobot_validator.validator import load_episode_file, validate_episode  # noqa: E402


EXAMPLES_DIR = Path(__file__).resolve().parents[1] / "examples"


class TestUnitreeLerobotValidator(unittest.TestCase):
    def test_demo_g1_50hz_passes(self) -> None:
        rep = validate_episode(build_demo_payload("g1-29dof"))
        self.assertEqual(rep.status, "PASS")
        self.assertEqual(rep.observed_fps, 50.0)
        self.assertEqual(rep.sync_rate_pct, 100.0)

    def test_example_healthy_json_passes(self) -> None:
        payload = load_episode_file(EXAMPLES_DIR / "g1_50hz_healthy.json")
        rep = validate_episode(payload)
        self.assertEqual(rep.status, "PASS")

    def test_sync_drift_rejected(self) -> None:
        payload = load_episode_file(EXAMPLES_DIR / "r1_sync_drift_reject.json")
        rep = validate_episode(payload)
        self.assertEqual(rep.status, "REJECT")
        self.assertTrue(any("sync rate" in r.lower() for r in rep.reject_reasons))

    def test_joint_limit_and_velocity_spike_rejected(self) -> None:
        p = build_demo_payload("g1-23dof")
        p["q_rad"][5][0] = 4.2
        rep = validate_episode(p)
        self.assertEqual(rep.status, "REJECT")
        self.assertGreater(rep.joint_limit_violations, 0)
        self.assertGreater(rep.velocity_spike_count, 0)

    def test_non_monotonic_timestamps_rejected(self) -> None:
        p = build_demo_payload("go2-edu")
        p["timestamps_s"][4] = p["timestamps_s"][3]
        rep = validate_episode(p)
        self.assertEqual(rep.status, "REJECT")
        self.assertGreater(rep.non_monotonic_timestamps, 0)

    def test_nan_rejected_fail_closed(self) -> None:
        p = build_demo_payload("go2-edu")
        p["q_rad"][2][0] = float("nan")
        rep = validate_episode(p)
        self.assertEqual(rep.status, "REJECT")
        self.assertGreater(rep.nan_inf_count, 0)

    def test_minor_frame_drop_triggers_warn_and_strict_nonzero(self) -> None:
        p = build_demo_payload("go2-edu")
        # Remove one middle frame -> 40ms gap
        p["timestamps_s"].pop(5)
        p["q_rad"].pop(5)
        p["stream_drift_ms"].pop(5)
        rep = validate_episode(p)
        self.assertEqual(rep.status, "WARN")
        self.assertEqual(rep.dropped_frames, 1)
        with tempfile.TemporaryDirectory() as td:
            fp = Path(td) / "warn.json"
            fp.write_text(json.dumps(p), encoding="utf-8")
            self.assertEqual(cli_main(["validate", "--input", str(fp), "--strict"]), 1)

    def test_csv_mcap_export_supported(self) -> None:
        payload = load_episode_file(EXAMPLES_DIR / "go2_mcap_sample.csv")
        rep = validate_episode(payload)
        self.assertEqual(rep.container_format, "mcap")
        self.assertEqual(rep.status, "PASS")

    def test_dof_mismatch_raises(self) -> None:
        p = build_demo_payload("g1-29dof")
        with self.assertRaises(ValueError):
            validate_episode(p, profile_override="go2-edu")

    def test_cli_demo_and_json_out(self) -> None:
        self.assertEqual(cli_main(["demo", "--profile", "r1-a7", "--format", "json"]), 0)
        with tempfile.TemporaryDirectory() as td:
            out_p = Path(td) / "res.json"
            rc = cli_main(["validate", "--input", str(EXAMPLES_DIR / "g1_50hz_healthy.json"), "--format", "json", "--out", str(out_p)])
            self.assertEqual(rc, 0)
            self.assertEqual(json.loads(out_p.read_text(encoding="utf-8"))["status"], "PASS")


if __name__ == "__main__":
    unittest.main()

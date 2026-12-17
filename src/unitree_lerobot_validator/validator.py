"""Fail-closed offline validator for LeRobot / HDF5 / MCAP exported episode telemetry."""

from __future__ import annotations

import csv
import json
import math
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any, Dict, List, Optional

from .profiles import ROBOT_PROFILES


SUPPORTED_CONTAINERS = ("lerobot", "hdf5", "mcap")


@dataclass
class EpisodeValidationReport:
    episode_id: str
    robot_profile: str
    container_format: str
    status: str  # PASS | WARN | REJECT
    frame_count: int
    observed_fps: float
    target_fps: float
    dropped_frames: int
    non_monotonic_timestamps: int
    max_stream_drift_ms: float
    sync_rate_pct: float
    joint_limit_violations: int
    velocity_spike_count: int
    nan_inf_count: int
    warnings: List[str]
    reject_reasons: List[str]

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


def load_episode_file(path: Path) -> Dict[str, Any]:
    """Load an exported episode trajectory from JSON or CSV."""
    suffix = path.suffix.lower()
    text = path.read_text(encoding="utf-8")
    if suffix == ".json":
        data = json.loads(text)
        if not isinstance(data, dict):
            raise ValueError("Episode JSON root must be an object.")
        return data
    if suffix == ".csv":
        rows = list(csv.DictReader(text.splitlines()))
        if not rows:
            raise ValueError("Episode CSV contains no frame rows.")
        timestamps = [float(r["timestamp_s"]) for r in rows]
        q_frames = [[float(x) for x in r["q_rad"].split(";") if x.strip()] for r in rows]
        drifts = [float(r.get("stream_drift_ms", 0.0) or 0.0) for r in rows]
        return {
            "episode_id": rows[0].get("episode_id", path.stem),
            "robot_profile": rows[0].get("robot_profile", "g1-29dof"),
            "container_format": rows[0].get("container_format", "lerobot"),
            "timestamps_s": timestamps,
            "q_rad": q_frames,
            "stream_drift_ms": drifts,
        }
    raise ValueError(f"Unsupported file format '{suffix}'. Export episode slices to .json or .csv.")


def validate_episode(
    payload: Dict[str, Any],
    profile_override: Optional[str] = None,
    min_sync_rate_pct: float = 95.0,
) -> EpisodeValidationReport:
    """Validate trajectory timing, joint limits, velocity spikes, and multi-stream sync rate."""
    ep_id = str(payload.get("episode_id") or "episode_000")
    pslug = (profile_override or payload.get("robot_profile") or "g1-29dof").strip().lower()
    if pslug not in ROBOT_PROFILES:
        raise ValueError(f"Unknown robot_profile '{pslug}'. Valid: {', '.join(sorted(ROBOT_PROFILES))}")
    prof = ROBOT_PROFILES[pslug]

    container = str(payload.get("container_format") or "lerobot").strip().lower()
    if container not in SUPPORTED_CONTAINERS:
        raise ValueError(f"Unsupported container_format '{container}'. Valid: {', '.join(SUPPORTED_CONTAINERS)}")

    ts_raw = payload.get("timestamps_s")
    q_raw = payload.get("q_rad")
    if not isinstance(ts_raw, list) or len(ts_raw) < 2:
        raise ValueError("'timestamps_s' must contain at least 2 timestamps.")
    if not isinstance(q_raw, list) or len(q_raw) != len(ts_raw):
        raise ValueError("'q_rad' frame count must match 'timestamps_s'.")

    timestamps = [float(t) for t in ts_raw]
    drifts_raw = payload.get("stream_drift_ms")
    drifts = [float(x) for x in drifts_raw] if isinstance(drifts_raw, list) and len(drifts_raw) == len(timestamps) else [0.0] * len(timestamps)

    nan_inf = 0
    non_mono = 0
    dropped = 0
    limit_viols = 0
    vel_spikes = 0
    synced_frames = 0
    max_drift = 0.0

    nominal_dt = 1.0 / prof.target_fps
    prev_q: Optional[List[float]] = None
    prev_t: Optional[float] = None

    for idx, (t, q_frame, drift) in enumerate(zip(timestamps, q_raw, drifts)):
        if not isinstance(q_frame, list) or not q_frame:
            raise ValueError(f"Frame {idx} has empty or invalid joint vector.")
        if len(q_frame) != prof.dof:
            raise ValueError(f"Frame {idx} expected {prof.dof} DoF for {pslug}, got {len(q_frame)}.")
        if math.isnan(t) or math.isinf(t) or math.isnan(drift) or math.isinf(drift):
            nan_inf += 1
            continue

        abs_drift = abs(drift)
        if abs_drift > max_drift:
            max_drift = abs_drift
        if abs_drift <= prof.max_stream_drift_ms:
            synced_frames += 1

        frame_vals: List[float] = []
        for val in q_frame:
            fv = float(val)
            if math.isnan(fv) or math.isinf(fv):
                nan_inf += 1
            else:
                if fv < prof.min_joint_rad or fv > prof.max_joint_rad:
                    limit_viols += 1
            frame_vals.append(fv)

        if prev_t is not None and prev_q is not None:
            dt = t - prev_t
            if dt <= 0.0:
                non_mono += 1
            else:
                if dt > 1.5 * nominal_dt:
                    gap = max(1, int(round(dt / nominal_dt)) - 1)
                    dropped += gap
                for q_cur, q_prev in zip(frame_vals, prev_q):
                    if not (math.isnan(q_cur) or math.isnan(q_prev)):
                        vel = abs(q_cur - q_prev) / dt
                        if vel > prof.max_joint_vel_rad_s:
                            vel_spikes += 1
        prev_t = t
        prev_q = frame_vals

    total_span = timestamps[-1] - timestamps[0]
    observed_fps = round((len(timestamps) - 1) / total_span, 2) if total_span > 0 else 0.0
    sync_rate = round((synced_frames / len(timestamps)) * 100.0, 2)

    warnings: List[str] = []
    rejects: List[str] = []

    if nan_inf > 0:
        rejects.append(f"Detected {nan_inf} NaN/Inf telemetry value(s).")
    if non_mono > 0:
        rejects.append(f"Detected {non_mono} non-monotonic timestamp step(s).")
    if limit_viols > 0:
        rejects.append(f"Detected {limit_viols} joint angle bound violation(s) outside [{prof.min_joint_rad}, {prof.max_joint_rad}] rad.")
    if vel_spikes > 0:
        rejects.append(f"Detected {vel_spikes} joint velocity spike(s) > {prof.max_joint_vel_rad_s} rad/s.")
    if sync_rate < min_sync_rate_pct:
        rejects.append(f"Multi-stream sync rate {sync_rate:.1f}% < {min_sync_rate_pct:.1f}% (max drift {max_drift:.1f} ms > {prof.max_stream_drift_ms:.1f} ms).")
    elif max_drift > prof.max_stream_drift_ms:
        warnings.append(f"Peak stream drift {max_drift:.1f} ms exceeded {prof.max_stream_drift_ms:.1f} ms on minor frames.")

    if dropped > 0:
        if dropped > max(2, int(len(timestamps) * 0.1)):
            rejects.append(f"Excessive dropped frames: {dropped} (> 10% episode gap).")
        else:
            warnings.append(f"Detected {dropped} dropped frame interval(s) (> 1.5x nominal dt).")

    if observed_fps > 0 and abs(observed_fps - prof.target_fps) / prof.target_fps > 0.15:
        warnings.append(f"Observed FPS {observed_fps:.1f} Hz deviates >15% from {prof.target_fps:.1f} Hz target.")

    status = "REJECT" if rejects else ("WARN" if warnings else "PASS")
    return EpisodeValidationReport(
        episode_id=ep_id,
        robot_profile=pslug,
        container_format=container,
        status=status,
        frame_count=len(timestamps),
        observed_fps=observed_fps,
        target_fps=prof.target_fps,
        dropped_frames=dropped,
        non_monotonic_timestamps=non_mono,
        max_stream_drift_ms=round(max_drift, 2),
        sync_rate_pct=sync_rate,
        joint_limit_violations=limit_viols,
        velocity_spike_count=vel_spikes,
        nan_inf_count=nan_inf,
        warnings=warnings,
        reject_reasons=rejects,
    )

"""Kinematic and timing envelope profiles for Unitree teleoperation / DAQ datasets."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict


@dataclass(frozen=True)
class RobotDatasetProfile:
    slug: str
    name: str
    dof: int
    target_fps: float
    min_joint_rad: float
    max_joint_rad: float
    max_joint_vel_rad_s: float
    max_stream_drift_ms: float


ROBOT_PROFILES: Dict[str, RobotDatasetProfile] = {
    "g1-29dof": RobotDatasetProfile("g1-29dof", "Unitree G1 EDU (29-DoF)", 29, 50.0, -3.14, 3.14, 18.0, 20.0),
    "g1-23dof": RobotDatasetProfile("g1-23dof", "Unitree G1 EDU (23-DoF)", 23, 50.0, -3.14, 3.14, 18.0, 20.0),
    "r1-a7": RobotDatasetProfile("r1-a7", "Unitree R1-A7 (Dual 7-DoF Arms)", 26, 50.0, -3.14, 3.14, 16.0, 20.0),
    "go2-edu": RobotDatasetProfile("go2-edu", "Unitree Go2 EDU (12-DoF)", 12, 50.0, -3.14, 3.14, 22.0, 25.0),
}

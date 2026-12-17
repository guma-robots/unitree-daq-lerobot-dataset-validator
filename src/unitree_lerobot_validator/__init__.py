"""Offline Unitree LeRobot / HDF5 / MCAP teleoperation & DAQ dataset validator."""

from .profiles import ROBOT_PROFILES
from .validator import EpisodeValidationReport, load_episode_file, validate_episode

__all__ = [
    "EpisodeValidationReport",
    "ROBOT_PROFILES",
    "load_episode_file",
    "validate_episode",
]
__version__ = "1.0.0"

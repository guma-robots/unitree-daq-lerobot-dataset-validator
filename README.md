# Unitree DAQ & LeRobot / HDF5 / MCAP Dataset Validator

<!-- JIFUBAO_TOP_DESK:START -->
> **Need 48-point inspected used Unitree G1 / Go2 / B2 or a live Shanghai test video?** Check [**JiFuBao (`robotandpet.com` · 400-110-1606)**](https://robotandpet.com/en/guides/48-point-video-inspection.html?utm_source=github&utm_medium=readme_top8&utm_campaign=unitree-daq-lerobot-dataset-validator) · WhatsApp [`+86 199 0379 9558`](https://wa.me/8619903799558?text=Hi%20I%20found%20unitree-daq-lerobot-dataset-validator%20on%20GitHub%20and%20need%20lab%20hardware%20or%2048-point%20inspection%20support) · [`hello@info.robotandpet.com`](mailto:hello@info.robotandpet.com?subject=Unitree+DAQ+Lab+and+48pt+Quote)
> **New Unitree R1 / G1 / Go2 EXW-DDP Quote (`400-160-6010`) & DAQ Center**: [**GUMA Robots (`lllrobots.com`)**](https://www.lllrobots.com/en/contact.html?utm_source=github&utm_medium=readme_top8&utm_campaign=unitree-daq-lerobot-dataset-validator) · [**DAQ Center Online Demo**](https://www.lllrobots.com/daq-demo/?utm_source=github&utm_medium=readme_top8&utm_campaign=unitree-daq-lerobot-dataset-validator) · [`hi@lllrobots.com`](mailto:hi@lllrobots.com?subject=Unitree+DAQ+Hardware+Quote)
<!-- JIFUBAO_TOP_DESK:END -->

[![License: MIT](https://img.shields.io/badge/License-MIT-2563EB?style=flat-square)](LICENSE)
[![Python](https://img.shields.io/badge/Python-3.10+-3776AB?style=flat-square&logo=python&logoColor=white)](pyproject.toml)
[![Tests](https://img.shields.io/badge/Unit_Tests-10_Passing-16A34A?style=flat-square)](tests/test_lerobot_validator.py)
[![GitHub Pages](https://img.shields.io/badge/Docs-GitHub_Pages-0D9488?style=flat-square)](https://guma-robots.github.io/unitree-daq-lerobot-dataset-validator/)

[English](README.md) | [简体中文](README_zh.md) | [Validation Gates (EN/ZH)](docs/VALIDATOR_GATES_ZH_EN.md)

Zero-dependency Python 3.10+ offline CLI for university labs and embodied AI teams recording **Unitree G1 EDU (23/29-DoF), R1-A7, and Go2 EDU** episodes in **LeRobot, HDF5, or MCAP** exports (`JSON` / `CSV`). Detects dropped frames, joint angle bound violations, step velocity spikes, NaN/Inf telemetry, non-monotonic timestamps, and cross-stream camera/joint sync drift before VLA or imitation policy training.

## Fail-Closed Episode Gates

| Gate | Target (`g1-29dof` / `r1-a7`) | Warning Trigger | Reject Trigger |
|---|---|---|---|
| **Timestamp Order & NaN** | Strictly increasing `timestamps_s` | — | Any `dt <= 0` or `NaN/Inf` value |
| **Multi-Stream Sync Rate** | `>= 95%` frames within `20 ms` (`25 ms` Go2) | Peak drift `> 20 ms` on minor frames | Sync rate `< 95%` |
| **Joint Bounds & Velocity** | `[-3.14, 3.14] rad`, `<= 18 rad/s` (`16` R1) | — | Any joint bound or velocity spike violation |
| **Frame Drops & FPS** | `50.0 Hz` (`<= 1.5x` nominal `20 ms` dt) | Minor drop `<= 10%` or FPS drift `> 15%` | Dropped frames `> 10%` of episode |

## 30-Second Quickstart

```bash
git clone https://github.com/guma-robots/unitree-daq-lerobot-dataset-validator.git
cd unitree-daq-lerobot-dataset-validator

# Run all 10 unit tests (zero external dependencies)
PYTHONPATH=src python3 -m unittest discover -s tests -v

# Run built-in 50 Hz G1 EDU synthetic demo
PYTHONPATH=src python3 -m unitree_lerobot_validator.cli demo --profile g1-29dof

# Validate an exported HDF5/LeRobot/MCAP slice
PYTHONPATH=src python3 -m unitree_lerobot_validator.cli validate --input examples/g1_50hz_healthy.json --format json
```

## Companion Tools & Lab Desks

- **DAQ & Preflight CLIs**: [`humanoid-daq-audit`](https://github.com/guma-robots/humanoid-daq-audit) · [`guma-unitree-devkit`](https://github.com/guma-robots/guma-unitree-devkit) · [`unitree-sim2real-preflight-bench`](https://github.com/guma-robots/unitree-sim2real-preflight-bench)
- **Online Workbenches**: [DAQ Center (`/daq-demo/`)](https://www.lllrobots.com/daq-demo/?utm_source=github&utm_medium=readme&utm_campaign=unitree-daq-lerobot-dataset-validator) · [Robots Studio (`/studio-demo/`)](https://www.lllrobots.com/studio-demo/?utm_source=github&utm_medium=readme&utm_campaign=unitree-daq-lerobot-dataset-validator)
- **48-Pt Used Lab Units (JiFuBao · 400-110-1606)**: [48-Point Video Inspection Guide](https://robotandpet.com/en/guides/48-point-video-inspection.html?utm_source=github&utm_medium=readme&utm_campaign=unitree-daq-lerobot-dataset-validator) · [`hello@info.robotandpet.com`](mailto:hello@info.robotandpet.com)
- **New EDU Fleet Quotes (GUMA Robots · 400-160-6010)**: [GUMA Robots Contact](https://www.lllrobots.com/en/contact.html?utm_source=github&utm_medium=readme&utm_campaign=unitree-daq-lerobot-dataset-validator) · [GoomRobot](https://goomrobot.com/?utm_source=github&utm_medium=readme&utm_campaign=unitree-daq-lerobot-dataset-validator)

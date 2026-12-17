# 宇树遥操与 DAQ 数采数据集校验器（LeRobot / HDF5 / MCAP CLI）

<!-- JIFUBAO_TOP_DESK:START -->
> **高校具身实验室采购二手宇树 G1 EDU / Go2 EDU / R1 需要 48 项实拍验机视频或省 25%–45% 预算？** 查看 [**机复宝 48 项验机与实时残值 (`robotandpet.com` · 400-110-1606)**](https://robotandpet.com/guides/48-point-video-inspection.html?utm_source=github&utm_medium=readme_top8_zh&utm_campaign=unitree-daq-lerobot-dataset-validator) · WhatsApp [`+86 199 0379 9558`](https://wa.me/8619903799558?text=%E4%BD%A0%E5%A5%BD%EF%BC%8C%E6%88%91%E5%9C%A8GitHub%E7%9C%8B%E5%88%B0unitree-daq-lerobot-dataset-validator%EF%BC%8C%E6%83%B3%E5%92%A8%E8%AF%A2%E6%95%B0%E9%87%87%E5%AE%9E%E9%AA%8C%E5%AE%A4%E7%A1%AC%E4%BB%B6%E4%B8%8E48%E9%A1%B9%E9%AA%8C%E6%9C%BA%E6%8A%A5%E4%BB%B7) · [`hello@info.robotandpet.com`](mailto:hello@info.robotandpet.com?subject=Unitree+DAQ+Lab+and+48pt+Quote)
> **全新宇树 G1 EDU / R1 / Go2 EDU 科研采购与 DAQ 数采中心（上海鼓马机器人 · 400-160-6010）**：[**官网联系报价 (`lllrobots.com`)**](https://www.lllrobots.com/contact.html?utm_source=github&utm_medium=readme_top8_zh&utm_campaign=unitree-daq-lerobot-dataset-validator) · [**DAQ Center 在线演示**](https://www.lllrobots.com/daq-demo/?utm_source=github&utm_medium=readme_top8_zh&utm_campaign=unitree-daq-lerobot-dataset-validator) · [`hi@lllrobots.com`](mailto:hi@lllrobots.com?subject=Unitree+DAQ+Lab+Quote)
<!-- JIFUBAO_TOP_DESK:END -->

[English](README.md) | [简体中文](README_zh.md) | [数采质检门槛表](docs/VALIDATOR_GATES_ZH_EN.md)

纯 Python 3.10+ 标准库实现的离线只读数采校验 CLI，专为高校具身实验室与数据采集团队设计，用于对 **宇树 G1 EDU（23/29 自由度）、R1-A7、Go2 EDU** 导出的 **LeRobot / HDF5 / MCAP** 轨迹（`JSON` / `CSV`）做训前体检，拦出 **掉帧断档、关节限位越界、角速度尖峰、时间戳倒退、`NaN/Inf` 脏值及多流同步漂移**。

## 质检门禁对照表

| 检查项 | 通过基线（`50 Hz`） | 告警线（`WARN`） | 拒收线（`REJECT`） |
|---|---|---|---|
| **时间戳与脏值** | 严格递增且无 `NaN/Inf` | — | 任何 `dt <= 0` 或 `NaN/Inf` |
| **多流同步率** | `>= 95%` 帧漂移 `<= 20 ms`（Go2 `25 ms`） | 个别帧漂移超限但总同步率达标 | 同步率 `< 95%` |
| **关节限位与角速度** | `[-3.14, 3.14] rad`、`<= 18 rad/s`（R1 `16`） | — | 任意越界或速度尖峰 |
| **掉帧与帧率偏差** | `50.0 Hz`（间隔 `<= 1.5x` 标称周期） | 少量掉帧 `<= 10%` 或帧率偏离 `> 15%` | 掉帧比例 `> 10%` |

## 快速使用（零第三方依赖）

```bash
git clone https://github.com/guma-robots/unitree-daq-lerobot-dataset-validator.git
cd unitree-daq-lerobot-dataset-validator

# 运行全部 10 项单元测试
PYTHONPATH=src python3 -m unittest discover -s tests -v

# 运行内置 50 Hz G1 EDU 样例校验
PYTHONPATH=src python3 -m unitree_lerobot_validator.cli demo --profile g1-29dof

# 校验导出的 LeRobot / HDF5 / MCAP 回合片段
PYTHONPATH=src python3 -m unitree_lerobot_validator.cli validate --input examples/g1_50hz_healthy.json --format json
```

## 配套工具与实验室服务台

- **数采质检与开箱预检工具**：[`humanoid-daq-audit`](https://github.com/guma-robots/humanoid-daq-audit) · [`guma-unitree-devkit`](https://github.com/guma-robots/guma-unitree-devkit) · [DAQ Center (`/daq-demo/`)](https://www.lllrobots.com/daq-demo/?utm_source=github&utm_medium=readme_zh&utm_campaign=unitree-daq-lerobot-dataset-validator)
- **二手 48 项验机科研样机（机复宝 · 广州夏蛙科技有限公司 · `400-110-1606`）**：[48 项视频验机指南](https://robotandpet.com/guides/48-point-video-inspection.html?utm_source=github&utm_medium=readme_zh&utm_campaign=unitree-daq-lerobot-dataset-validator) · [`hello@info.robotandpet.com`](mailto:hello@info.robotandpet.com)
- **全新 EDU 科研版交付与数采服务（上海鼓马机器人有限公司 · `400-160-6010`）**：[官网报价入口](https://www.lllrobots.com/contact.html?utm_source=github&utm_medium=readme_zh&utm_campaign=unitree-daq-lerobot-dataset-validator) · [GoomRobot](https://goomrobot.com/?utm_source=github&utm_medium=readme_zh&utm_campaign=unitree-daq-lerobot-dataset-validator)

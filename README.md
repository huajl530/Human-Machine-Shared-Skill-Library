# 人机共享技能库为基础的可控本地安全助理平台 (ClawMini)
# Research and Implementation of a Controllable Local Security Assistant Platform Based on Human-AI Shared Skill Libraries

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.19500478.svg)](https://doi.org/10.5281/zenodo.19500478)

---

## 📢 特别声明 / Special Note

**中文：** 本仓库上传的源码为项目的**早期开发版本（精简版）**。受限于体积或隐私合规性，部分高级功能模块及完整资产未全部包含。本源码主要用于论文算法逻辑验证与核心流程演示。

**English:** The source code in this repository is an **early development version (Lite Version)**. Due to size constraints or privacy compliance, some advanced functional modules and full assets are not included. This version is primarily intended for algorithm logic verification and core workflow demonstration as described in the paper.

---

## 📖 摘要 / Abstract

**中文：** 本系统通过“人机共享技能库”模式，实现了移动端与 PC 端联动的安全脚本执行。利用“自行预设关键词”触发本地脚本，达到零 Token 消耗、绝对安全与完全自主掌控的核心优势。系统设计针对机关单位及私有部署场景，支持完全切断云端 AI 路径，是比传统沙箱模式更安全、更高效、更节省成本的终极理想设定。

**English:** This system enables safe and free execution of skill scripts via cross-platform linkage between mobile devices and PCs. By employing "user-preset keywords" to trigger local scripts, it achieves absolute security, high efficiency, and complete platform control with zero token consumption. Designed for government agencies and private deployment, it offers the choice to bypass cloud AI entirely, representing a safer and more cost-effective alternative to traditional sandboxing.

---

## 🌟 系统架构 / System Architecture

1. **命令层 (Command Layer)**：基于关键词匹配的指令集，实现“零推理延迟”的精确控制。
2. **路由层 (Routing Layer)**：自动识别意图，分流至“短路路由”（直接运行脚本）或“智能路由”（AI 辅助识别）。
3. **执行层 (Execution Layer)**：透明的 Python/JavaScript 技能仓库，人机同构，逻辑一致。
4. **安全沙箱 (Security Sandbox)**：基于白名单（`security_config.json`）的物理隔离与操作审计。

---

## 🚀 快速启动 / Quick Start

### 1. 环境准备
- **Node.js**: v16.x+
- **Python**: 3.8+
- **Browser**: Chrome (用于自动化能力)

### 2. 一键运行
双击根目录下的 `一键启动.bat`。

### 3. 后台管理
访问 **[http://127.0.0.1:3000](http://127.0.0.1:3000)**
- **初始密码**: `admin`
- 在此页面配置 API 密钥、Telegram 令牌及自定义指令映射。

---

## 📂 关键文件说明 / Key Files

- `Human_Machine_Shared_Skill_Library.pdf`: **核心论文** (中英双语版)。
- `index.js`: 系统中控入口，负责 Web 界面与进程守护。
- `mini_claw.py`: 核心路由引擎，处理指令匹配与 AI 交互。
- `security_config.json`: 安全白名单配置，定义受信任的脚本。
- `ai_tool.py`: 本地协作 IDE，支持代码实时编辑与回滚。
- `tupian/`: 自动化产出物（图片、报告）存储目录。

---

## 📦 依赖安装 / Installation

```bash
# Node.js 依赖
npm install

# Python 依赖
pip install flask litellm playwright telegram-python-bot openai
playwright install chrome
```

---

## 🛡️ 安全声明 / Security Note
本项目设计的初衷是“主权在人”。所有 API 密钥均通过本地 `config.json` 加密存储（或由用户自行管理），系统支持在完全离线环境下运行预设技能。

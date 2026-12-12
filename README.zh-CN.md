# MyCoder

[English](README.md) · [首次使用](docs/onboarding/README.zh-CN.md) · [架构](docs/architecture.md) · [开发路线](docs/roadmap.md) · [评测](docs/evaluation/README.md)

MyCoder 是一个面向代码仓库任务的 Agent Harness。它把会话调度、模型调用、上下文组装、文件与 Shell 工具、用量和追踪放在同一个 Python 运行时中。你可以从命令行发起一次请求，也可以在 React/Ink 终端界面中持续工作。

项目处于 Alpha 阶段。当前重点是让 Agent 可靠地修改代码、使用测试反馈并在中断后继续工作。这些能力的现状和限制见[架构说明](docs/architecture.md)。

## 从源码开始

使用 Python 3.12 和 uv。在源码目录检查 CLI 版本无需模型凭证。

```bash
git clone https://github.com/apricity093/mycoder.git
cd mycoder
uv sync --frozen --extra dev --dev
uv run --frozen --extra dev mycoder --version
```

使用原生 TUI 时还需要 Node.js 22 和 npm。

```bash
npm ci
npm ci --prefix ui-tui
npm run build --prefix ui-tui
```

先按[首次使用指南](docs/onboarding/README.zh-CN.md)激活环境，再进入希望 Agent 操作的仓库。以下命令会访问模型服务，向导默认尝试真实回复，可能产生费用。

```bash
mycoder onboard --skip-memory
mycoder run -m "沿着一次请求的执行路径，列出相关文件和函数。只读分析，不修改代码。"
```

当前源码未捆绑外部长期记忆后端。关闭该后端后仍可使用本地 Skills、会话和上下文。详见 [Memory 边界](docs/onboarding/memory.zh-CN.md)。

## 使用与诊断

| 目标 | 入口 |
| --- | --- |
| 打开终端界面 | `mycoder` |
| 查看配置和诊断信息 | `mycoder doctor --json` |
| 查看会话和运行轨迹 | `mycoder sessions --help`、`mycoder tracing` |
| 使用消息渠道和定时任务 | [飞书接入](docs/onboarding/feishu.zh-CN.md)、`mycoder gateway --help`、`mycoder cron --help` |
| 处理安装和启动问题 | [故障排查](docs/onboarding/troubleshooting.md) · [自动安装约定](docs/onboarding/agent-install.md) |

默认前台工作区是当前目录，项目状态位于 `~/.mycoder/projects/<project-id>`。指定工作区时，状态可能写入该目录。默认 Shell 在宿主机执行，请在合适的工作副本中运行。

## 开发与评测

开发时遵循 [AGENTS.md](AGENTS.md)。以下命令从 MyCoder 源码根目录执行。

```bash
uv run --frozen --extra dev pytest tests/test_public_release_tree.py -q
uv run --frozen --extra dev python scripts/check_public_tree.py
```

安装 Make 与前端依赖后，`make test` 执行部分 Python 测试及 TUI 测试，`make check` 还会构建、检查代码质量并运行更广的离线测试集。后者需要平台支持可选依赖。

当前公开评测只选用 **SWE-bench Lite**。先完成 Harness 优化，再比较优化前后的版本。目前没有 Lite 成绩。数据边界、对照方法及既有实验见[评测协议](docs/evaluation/README.md)。

## 来源与许可

项目沿用 Pico 发布仓库的代码基础。Agent 运行时和 TUI 分别包含来自 nanobot 和 hermes-agent 的实现。项目采用 [Apache-2.0](LICENSE)，第三方归属见 [NOTICES.md](NOTICES.md) 和 [LICENSES/](LICENSES/)。

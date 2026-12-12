# MyCoder

[中文](README.zh-CN.md) · [Setup](docs/onboarding/README.zh-CN.md) · [Architecture](docs/architecture.md) · [Roadmap](docs/roadmap.md) · [Evaluation](docs/evaluation/README.md)

MyCoder is an agent harness for working in code repositories. A shared Python runtime coordinates sessions, model calls, context assembly, file and shell tools, usage tracking, and tracing. Use the CLI for a single request or the React/Ink terminal interface for an ongoing session.

MyCoder is in alpha. Current work focuses on reliable edits, feedback from tests, and resuming interrupted tasks. The [architecture guide](docs/architecture.md) describes implemented behavior and known limitations.

## Run from source

Use Python 3.12 and uv. Checking the CLI version requires no model credentials.

```bash
git clone https://github.com/apricity093/mycoder.git
cd mycoder
uv sync --frozen --extra dev --dev
uv run --frozen --extra dev mycoder --version
```

For the native TUI, install Node.js 22 and npm, then build the interface.

```bash
npm ci
npm ci --prefix ui-tui
npm run build --prefix ui-tui
```

Activate the environment with `source .venv/bin/activate` on Linux or macOS, or `.\.venv\Scripts\Activate.ps1` in PowerShell. Change to the repository you want the agent to work in. The following commands contact a model provider and may incur charges.

```bash
mycoder onboard --skip-memory
mycoder run -m "Trace a request through this repository. List relevant files and functions without editing anything."
```

The checkout supports local skills, sessions, and context assembly without an external memory backend. This checkout does not include an external memory plugin. See the [memory guide](docs/onboarding/memory.zh-CN.md).

## Operating MyCoder

| Goal | Entry point |
| --- | --- |
| Start the terminal interface | `mycoder` |
| Inspect configuration and diagnostics | `mycoder doctor --json` |
| Inspect sessions and traces | `mycoder sessions --help`, `mycoder tracing` |
| Use channels or scheduled work | [Feishu](docs/onboarding/feishu.zh-CN.md), `mycoder gateway --help`, `mycoder cron --help` |
| Resolve setup issues | [Troubleshooting](docs/onboarding/troubleshooting.md) · [Installation for agents](docs/onboarding/agent-install.md) |

The foreground CLI works in the current directory by default and stores project state under `~/.mycoder/projects/<project-id>`. Explicit workspaces can also hold runtime state. Shell commands run on the host by default. Choose a suitable working copy.

## Development and evaluation

See [AGENTS.md](AGENTS.md) for repository conventions. Run the publication checks from the MyCoder checkout.

```bash
uv run --frozen --extra dev pytest tests/test_public_release_tree.py -q
uv run --frozen --extra dev python scripts/check_public_tree.py
```

With Make and frontend dependencies installed, `make test` runs focused Python checks and TUI tests. On platforms supporting all optional dependencies, `make check` also builds the project, runs lint checks, and exercises the broader offline suite.

**SWE-bench Lite** is the only public benchmark selected for the current work. The comparison will run after harness improvements. No Lite scores are available yet. See the [evaluation protocol](docs/evaluation/README.md) for the planned comparison and historical experiments.

## Origins and license

This repository builds on the Pico release tree. The runtime incorporates nanobot code and the terminal interface incorporates hermes-agent code. See the [Apache-2.0 license](LICENSE), [third-party notices](NOTICES.md), and [license texts](LICENSES/).

# MyCoder 首次使用

先安装 MyCoder，再切换到希望 Agent 操作的仓库。源码目录和目标工作区可以不同。

## 1. 准备环境

使用 Python 3.12 和 uv。从本仓库安装并检查版本。

```bash
git clone https://github.com/apricity093/mycoder.git
cd mycoder
uv sync --frozen --extra dev --dev
uv run --frozen --extra dev mycoder --version
```

可选的原生 TUI 需要 Node.js 22 和 npm，在源码根目录构建。

```bash
npm ci
npm ci --prefix ui-tui
npm run build --prefix ui-tui
```

在当前终端激活源码环境。Windows PowerShell 使用 `.\.venv\Scripts\Activate.ps1`，Linux 或 macOS 使用 `source .venv/bin/activate`。如果当前终端不允许激活脚本，可直接使用该环境中 `mycoder` 可执行文件的绝对路径。

`install.sh` 和 `install.ps1` 安装发布的 wheel，默认来源仍是 Gitee Release。它们适用于已确认制品来源和访问权限的场景。开发当前 GitHub 版本请使用上面的源码方式。

## 2. 在目标仓库中启动向导

先进入目标工作区。向导会访问 Provider，默认请求真实回复，可能产生费用。只配置时加 `--skip-test` 跳过首次模型回复。

```bash
cd /path/to/your-project
mycoder onboard --skip-memory
```

当前发布不包含外部 Memory 实现，因此首次配置必须显式使用 `--skip-memory`。
向导仍然保留完整的四步路径：

```mermaid
flowchart LR
    A["1. 连接 LLM"] --> B["2. 关闭 Memory 并执行第一条 Turn"]
    B --> C["3. 选择运行位置"]
    C --> D["4. 配置可选消息渠道"]
```

### 第一步：连接 Provider

选择 Provider，输入 API Key，再确认默认模型。交互式向导是首选的密钥输入路径。
Provider 预检失败时，不要仅凭配置文件已经写入就继续宣称连接成功。

### 第二步：收到第一条真实回复

`--skip-memory` 会写入 `memory.backend = null`，Local Skills、Session 和 Context
仍然可以正常工作。随后向导通过完整 Runtime 发出一条请求。只有看到 `Agent:` 回复，
首次使用闭环才算完成。

这一步可能产生 Provider 费用。使用 `--skip-test` 可以跳过，但跳过后只能说明配置
已经写入，不能说明模型调用成功。

### 第三步：选择运行位置

根据当前环境选择直接在 Host 运行，或者使用已经准备好的 Sandbox。向导完成后，
`mycoder doctor --json` 会显示当前选择。

### 第四步：配置消息渠道

可以先跳过渠道，直接使用 CLI 或 TUI；也可以继续配置飞书等渠道。渠道配置完成后，
仍需启动对应 Workspace 的 Gateway，并进行一次真实入站消息测试。

## 3. 非交互配置

自动化场景可以使用：

```bash
mycoder onboard \
  --non-interactive \
  --provider openai \
  --api-key "$OPENAI_API_KEY" \
  --skip-memory \
  --skip-channel \
  --yes
```

命令行参数可能被 Shell 历史或本机进程列表读取。只有用户明确授权非交互密钥处理时，
安装 Agent 才能使用 `--api-key`。

已有配置时，`--yes` 允许复用；`--reset` 会重新进入配置流程。不要在不清楚现有配置
归属时自动加上 `--reset`。

## 4. 验收

先检查静态状态：

```bash
mycoder --version
mycoder plugins
mycoder channels list
mycoder doctor --json
```

验收结果应满足：

- `mycoder --version` 能返回已安装版本。
- `mycoder doctor --json` 输出合法 JSON。
- Memory 明确处于关闭状态，不应选择一个未安装的 Backend。
- 输出中没有 API Key、App Secret 或 Token。

如需单独做一次已授权的真实 Provider 检查，从以下命令中选择一个。

```bash
mycoder doctor --probe
mycoder run -m "用三句话说明这个仓库做什么"
```

`doctor --probe` 与 `mycoder run` 都真实经过 Provider。只执行其中一个即可证明模型回复；
如向导已返回真实回复，无需重复检查。

## 5. 启动方式

```bash
mycoder
mycoder run -m "总结当前仓库"
mycoder gateway --workspace "$PWD" --verbose
```

- `mycoder` 启动原生 TUI。
- `mycoder run` 执行一次 CLI Turn。
- `mycoder gateway` 为当前 Workspace 服务已经启用的消息渠道。

## 6. 继续配置

- [飞书机器人](feishu.zh-CN.md)
- [Memory 发布边界](memory.zh-CN.md)
- [故障排查](troubleshooting.md)
- [给安装 Agent 的操作契约](agent-install.md)
- [Onboarding 媒体验收清单](media-manifest.md)

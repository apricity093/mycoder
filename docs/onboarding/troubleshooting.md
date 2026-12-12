# Onboarding 故障排查

## `configured memory plugin is unavailable`

mycoder 选择了一个当前工具环境中不存在的外部 Memory Backend。

先检查安装与 Plugin 状态：

```bash
mycoder --version
mycoder plugins
mycoder doctor --json
```

本仓库没有附带外部记忆后端。需要重新配置时可以显式关闭外部记忆。

```bash
mycoder onboard --skip-memory --reset
```

`--reset` 会重新进入配置流程。执行前记录现有 Provider、Sandbox 和渠道选择。

## 可选的 wheel 安装器无法读取 Private Release

使用当前 GitHub 源码时，按[首次使用指南](README.zh-CN.md)同步依赖即可，无需 Gitee 凭证。

确认当前账号可以访问仓库，并通过环境变量提供 Token：

```bash
export mycoder_GITEE_TOKEN="<your-gitee-token>"
./install.sh
```

不要把 Token 放进远程 URL、仓库文件或故障截图。需要固定制品时，使用维护者提供并
经过校验的 `mycoder_WHEEL_URL`。

## Provider 预检通过，第一条 Turn 失败

`GET /models` 成功只证明凭证与网络的一部分。真实 Turn 还会检查模型 ID、账户额度、
Runtime 和当前工具环境。

```bash
mycoder provider test <provider-name>
mycoder doctor --probe
```

检查默认模型是否属于当前 Provider，以及代理或 VPN 是否能访问对应 Endpoint。
`--skip-test` 只跳过付费调用，不应被记录成 Provider 已验证。

## `mycoder` 无法打开原生 TUI

先检查安装版本与 Runtime：

```bash
mycoder --version
mycoder --check
```

源码安装请检查 Node.js 22，并在源码根目录执行 `npm ci --prefix ui-tui` 和 `npm run build --prefix ui-tui`。若使用发布制品，请确认 wheel 包含预构建的 TUI。

## 飞书收不到消息

按顺序检查：

1. 应用是企业自建应用，机器人能力已经启用。
2. 事件模式是 WebSocket 长连接，已经添加 `im.message.receive_v1`。
3. 包含新权限与新事件的应用版本已经发布。
4. `mycoder channels get feishu` 显示 enabled，App ID 正确，密钥已经设置。
5. `mycoder gateway --workspace "$PWD" --verbose` 仍在运行。
6. 群聊中已经 @ 机器人；默认 `group-policy=mention`。
7. `allow-from` 包含当前用户 `open_id`，或者调试期间设置为 `['*']`。

配置保存成功不等于真实收发成功。最终验收需要一个真实用户发送入站消息，并在同一
会话里收到 mycoder 回复。

## Gateway 在运行，但操作了错误仓库

一个 Gateway 进程只服务一个固定 Workspace。停止旧进程，再使用目标路径重启：

```bash
mycoder gateway --workspace /absolute/path/to/project --verbose
```

不要根据启动终端当前目录推测 Gateway 的 Workspace，以显式参数和启动日志为准。

## 向导检测到已有配置

默认情况下，mycoder 会保护已有配置。自动化场景可以使用 `--yes` 复用；只有明确需要
重做配置时才使用 `--reset`。

```bash
mycoder onboard --skip-memory --yes
mycoder onboard --skip-memory --reset
```

如果不确定配置属于谁，先运行 `mycoder doctor --json` 和 `mycoder channels list`，不要
直接重置。

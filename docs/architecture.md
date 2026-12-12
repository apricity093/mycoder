# MyCoder 如何执行一次请求

CLI、TUI、Gateway 和定时任务通过共同的运行时提交工作。这里描述当前实现。[开发路线](roadmap.md)记录准备改变的行为。

```mermaid
flowchart TD
    A["入口与运行时装配"] --> B["Spine / 会话队列"]
    B --> C["Turn Runner"]
    C --> D["Agent Loop"]
    D --> E["组装上下文"]
    E --> F["Provider"]
    F -->|请求工具| G["Tool Registry"]
    G -->|结果与错误| F
    F -->|回复| H["会话保存与回复"]
    H --> I["Spine 终态与投递"]
```

## 从入口定位行为

| 要理解的行为 | 源码入口 | 维护时需要区分的事实 |
| --- | --- | --- |
| 入口配置、工作区和状态路径 | [装配](../mycoder/cli/_runtime_assembly.py) · [路径](../mycoder/config/paths.py) | 默认前台在当前目录工作，状态位于用户目录。显式工作区和服务入口可能让两者重合。 |
| 排队、注入和取消 | [Scheduler](../mycoder/spine/scheduler.py) · [事件](../mycoder/spine/events.py) | 同一会话的串行调度无法隔离不同会话对同一文件的写入。 |
| 模型调用和停止 | [AgentLoop](../mycoder/agent/loop/main.py) · [Provider](../mycoder/providers/base.py) | 一轮可以包含多次模型请求和工具调用。达到迭代上限后仍可能产生总结。 |
| 上下文与工具预算 | [Assembler](../mycoder/context_engine/assembler.py) · [Curator](../mycoder/context_engine/curator.py) | 轮次开始时组装静态材料和历史，工具定义占用预算。轮内还会累积新消息和工具输出。 |
| 工具、MCP 和委派 | [Registry](../mycoder/agent/tools/registry.py) · [MCP](../mycoder/agent/tools/mcp.py) · [子任务](../mycoder/agent/subagent/manager.py) | 允许并行的只读调用可批量执行。子 Agent 独立注册工具并执行自己的循环。 |
| 持久化与恢复 | [Session](../mycoder/session/) · [Checkpoint](../mycoder/agent/loop/checkpoint.py) | 会话保存对话。启用时 Shadow Git 保存工作区快照，下一轮的中断提示由进程内状态提供。 |
| 运行证据 | [Tracing](../mycoder/tracing/semconv.py) · [用量记录](../mycoder/call_efficiency/) · [投递](../mycoder/spine/delivery.py) | 调度终态、模型用量、消息送达和代码正确性分别判断。 |

## 三种不同的上下文来源

1. **项目规则**。根目录 `AGENTS.md` 供维护本仓库的开发者和助手使用。MyCoder 当前从状态目录读取 `agent_memory/profile/agent.md` 等启动材料。[模板同步](../mycoder/utils/helpers.py)只会在目标缺失时迁移旧文件或填充模板。修改仓库规则不会自动刷新已有用户配置。
2. **会话与本地记忆**。历史消息记录交互，本地资料和摘要参与后续上下文组装。工作区文件仍是当前代码内容的依据。对话摘要可能早于最近一次编辑。
3. **外部长期记忆**。[Memory Segment](../mycoder/context_engine/segments/memory.py)可调用已接入的后端。源码未附带外部后端，`--skip-memory` 仍支持会话、工具和本地 Skills。详见 [Memory 边界](onboarding/memory.zh-CN.md)。

## 当前边界

- 内层循环区分中断与完成。外层 [TurnOutcome](../mycoder/spine/runner.py) 尚未携带迭代耗尽原因，Tracing 可能把已总结的中断归为完成。独立验收必须检查实际产物。
- [Hook 接口](../mycoder/agent/hook/base.py)定义了迭代和工具前后的扩展点。主循环目前调用入站及出站 Hook，不能据此假定迭代预算和工具审计均已生效。
- 主 Agent 的禁用工具清单尚未统一传给子 Agent。子循环也需要单独识别 Provider 返回的错误。默认 [Sandbox 配置](../mycoder/sandbox/config.py)直接在宿主机执行。
- 首次 Shadow Git 快照可能包含任务开始前的文件。默认仅交互模式启用检查点。跨进程恢复完整开发任务仍待实现。

# Lesson 12: Custom Tools（自定义工具）

## What is a Tool?

在 ADK 中，Tool 是赋予 Agent 的可执行能力。它通常是一个模块化代码单元（函数/方法，或另一个专用 Agent），用于执行具体、预定义任务，例如调用 API、检索信息或进行计算。LLM 负责“何时用哪个工具、如何填参数”；工具本身只按开发者定义的逻辑执行。

## Key Characteristics

- Action-Oriented：执行明确动作（检索、计算、API 调用等）。
- Extends Agent：让 Agent 超越纯文本推理能力，访问外部世界。
- Execute predefined logic：工具自身不做推理，仅按规则执行；由 LLM 决定是否调用与调用顺序。

## How Agents Use Tools

1) Reasoning：LLM 基于系统指令、对话与请求进行分析。
2) Selection：根据可用工具与文档字符串，选择是否、以及调用哪个工具。
3) Invocation：生成工具参数并调用工具。
4) Observation：接收并读入工具返回结果。
5) Finalization：结合结果继续推理或产出最终答复。

## Tool Types in ADK（示例代码路径）

- Function Tools：`code/lesson-12-custom-tools/tools/function_tools.py`
- Agent-as-Tool：`code/lesson-12-custom-tools/tools/agent_as_tool.py`
- Long Running（长时工具）：`code/lesson-12-custom-tools/tools/long_running_tools.py`
- Built-in（仿真例）：`code/lesson-12-custom-tools/tools/built_in_tools.py`
- Third-Party（火山引擎，mock）：`code/lesson-12-custom-tools/tools/third_party_tools_volcengine.py`

说明：第三方工具采用本地 mock，避免新增依赖与网络请求，便于教学与离线演示。

## Referencing Tool in Agent’s Instructions

在 Agent 的 instruction 中清晰描述：
- 哪些意图触发哪些工具；
- 工具失败时的策略（提示换参、放弃或请求更多信息）；
- 多工具串联的顺序与数据传递方式。

本课统一 Agent 在 `code/lesson-12-custom-tools/agent.py`：
- 根据前缀触发不同工具（如 “summarize: …” / “run python: …” / “volc chat: …”）。
- 工具以函数形式直接注册到 Agent。

## 运行步骤

1) 进入项目与虚拟环境：
```powershell
cd learn-adk-for-beginners\code
.\env\Scripts\Activate.ps1  # PowerShell
```

2) 安装依赖（如果之前未安装）：
```bash
pip install -r requirements.txt
```

3) 可选：配置环境变量（用于 summarize 与真实火山引擎调用）

在 `learn-adk-for-beginners/code/.env` 中配置：

```bash
# VOLCENGINE_API_KEY=your_volcengine_api_key_here
# VOLCENGINE_ENDPOINT_ID=your_endpoint_id_here
```

未配置上述变量时，将跳过 `summarize:`（Agent-as-Tool）演示；其余工具可正常演示（第三方/内置工具为 mock/仿真）。

4) 运行统一演示 Agent：
```bash
python lesson-12-custom-tools\agent.py
```

该脚本会依次触发所有工具类型，便于观察工具调用与返回的整合方式。（如未配置 `VOLCENGINE_*`，将跳过 `summarize:` 案例。）

## 设计说明（教学取向）

- 与官方教程一致：覆盖工具的概念、特性、调用链路、类型，以及在指令中引用工具的方式。
- 与仓库风格一致：直接传入函数作为工具，少依赖、易运行。
- 第三方工具使用 mock：对教学足够，避免网络与新增依赖；真实环境可替换为实际 HTTP 实现。


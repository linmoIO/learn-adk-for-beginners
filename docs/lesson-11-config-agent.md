# Lesson 11: Agent Config（配置式 Agent）

## 课程目标

本课基于官方文档 https://google.github.io/adk-docs/agents/config/，带你用 YAML 配置方式（Agent Config）来构建 ADK 工作流：
- 了解 Agent Config 的用途与基本结构
- 完成一个最小可用的 root_agent.yaml 配置
- 学会如何在配置中使用内置工具与自定义工具
- 了解如何通过子代理（sub_agents）组合工作流

> 重要说明：Agent Config 功能目前仅支持 Gemini 模型。火山引擎模型在配置式（YAML）模式下暂不支持；如需使用火山引擎，请采用代码式 Agent（参考 Lesson 5/9/10）。因此本课主要以 Markdown 教程和示例 YAML 为主。

## 前置要求

- 已完成 Lesson 0 的环境初始化
- 建议先学习 Lesson 1–10 的示例
- 已正确安装 ADK（Python 版本）
- 已准备可用的 Gemini API 访问方式（API Key 或 Vertex AI 配置）

## 准备环境

```powershell
# 从 ADK学习 根目录进入示例代码目录
cd learn-adk-for-beginners/code

# 激活虚拟环境（PowerShell）
./env/Scripts/Activate.ps1

# 若使用 CMD：
# .\env\Scripts\activate.bat
```

激活成功后，终端前缀会显示 `(env)`。

## 课程大纲

1. 概述：什么是 Agent Config
2. 快速开始：创建配置式工程与最小配置
3. 示例：内置工具、自定义工具、子代理
4. 运行方式：adk web / adk run / adk api_server
5. 已知限制与后续路径

---

## 1. 概述：什么是 Agent Config

Agent Config 允许用 YAML 文件描述 Agent，而不必写 Python 代码。适合“描述式”装配工作流，非工程背景也能快速上手。

一个最小示例：

```yaml
name: assistant_agent
model: gemini-2.5-flash
description: A helper agent that can answer users' questions.
instruction: You are an agent to help answer users' various questions.
```

更复杂的 Agent Config 可以包含：函数/工具（tools）、子代理（sub_agents）、以及更多高级设置。语法细节参考官方：Agent Config syntax reference。

> 实验特性：Agent Config 当前为实验状态，功能存在[已知限制](#4-已知限制)。

## 2. 快速开始：创建与最小配置

官方推荐用 CLI 初始化配置式工程：

```bash
adk create --type=config my_agent
```

生成的目录包含：`my_agent/root_agent.yaml` 和 `.env`。请在 `.env` 中配置 Gemini 访问：

- 使用 Google API Key：
  ```
  GOOGLE_GENAI_USE_VERTEXAI=0
  GOOGLE_API_KEY=<your-Google-Gemini-API-key>
  ```
- 使用 Vertex AI：
  ```
  GOOGLE_GENAI_USE_VERTEXAI=1
  GOOGLE_CLOUD_PROJECT=<your_gcp_project>
  GOOGLE_CLOUD_LOCATION=us-central1
  ```

编辑 `root_agent.yaml`，粘贴最小示例（与上方一致）即可。

本课程在仓库中已提供一个最小 root_agent.yaml：
- `learn-adk-for-beginners/code/lesson-11-config-agent/root_agent.yaml`

> 说明：为保持 KISS 与 YAGNI，本课仅提供最小 YAML，避免额外样板或不可用代码。

## 3. 示例：内置工具 / 自定义工具 / 子代理

以下示例节选并改编自官方文档，帮助理解写法。你可在本地按需新建对应 YAML 文件进行尝试。

### 3.1 内置工具（google_search）

```yaml
# yaml-language-server: $schema=https://raw.githubusercontent.com/google/adk-python/refs/heads/main/src/google/adk/agents/config_schemas/AgentConfig.json
name: search_agent
model: gemini-2.0-flash
description: 'an agent whose job it is to perform Google search queries and answer questions about the results.'
instruction: You are an agent whose job is to perform Google search queries and answer questions about the results.
tools:
  - name: google_search
```

### 3.2 自定义工具（示例：判断素数）

YAML：
```yaml
# yaml-language-server: $schema=https://raw.githubusercontent.com/google/adk-python/refs/heads/main/src/google/adk/agents/config_schemas/AgentConfig.json
agent_class: LlmAgent
model: gemini-2.5-flash
name: prime_agent
description: Handles checking if numbers are prime.
instruction: |
  You are responsible for checking whether numbers are prime.
  When asked to check primes, you must call the check_prime tool with a list of integers.
  Never attempt to determine prime numbers manually.
  Return the prime number results to the root agent.
tools:
  - name: ma_llm.check_prime
```

Python 工具（参考）：
```python
def check_prime(numbers: list[int]) -> dict:
    """Return {n: bool} indicating whether each n is prime."""
    def is_prime(x: int) -> bool:
        if x <= 1:
            return False
        if x <= 3:
            return True
        if x % 2 == 0 or x % 3 == 0:
            return False
        i = 5
        while i * i <= x:
            if x % i == 0 or x % (i + 2) == 0:
                return False
            i += 6
        return True

    return {n: is_prime(int(n)) for n in numbers}
```

> 提示：自定义工具需要 Python 代码支撑。Agent Config 当前仅支持以 Python 语言实现工具。

### 3.3 子代理（多代理编排）

根代理引用两个子代理配置文件：
```yaml
# yaml-language-server: $schema=https://raw.githubusercontent.com/google/adk-python/refs/heads/main/src/google/adk/agents/config_schemas/AgentConfig.json
agent_class: LlmAgent
model: gemini-2.5-flash
name: root_agent
description: Learning assistant that provides tutoring in code and math.
instruction: |
  You are a learning assistant that helps students with coding and math questions.

  You delegate coding questions to the code_tutor_agent and math questions to the math_tutor_agent.

  Follow these steps:
  1. If the user asks about programming or coding, delegate to the code_tutor_agent.
  2. If the user asks about math concepts or problems, delegate to the math_tutor_agent.
  3. Always provide clear explanations and encourage learning.
sub_agents:
  - config_path: code_tutor_agent.yaml
  - config_path: math_tutor_agent.yaml
```

子代理文件（示例简化）：
```yaml
# code_tutor_agent.yaml
agent_class: LlmAgent
model: gemini-2.5-flash
name: code_tutor_agent
description: Code tutoring sub-agent.
instruction: You are a helpful code tutor. Explain coding concepts with examples.
```

```yaml
# math_tutor_agent.yaml
agent_class: LlmAgent
model: gemini-2.5-flash
name: math_tutor_agent
description: Math tutoring sub-agent.
instruction: You are a helpful math tutor. Explain concepts and solve problems step-by-step.
```

## 4. 运行方式

进入包含 `root_agent.yaml` 的目录，任选其一运行：

- `adk web`：提供 Web UI 交互
- `adk run`：终端内直接运行
- `adk api_server`：以服务方式运行，供外部应用调用

更多运行方式可参考 Quickstart 的“Run Your Agent”，CLI 详细参数见 ADK CLI 文档。

## 5. 已知限制与后续路径

- 模型支持：目前仅支持 Gemini。第三方模型（包括火山引擎）在配置式模式下暂不支持。
- 编程语言：仅支持 Python 作为工具与扩展实现语言。
- 工具支持：支持部分 ADK 内置工具（如 google_search 等），并非全部。
- Agent 类型：部分类型尚不支持（如 LangGraphAgent、A2aAgent 等）。

> 如需使用火山引擎模型，请参考 Lesson 5/9/10 的代码式 Agent，用 `LiteLlm(model=f"volcengine/{VOLCENGINE_ENDPOINT_ID}")` 的方式创建模型实例。

---

## 本课代码位置

- 最小配置：`learn-adk-for-beginners/code/lesson-11-config-agent/root_agent.yaml`

本课遵循 KISS / YAGNI 原则，仅提供最小可用示例，避免冗余样板代码；如需扩展，可按上面的示例在本地补充更多 YAML/工具文件。


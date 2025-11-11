# Lesson 8: Parallel Agent (并行工作流智能体)

## 课程目标

本课程将指导你创建一个 Parallel Agent（并行工作流智能体），学习如何：
1. 理解 ParallelAgent 的概念和适用场景
2. 创建 ParallelAgent 实现并发执行
3. 使用 output_key 在并行智能体之间传递数据到后续阶段
4. 构建并行研究流水线（并行研究 → 结果合成）

## 前置要求

- ✅ 完成 Lesson 0 的环境配置
- ✅ 完成 Lesson 1-7 的课程
- ✅ 虚拟环境已激活
- ✅ ADK 已正确安装

## 准备工作

### 进入项目目录并激活虚拟环境

```powershell
# 从 ADK学习 文件夹开始，进入项目目录
cd learn-adk-for-beginners\code

# 激活虚拟环境（PowerShell）
.\env\Scripts\Activate.ps1

# 如果使用 CMD，则使用：
# .\env\Scripts\activate.bat
```

激活成功后，命令提示符前会出现 `(env)` 标识。

**注意：** 后续所有命令都假设你在 `learn-adk-for-beginners\code` 目录下，且虚拟环境已激活。

## 课程概述

我们将创建一个**并行研究智能体系统**，它会：
1. 🔄 **并行研究阶段**（三个研究智能体同时执行）：
   - 🌱 **可再生能源研究员** - 研究可再生能源的最新进展
   - 🚗 **电动车研究员** - 研究电动车技术的最新发展
   - 🌍 **碳捕获研究员** - 研究碳捕获方法的现状
2. 📊 **合成阶段** - 将三个研究结果合并为结构化报告

这个示例展示了如何使用 ParallelAgent 构建需要并发执行的工作流，显著提升执行效率。

## 什么是 Parallel Agent？

### Parallel Agent 的特点

**ParallelAgent** 会同时执行其所有子智能体，显著缩短总执行时间：

```python
ParallelAgent(
    sub_agents=[Agent1, Agent2, Agent3]
)
# 执行模式: Agent1、Agent2、Agent3 同时运行
```

**关键特性：**
- ✅ 并发执行所有子智能体
- ✅ 子智能体独立运行，互不干扰
- ✅ 等待所有子智能体完成后继续
- ✅ 通过 `output_key` 将结果存入 session state
- ✅ 适合独立任务的并行处理

**适用场景：**
- 多源数据检索（同时查询多个数据库）
- 独立任务处理（多个文档同时分析）
- 多主题研究（并行研究不同领域）

### Parallel Agent vs Sequential Agent vs Loop Agent

| 特性 | SequentialAgent | LoopAgent | ParallelAgent |
|------|----------------|-----------|---------------|
| 执行模式 | 顺序执行一次 | 循环执行多次 | 并发执行一次 |
| 执行时间 | T1 + T2 + T3 | (T1 + T2) × N | max(T1, T2, T3) |
| 子智能体关系 | 有依赖关系 | 有依赖关系 | 无依赖关系 |
| 适用场景 | 流水线处理 | 迭代优化 | 独立并发任务 |
| 示例 | A → B → C | (A → B) × N | A、B、C 同时 |

### 独立执行与状态管理

**重要：** ParallelAgent 的子智能体是完全独立执行的：
- ❌ 子智能体之间**不自动共享**对话历史
- ❌ 子智能体之间**不能直接通信**
- ✅ 每个子智能体将结果通过 `output_key` 存入 session state
- ✅ 后续智能体（如合成智能体）可以读取这些结果

## 步骤 1: 创建项目结构

创建 `lesson-8-parallel-agent` 文件夹和必要的文件：

```powershell
# 确保在 learn-adk-for-beginners\code 目录下
# 创建 lesson-8-parallel-agent 目录
mkdir lesson-8-parallel-agent

# 创建必要的文件
New-Item -Path "lesson-8-parallel-agent\__init__.py" -ItemType File
New-Item -Path "lesson-8-parallel-agent\agent.py" -ItemType File
```

**项目结构：**
```
learn-adk-for-beginners\code\
├── lesson-8-parallel-agent\
│   ├── __init__.py
│   └── agent.py
├── .env
└── env\
```

## 步骤 2: 实现并行研究智能体

打开 `lesson-8-parallel-agent\agent.py`，添加以下代码：

### 2.1 导入依赖和配置

```python
"""
Parallel Agent example - Concurrent Multi-Topic Research

This example demonstrates the ParallelAgent workflow pattern:
1. Parallel Research Phase:
   - Researcher Agent 1 - Researches renewable energy sources (runs in parallel)
   - Researcher Agent 2 - Researches electric vehicle technology (runs in parallel)
   - Researcher Agent 3 - Researches carbon capture methods (runs in parallel)
2. Synthesis Phase:
   - Synthesis Agent - Combines research findings into a structured report

The parallel agents run concurrently and independently, then a synthesis agent
combines their results into a final report.

Reference: https://google.github.io/adk-docs/agents/workflow-agents/parallel-agents/
"""

import os
from pathlib import Path
from dotenv import load_dotenv
from google.adk.agents import LlmAgent, ParallelAgent, SequentialAgent
from google.adk.models.lite_llm import LiteLlm


# Load environment variables
env_path = Path(__file__).parent.parent / '.env'
load_dotenv(env_path)

# --- Constants ---
# Use Volcengine model consistent with previous lessons
VOLCENGINE_MODEL = LiteLlm(
    model=f"volcengine/{os.getenv('VOLCENGINE_ENDPOINT_ID')}"
)

# --- State Keys ---
# Each researcher stores its output in a dedicated state key
STATE_RENEWABLE_ENERGY = "renewable_energy_result"
STATE_EV_TECHNOLOGY = "ev_technology_result"
STATE_CARBON_CAPTURE = "carbon_capture_result"
```

**代码说明：**
- 导入 `ParallelAgent` 和 `SequentialAgent`
- 定义三个状态键用于存储各研究结果
- 使用火山引擎模型保持与前面课程一致

### 2.2 定义三个并行研究智能体

```python
# --- Step 1: Define Researcher Sub-Agents (to run in parallel) ---

# Researcher 1: Renewable Energy
researcher_agent_1 = LlmAgent(
    name="RenewableEnergyResearcher",
    model=VOLCENGINE_MODEL,
    instruction="""You are an AI Research Assistant specializing in energy.
Research the latest advancements in 'renewable energy sources'.
Summarize your key findings concisely (1-2 sentences).
Output only the summary.
""",
    description="Researches renewable energy sources.",
    output_key=STATE_RENEWABLE_ENERGY  # Store result in state
)

# Researcher 2: Electric Vehicles
researcher_agent_2 = LlmAgent(
    name="EVResearcher",
    model=VOLCENGINE_MODEL,
    instruction="""You are an AI Research Assistant specializing in transportation.
Research the latest developments in 'electric vehicle technology'.
Summarize your key findings concisely (1-2 sentences).
Output only the summary.
""",
    description="Researches electric vehicle technology.",
    output_key=STATE_EV_TECHNOLOGY  # Store result in state
)

# Researcher 3: Carbon Capture
researcher_agent_3 = LlmAgent(
    name="CarbonCaptureResearcher",
    model=VOLCENGINE_MODEL,
    instruction="""You are an AI Research Assistant specializing in climate solutions.
Research the current state of 'carbon capture methods'.
Summarize your key findings concisely (1-2 sentences).
Output only the summary.
""",
    description="Researches carbon capture methods.",
    output_key=STATE_CARBON_CAPTURE  # Store result in state
)
```

**代码说明：**
- 创建三个专门的研究智能体
- 每个智能体专注于不同领域
- 使用 `output_key` 将结果存入 session state
- 这三个智能体将并发执行

### 2.3 创建 ParallelAgent

```python
# --- Step 2: Create the ParallelAgent (Runs researchers concurrently) ---
parallel_research_agent = ParallelAgent(
    name="ParallelWebResearchAgent",
    sub_agents=[
        researcher_agent_1,
        researcher_agent_2,
        researcher_agent_3
    ],
    description="Executes multiple research agents concurrently."
)
```

**代码说明：**
- `ParallelAgent` 协调三个研究智能体的并发执行
- 所有子智能体同时启动
- 等待所有子智能体完成后才继续

### 2.4 定义合成智能体

```python
# --- Step 3: Define the Synthesis Agent (Runs after parallel agents) ---
synthesis_agent = LlmAgent(
    name="SynthesisAgent",
    model=VOLCENGINE_MODEL,
    instruction="""You are an AI Assistant responsible for combining research findings into a structured report.

Your primary task is to synthesize the following research summaries, clearly attributing findings to their source areas. Structure your response using headings for each topic. Ensure the report is coherent and integrates the key points smoothly.

**Crucially: Your entire response MUST be grounded *exclusively* on the information provided in the 'Input Summaries' below. Do NOT add any external knowledge, facts, or details not present in these specific summaries.**

**Input Summaries:**

*   **Renewable Energy:**
    {renewable_energy_result}

*   **Electric Vehicles:**
    {ev_technology_result}

*   **Carbon Capture:**
    {carbon_capture_result}

**Output Format:**

## Summary of Recent Sustainable Technology Advancements

### Renewable Energy Findings
(Based on RenewableEnergyResearcher's findings)
[Synthesize and elaborate *only* on the renewable energy input summary provided above.]

### Electric Vehicle Findings
(Based on EVResearcher's findings)
[Synthesize and elaborate *only* on the EV input summary provided above.]

### Carbon Capture Findings
(Based on CarbonCaptureResearcher's findings)
[Synthesize and elaborate *only* on the carbon capture input summary provided above.]

### Overall Conclusion
[Provide a brief (1-2 sentence) concluding statement that connects *only* the findings presented above.]

Output *only* the structured report following this format. Do not include introductory or concluding phrases outside this structure, and strictly adhere to using only the provided input summary content.
""",
    description=(
        "Combines research findings from parallel agents into a structured report."
    ),
)
```

**代码说明：**
- 合成智能体从 state 读取三个研究结果
- 使用占位符 `{renewable_energy_result}` 等读取状态
- 将结果合并为结构化报告
- 确保基于输入的研究结果，不添加外部知识

### 2.5 创建顺序流水线智能体

```python
# --- Step 4: Create the SequentialAgent (Orchestrates the overall flow) ---
sequential_pipeline_agent = SequentialAgent(
    name="ResearchAndSynthesisPipeline",
    sub_agents=[
        parallel_research_agent,  # Execute all researchers in parallel first
        synthesis_agent           # Then synthesize the results
    ],
    description="Coordinates parallel research execution followed by result synthesis."
)

# For ADK tools compatibility, the root agent must be named 'root_agent'
root_agent = sequential_pipeline_agent
```

**代码说明：**
- 使用 `SequentialAgent` 协调整体流程
- 先执行并行研究，再执行合成
- 确保合成智能体在所有研究完成后才运行

## 步骤 3: 运行并行智能体

### 使用 ADK CLI 运行

在 `learn-adk-for-beginners\code` 目录下运行：

```powershell
# 运行 lesson-8-parallel-agent 的智能体
adk run lesson-8-parallel-agent/agent.py
```

### 测试查询

启动 Web 界面后，尝试以下查询：

```
总结可持续技术的最新进展。
```

或

```
Summarize recent advancements in sustainable technology.
```

### 预期输出

智能体会：
1. **并行阶段**（同时执行）：
   - 可再生能源研究员生成可再生能源总结
   - 电动车研究员生成电动车技术总结
   - 碳捕获研究员生成碳捕获方法总结
2. **合成阶段**（顺序执行）：
   - 合成智能体读取三个研究结果
   - 生成结构化的综合报告

**输出示例：**
```
## Summary of Recent Sustainable Technology Advancements

### Renewable Energy Findings
(Based on RenewableEnergyResearcher's findings)
[关于可再生能源的最新进展...]

### Electric Vehicle Findings
(Based on EVResearcher's findings)
[关于电动车技术的最新发展...]

### Carbon Capture Findings
(Based on CarbonCaptureResearcher's findings)
[关于碳捕获方法的现状...]

### Overall Conclusion
[综合结论...]
```

## 关键概念解析

### 组合使用 Workflow Agents

```python
# ParallelAgent + SequentialAgent 的组合
SequentialAgent(
    sub_agents=[
        ParallelAgent(sub_agents=[A1, A2, A3]),  # 先并行
        SynthesisAgent                            # 再合成
    ]
)
```

这种组合允许你构建复杂的工作流：
- 并行执行独立任务
- 顺序执行有依赖的任务
- 循环执行迭代任务

## 参数说明（ParallelAgent）

- **name**: 工作流名称，用于标识该并行工作流
- **sub_agents**: 子智能体列表，所有子智能体将并发执行（至少 2 个更有意义）
- **description**: 对工作流的简要描述（可选，用于可读性和可视化）

补充说明：
- ParallelAgent 自身不使用 LLM；负责并发调度子智能体并等待全部完成
- 子智能体彼此独立运行，通过 `output_key` 将结果写入 `session.state`
- 后续阶段（如合成）可从 state 读取各自结果

## 最佳实践

### 何时使用 ParallelAgent

✅ **适合使用：**
- 子任务完全独立，无依赖关系
- 任务耗时较长，并行能显著提升效率
- 不需要子任务之间通信

❌ **不适合使用：**
- 子任务之间有依赖关系
- 任务执行速度很快，并行收益不明显
- 需要子任务之间实时通信

### 使用 output_key 传递数据

```python
# 并行阶段：存储结果
LlmAgent(
    name="Researcher1",
    output_key="result1"  # 存入 state['result1']
)

# 后续阶段：读取结果
LlmAgent(
    name="Synthesizer",
    instruction="Based on {result1}..."  # 从 state 读取
)
```

### 错误处理

并行执行时，任何一个子智能体失败都会导致整体失败。建议：
- 为每个子智能体添加适当的错误处理
- 使用合理的超时设置
- 在指令中明确失败时的行为

## 课程总结

在本课程中，你学习了：

✅ **ParallelAgent 的概念**
- 并发执行所有子智能体
- 子智能体独立运行，互不干扰
- 通过 session state 传递结果

✅ **并行工作流的实现**
- 创建多个独立的研究智能体
- 使用 ParallelAgent 协调并发执行
- 使用 SequentialAgent 组合并行和顺序阶段

✅ **Workflow Agents 全览**
- `SequentialAgent` - 顺序执行（流水线）
- `LoopAgent` - 循环执行（迭代优化）
- `ParallelAgent` - 并发执行（独立任务）

✅ **最佳实践**
- 识别适合并行的场景
- 使用 output_key 传递数据
- 组合不同的 Workflow Agents

## 参考资料

- [ADK 官方文档 - Parallel Agents](https://google.github.io/adk-docs/agents/workflow-agents/parallel-agents/)
- [ADK 官方文档 - Workflow Agents](https://google.github.io/adk-docs/agents/)
- [Session State 文档](https://google.github.io/adk-docs/sessions/state/)



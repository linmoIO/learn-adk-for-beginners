# Lesson 6: Sequential Agent (顺序工作流智能体)

## 课程目标

本课程将指导你创建一个 Sequential Agent（顺序工作流智能体），学习如何：
1. 理解 Workflow Agent 的概念
2. 创建 SequentialAgent 实现流水线处理
3. 使用 output_key 在子智能体之间传递数据
4. 构建代码开发流水线（代码生成 → 代码审查 → 代码重构）

## 前置要求

- ✅ 完成 Lesson 0 的环境配置
- ✅ 完成 Lesson 1-5 的课程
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

我们将创建一个**代码开发流水线智能体**，它会按顺序执行三个阶段：
1. 📝 **代码生成** - 根据用户需求生成初始代码
2. 🔍 **代码审查** - 审查代码质量和最佳实践
3. ✨ **代码重构** - 基于审查意见改进代码

这个示例展示了如何使用 SequentialAgent 构建严格按顺序执行的工作流。

## 什么是 Sequential Agent？

### Workflow Agent vs LLM Agent

在 ADK 中，有两种主要的 Agent 类型：

**LLM Agent（AI 智能体）**
- 由大语言模型（LLM）驱动
- 可以智能地决定何时调用哪个工具
- 行为是非确定性的（AI 决策）

**Workflow Agent（工作流智能体）**
- 不使用 LLM，按预定义流程执行
- 行为是确定性的、可预测的
- 包括三种类型：
  - `SequentialAgent` - 按顺序执行子智能体
  - `LoopAgent` - 循环执行子智能体
  - `ParallelAgent` - 并行执行子智能体

### Sequential Agent 的特点

**SequentialAgent** 会按照列表顺序依次执行其子智能体：

```python
SequentialAgent(
    sub_agents=[Agent1, Agent2, Agent3]
)
# 执行顺序: Agent1 → Agent2 → Agent3
```

**关键特性：**
- ✅ 严格按顺序执行，无需 AI 决策
- ✅ 通过 `InvocationContext` 共享同一个 session state
- ✅ 使用 `output_key` 在子智能体之间传递数据
- ✅ 适合需要固定执行顺序的场景

**适用场景：**
- 流水线处理（数据获取 → 处理 → 总结）
- 多步骤审批流程
- 代码开发流程（编写 → 审查 → 重构）

## 步骤 1: 创建项目结构

创建 `lesson-6-sequential-agent` 文件夹和必要的文件：

```powershell
# 确保在 learn-adk-for-beginners\code 目录下
# 创建 lesson-6-sequential-agent 目录
mkdir lesson-6-sequential-agent

# 创建必要的文件
New-Item -Path "lesson-6-sequential-agent\__init__.py" -ItemType File
New-Item -Path "lesson-6-sequential-agent\agent.py" -ItemType File
```

**项目结构：**
```
learn-adk-for-beginners\code\
├── lesson-6-sequential-agent\
│   ├── __init__.py
│   └── agent.py
├── .env
└── requirements.txt
```

## 步骤 2: 理解代码开发流水线

查看 `lesson-6-sequential-agent\agent.py`，我们的流水线包含三个阶段：

1. **Code Writer Agent**
   - 输入：用户的代码需求
   - 输出：生成的初始代码（存储到 `state['generated_code']`）

2. **Code Reviewer Agent**
   - 输入：从 `state['generated_code']` 读取代码
   - 输出：审查意见（存储到 `state['review_comments']`）

3. **Code Refactorer Agent**
   - 输入：从 `state['generated_code']` 和 `state['review_comments']` 读取
   - 输出：重构后的代码（存储到 `state['refactored_code']`）

## 步骤 3: 理解代码结构

### SequentialAgent 配置

```python
code_pipeline_agent = SequentialAgent(
    name="code_pipeline_agent",
    sub_agents=[code_writer_agent, code_reviewer_agent, code_refactorer_agent],
    description="Executes a sequence of code writing, reviewing, and refactoring.",
)
```

**关键参数：**
- `name`: SequentialAgent 的名称
- `sub_agents`: 子智能体列表（按执行顺序）
- `description`: 描述工作流的作用

**注意事项：**
- SequentialAgent **不需要** `model` 参数（它不使用 LLM）
- SequentialAgent **不需要** `tools` 参数（它不直接调用工具）
- SequentialAgent **不需要** `instruction` 参数（它只是按顺序执行）

### 使用 output_key 传递数据

每个子智能体使用 `output_key` 将输出存储到 session state：

```python
code_writer_agent = Agent(
    # ...
    output_key="generated_code",  # 存储到 state['generated_code']
)

code_reviewer_agent = Agent(
    # ...
    instruction="""
    Code to Review:
    {generated_code}  # 从 state['generated_code'] 读取
    """,
    output_key="review_comments",  # 存储到 state['review_comments']
)
```

**数据流：**
1. `code_writer_agent` 执行 → 结果存入 `state['generated_code']`
2. `code_reviewer_agent` 执行 → 从 state 读取 `{generated_code}` → 结果存入 `state['review_comments']`
3. `code_refactorer_agent` 执行 → 从 state 读取 `{generated_code}` 和 `{review_comments}` → 结果存入 `state['refactored_code']`

### 共享 InvocationContext

SequentialAgent 会将同一个 `InvocationContext` 传递给所有子智能体：
- ✅ 共享同一个 session state
- ✅ 共享 `temp:` 临时命名空间
- ✅ 数据在单次执行中保持一致

## 步骤 4: 运行 Sequential Agent

在 `learn-adk-for-beginners\code` 目录下运行：

### 使用 ADK 开发界面 (推荐)

```bash
# 确保在 learn-adk-for-beginners\code 目录下，且虚拟环境已激活
adk web
```

**Windows 用户注意：**
如果遇到 `NotImplementedError` 错误，使用：
```bash
adk web --no-reload
```

**使用步骤：**

1. 打开浏览器访问 `http://localhost:8000`
2. 在左上角下拉菜单选择 `lesson-6-sequential-agent`
3. 在聊天框输入代码需求进行测试

### 使用终端命令

```bash
# 确保在 learn-adk-for-beginners\code 目录下，且虚拟环境已激活
adk run lesson-6-sequential-agent
```

按 `Ctrl+C` 退出。

## 参数说明（SequentialAgent）

- **name**: 工作流名称，用于标识该顺序工作流
- **sub_agents**: 子智能体列表，按列表顺序依次执行（至少 1 个）
- **description**: 对工作流的简要描述（可选，用于可读性和可视化）

补充说明：
- SequentialAgent 本身不使用 LLM；它只负责“按顺序调度”子智能体
- 子智能体共享同一个 `InvocationContext` 与 `session.state`
- 适合“严格按顺序”的流水线处理场景

## 步骤 5: 测试 Sequential Agent

### 📝 测试提示词示例

试试以下代码生成需求：

**简单示例：**
- "Write a Python function to calculate the factorial of a number."
- "Create a function that checks if a string is a palindrome."
- "Write a function to merge two sorted lists."

**复杂示例：**
- "Write a Python class for a simple banking account with deposit and withdraw methods."
- "Create a function that finds the longest common substring between two strings."
- "Write a decorator that measures the execution time of a function."

**中文示例：**
- "编写一个 Python 函数来计算斐波那契数列的第 n 项"
- "创建一个类来管理学生信息（姓名、年龄、成绩）"

### 观察执行流程

在 ADK Web UI 中，你会看到：

1. **Code Writer Agent 执行**
   - 生成初始代码
   - 代码存储到 `state['generated_code']`

2. **Code Reviewer Agent 执行**
   - 读取生成的代码
   - 提供审查意见
   - 意见存储到 `state['review_comments']`

3. **Code Refactorer Agent 执行**
   - 读取原始代码和审查意见
   - 生成改进后的代码
   - 代码存储到 `state['refactored_code']`

## 核心概念总结

### 1. Sequential Agent 特点

- ✅ **确定性执行**：严格按顺序执行，不需要 AI 决策
- ✅ **无需 LLM**：SequentialAgent 本身不使用语言模型
- ✅ **共享上下文**：所有子智能体共享同一个 InvocationContext
- ✅ **数据传递**：通过 `output_key` 和 state 传递数据

### 2. 与 Multi-Agent 的区别

**Lesson 2 的 Multi-Agent (LLM-based delegation):**
- Root Agent 是 LLM Agent
- 使用 AI 智能决策何时委派给哪个 sub-agent
- 执行顺序不固定，取决于用户查询

**Lesson 6 的 Sequential Agent (Workflow-based):**
- SequentialAgent 是 Workflow Agent
- 不使用 LLM，按预定义顺序执行
- 执行顺序固定且可预测

### 3. 数据传递机制

**使用 output_key：**
```python
# Agent A 写入 state
agent_a = Agent(
    output_key="data_a",
    # ...
)

# Agent B 读取 state
agent_b = Agent(
    instruction="{data_a}",  # 从 state 读取
    output_key="data_b",
    # ...
)
```

**State 的作用域：**
- 在同一个 SequentialAgent 的所有子智能体之间共享
- 使用 `{}` 语法在 instruction 中注入 state 值

### 4. 适用场景

**适合使用 SequentialAgent：**
- ✅ 流程固定，必须按特定顺序执行
- ✅ 每一步都依赖前一步的输出
- ✅ 不需要根据内容动态决定流程

**不适合使用 SequentialAgent：**
- ❌ 需要根据用户意图灵活路由
- ❌ 执行顺序不固定
- ❌ 需要跳过某些步骤

## 🎉 恭喜！

你已经成功创建了一个 Sequential Agent 并理解了工作流智能体的概念！

## 参考资源

- [ADK 官方文档 - Sequential Agents](https://google.github.io/adk-docs/agents/workflow-agents/sequential-agents/)
- [ADK 官方文档 - Workflow Agents](https://google.github.io/adk-docs/agents/workflow-agents/)
- [ADK Python API 文档](https://google.github.io/adk-docs/api-reference/python/)
- [ADK GitHub 仓库](https://github.com/google/adk-python)



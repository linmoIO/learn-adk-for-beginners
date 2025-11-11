# Lesson 7: Loop Agent (循环工作流智能体)

## 课程目标

本课程将指导你创建一个 Loop Agent（循环工作流智能体），学习如何：
1. 理解 LoopAgent 的概念和适用场景
2. 创建 LoopAgent 实现迭代处理
3. 实现循环终止机制（exit_loop 工具）
4. 构建文档迭代改进流水线（初稿生成 → 循环审查改进）

## 前置要求

- ✅ 完成 Lesson 0 的环境配置
- ✅ 完成 Lesson 1-6 的课程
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

我们将创建一个**迭代文档改进智能体**，它会：
1. 📝 **初稿生成** - 根据主题生成初始故事/文档
2. 🔄 **循环改进**（重复执行直到完成）：
   - 🔍 **批评家** - 审查文档，提供改进建议
   - ✨ **重构者** - 根据建议改进文档，或在完成时退出循环

这个示例展示了如何使用 LoopAgent 构建需要迭代优化的工作流。

## 什么是 Loop Agent？

### Loop Agent 的特点

**LoopAgent** 会重复执行其子智能体序列，直到满足终止条件：

```python
LoopAgent(
    sub_agents=[Agent1, Agent2],
    max_iterations=5
)
# 执行流程: (Agent1 → Agent2) → (Agent1 → Agent2) → ... (最多5次)
```

**关键特性：**
- ✅ 循环执行子智能体序列
- ✅ 支持 `max_iterations` 限制最大循环次数
- ✅ 可通过 `exit_loop` 工具或 escalate 提前退出
- ✅ 适合需要迭代优化的场景

**适用场景：**
- 迭代改进（代码优化、文档修订）
- 重试机制（API 调用失败重试）
- 质量检查循环（生成 → 检查 → 修正）

### Loop Agent vs Sequential Agent

| 特性 | SequentialAgent | LoopAgent |
|------|----------------|-----------|
| 执行模式 | 顺序执行一次 | 循环执行多次 |
| 终止条件 | 所有子智能体执行完 | max_iterations 或手动退出 |
| 适用场景 | 固定流程 | 迭代优化、重试 |
| 示例 | A → B → C (执行1次) | (A → B) × N次 |

## 步骤 1: 创建项目结构

创建 `lesson-7-loop-agent` 文件夹和必要的文件：

```powershell
# 确保在 learn-adk-for-beginners\code 目录下
# 创建 lesson-7-loop-agent 目录
mkdir lesson-7-loop-agent

# 创建必要的文件
New-Item -Path "lesson-7-loop-agent\__init__.py" -ItemType File
New-Item -Path "lesson-7-loop-agent\agent.py" -ItemType File
```

**项目结构：**
```
learn-adk-for-beginners\code\
├── lesson-7-loop-agent\
│   ├── __init__.py
│   └── agent.py
├── .env
└── requirements.txt
```

## 步骤 2: 理解迭代文档改进流水线

查看 `lesson-7-loop-agent\agent.py`，我们的流水线包含：

### 第一阶段：初稿生成（执行1次）

**Initial Writer Agent**
- 输入：用户提供的主题
- 输出：初始文档草稿（存储到 `state['current_document']`）

### 第二阶段：循环改进（重复执行，最多5次）

**循环内包含两个子智能体：**

1. **Critic Agent（批评家）**
   - 输入：从 `state['current_document']` 读取当前文档
   - 输出：
     - 如果需要改进 → 具体的改进建议
     - 如果已足够好 → 输出确切的完成短语 "No major issues found."
   - 结果存储到 `state['criticism']`

2. **Refiner Agent（重构者）**
   - 输入：从 `state['current_document']` 和 `state['criticism']` 读取
   - 判断：
     - 如果批评是 "No major issues found." → **调用 `exit_loop` 工具退出循环**
     - 否则 → 根据建议改进文档
   - 输出：改进后的文档（覆盖 `state['current_document']`）

### 完整数据流

```
用户输入（主题）
    ↓
[初稿生成] → state['current_document'] = "初稿..."
    ↓
┌─────────── 循环开始 (最多5次) ───────────┐
│                                            │
│  [批评家] 读取 current_document            │
│      ↓                                     │
│  state['criticism'] = "建议..." 或 "完成"  │
│      ↓                                     │
│  [重构者] 读取 current_document + criticism│
│      ↓                                     │
│  如果 criticism == "完成" → 调用 exit_loop │
│  否则 → 改进并更新 current_document        │
│      ↓                                     │
└────────── 返回循环开始或退出 ──────────────┘
    ↓
最终文档输出
```

## 步骤 3: 理解代码结构

### 1. 定义退出循环工具

```python
def exit_loop(tool_context: ToolContext):
    """Call this function ONLY when the critique indicates no further changes are needed,
    signaling the iterative process should end."""
    print(f"  [Tool Call] exit_loop triggered by {tool_context.agent_name}")
    tool_context.actions.escalate = True
    return {}
```

**关键点：**
- `tool_context.actions.escalate = True` → 通知 LoopAgent 退出循环
- 这是 **LoopAgent 提前退出的标准方式**

### 2. 创建循环内的子智能体

```python
# 批评家 - 审查并提供反馈
critic_agent_in_loop = Agent(
    name="critic_agent",
    # ...
    instruction="""
    IF 需要改进: 提供具体建议
    ELSE IF 已足够好: 输出 "No major issues found."
    """,
    output_key=STATE_CRITICISM  # 存储批评意见
)

# 重构者 - 改进或退出
refiner_agent_in_loop = Agent(
    name="refiner_agent",
    # ...
    instruction="""
    IF 批评 == "No major issues found.":
        调用 exit_loop 函数
    ELSE:
        根据建议改进文档
    """,
    tools=[exit_loop],  # 提供退出工具
    output_key=STATE_CURRENT_DOC  # 覆盖文档
)
```

### 3. 创建 LoopAgent

```python
refinement_loop = LoopAgent(
    name="refinement_loop",
    sub_agents=[
        critic_agent_in_loop,
        refiner_agent_in_loop,
    ],
    max_iterations=5  # 最多循环5次
)
```

**关键参数：**
- `sub_agents`: 每次迭代要执行的子智能体列表（按顺序执行）
- `max_iterations`: 最大循环次数（防止无限循环）

**注意事项：**
- LoopAgent **不需要** `model` 参数（它是 Workflow Agent）
- LoopAgent **不需要** `tools` 参数
- LoopAgent **不需要** `instruction` 参数

### 4. 组合成完整流水线

```python
root_agent = SequentialAgent(
    name="iterative_writing_pipeline",
    sub_agents=[
        initial_writer_agent,  # 先生成初稿（执行1次）
        refinement_loop        # 再循环改进（执行N次）
    ],
    description="Writes an initial document and then iteratively refines it."
)
```

这里使用 **SequentialAgent 包裹 LoopAgent**，形成两阶段流程：
1. 第一阶段：生成初稿（执行1次）
2. 第二阶段：循环改进（执行N次）

## 步骤 4: 循环终止机制详解

LoopAgent 有 **两种** 终止方式：

### 方式 1: max_iterations（自动终止）

```python
LoopAgent(
    sub_agents=[...],
    max_iterations=5  # 循环5次后自动停止
)
```

**特点：**
- ✅ 防止无限循环
- ✅ 即使未调用 exit_loop 也会停止
- ⚠️ 可能在未达到理想状态时就停止

### 方式 2: exit_loop 工具（手动终止）

```python
def exit_loop(tool_context: ToolContext):
    tool_context.actions.escalate = True  # 触发退出
    return {}
```

**特点：**
- ✅ 基于条件智能退出
- ✅ 可在任意循环次数时退出
- ✅ 适合质量驱动的场景

### 最佳实践：组合使用

```python
LoopAgent(
    sub_agents=[critic, refiner],  # refiner 持有 exit_loop 工具
    max_iterations=5  # 设置上限，防止意外情况
)
```

- 正常情况：达到质量标准时，通过 `exit_loop` 提前退出
- 异常情况：如果始终未达标，`max_iterations` 保证最终停止

## 步骤 5: 运行 Loop Agent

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
2. 在左上角下拉菜单选择 `lesson-7-loop-agent`
3. 在聊天框输入故事主题进行测试

### 使用终端命令

```bash
# 确保在 learn-adk-for-beginners\code 目录下，且虚拟环境已激活
adk run lesson-7-loop-agent
```

按 `Ctrl+C` 退出。

## 参数说明（LoopAgent）

- **name**: 工作流名称，用于标识该循环工作流
- **sub_agents**: 每次迭代要按顺序执行的子智能体列表（≥ 1 个，不限于 2 个）
- **max_iterations**: 最大循环次数（必填，防止无限循环）
- **description**: 对工作流的简要描述（可选，用于可读性和可视化）

说明：
- `sub_agents` 并非只能有两个；常见“生成-批评”模式使用两个子智能体，但也可以放入 3 个或更多步骤（例如：生成 → 评估 → 改进 → 一致性校验）
- 每一轮迭代都会按 `sub_agents` 的顺序依次执行这些步骤

## 步骤 6: 测试 Loop Agent

### 📝 测试提示词示例

试试以下主题：

**简单主题：**
- "Write a story about a cat"
- "A lonely robot"
- "The last tree on Earth"

**复杂主题：**
- "A time traveler who accidentally changes history"
- "An AI that develops emotions"
- "A detective solving a mystery in a floating city"

**中文主题：**
- "一只会说话的猫"
- "最后一棵树的故事"
- "时间旅行者的冒险"

### 观察执行流程

在 ADK Web UI 中，你会看到：

**第一阶段：初稿生成**
```
[initial_writer_agent] 执行
→ 生成初始故事 (2-4句)
→ 存储到 state['current_document']
```

**第二阶段：循环改进**
```
┌─── 迭代 1 ───┐
│ [critic_agent] 审查文档
│ → 输出: "需要更强的开头" (或其他建议)
│ → 存储到 state['criticism']
│
│ [refiner_agent] 改进文档
│ → 读取建议，改进文档
│ → 更新 state['current_document']
└──────────────┘

┌─── 迭代 2 ───┐
│ [critic_agent] 再次审查
│ → 输出: "角色目标不明确"
│
│ [refiner_agent] 再次改进
│ → 应用建议
└──────────────┘

┌─── 迭代 3 ───┐
│ [critic_agent] 审查
│ → 输出: "No major issues found." ✅
│
│ [refiner_agent] 检测到完成信号
│ → 调用 exit_loop() 
│ → 循环终止！
└──────────────┘

最终输出: 改进后的文档
```

## 核心概念总结

### 1. LoopAgent 的三个关键要素

| 要素 | 说明 | 示例 |
|------|------|------|
| **sub_agents** | 每次迭代执行的智能体列表 | `[critic, refiner]` |
| **max_iterations** | 最大循环次数（防护机制） | `5` |
| **退出机制** | 提前终止的方式 | `exit_loop` 工具 |

### 2. 与其他 Workflow Agent 的对比

| Agent 类型 | 执行模式 | 适用场景 |
|-----------|---------|---------|
| **SequentialAgent** | A → B → C (执行1次) | 固定流程 |
| **LoopAgent** | (A → B) × N次 | 迭代优化 |
| **ParallelAgent** | A ∥ B ∥ C (同时执行) | 并发任务 |

### 3. 循环终止策略

**推荐组合使用：**
```python
LoopAgent(
    sub_agents=[
        quality_checker,      # 检查质量
        improver_or_exiter   # 改进或调用 exit_loop
    ],
    max_iterations=10  # 保底上限
)
```

**决策逻辑：**
- ✅ 优先：通过条件判断（如质量达标）调用 `exit_loop` 退出
- ✅ 保底：`max_iterations` 防止无限循环

### 4. State 在循环中的作用

```python
# 迭代 1
state['current_document'] = "Initial draft..."
state['criticism'] = "Needs improvement..."

# 迭代 2
state['current_document'] = "Improved draft..."  # 被覆盖
state['criticism'] = "Better, but..."            # 被覆盖

# 迭代 3
state['current_document'] = "Final draft"
state['criticism'] = "No major issues found."
```

**关键点：**
- 每次迭代都在 **同一个 state** 上操作
- 使用相同的 `output_key` 会 **覆盖** 之前的值
- 这样可以实现 **逐步改进** 的效果

### 5. 实际应用场景

**适合使用 LoopAgent：**
- ✅ 代码优化：生成代码 → 检查错误 → 修复（循环直到无错误）
- ✅ 数据清洗：读取数据 → 验证 → 修正（循环直到符合规范）
- ✅ 内容创作：生成内容 → 质量检查 → 改进（循环直到满意）
- ✅ API 重试：调用 API → 检查响应 → 重试（循环直到成功）

**不适合使用 LoopAgent：**
- ❌ 不需要重复执行的流程
- ❌ 并发任务（应使用 ParallelAgent）
- ❌ 简单的顺序流程（应使用 SequentialAgent）

## 进阶技巧

### 技巧 1: 动态调整循环次数

虽然 `max_iterations` 是固定的，但可以在早期迭代中通过 `exit_loop` 提前退出：

```python
# 可能在第2次迭代就完成
LoopAgent(
    sub_agents=[critic, refiner],
    max_iterations=10  # 但实际可能只执行2-3次
)
```

### 技巧 2: 在循环中累积信息

```python
# Agent 1: 添加信息到列表
instruction="""
Add new finding to the findings list in state:
{findings}  # 读取现有列表
"""

# Agent 2: 检查是否足够
instruction="""
If findings list has >= 5 items:
    Call exit_loop
"""
```

### 技巧 3: 嵌套 Workflow Agents

```python
# 外层：循环
outer_loop = LoopAgent(
    sub_agents=[
        # 内层：每次迭代执行一个顺序流程
        SequentialAgent(
            sub_agents=[step1, step2, step3]
        ),
        exit_checker
    ],
    max_iterations=5
)
```

## 常见问题解答

### Q1: 如果忘记设置 max_iterations 会怎样？

**A:** LoopAgent **必须** 设置 `max_iterations`，否则会报错。这是强制性的安全机制。

### Q2: 可以在循环中间退出吗？

**A:** 可以！在 **任何** 子智能体中调用 `exit_loop` 工具都会立即退出循环。

### Q3: exit_loop 之后还会执行后续的子智能体吗？

**A:** 不会。一旦 `tool_context.actions.escalate = True` 被设置，LoopAgent 会 **立即终止** 当前迭代并退出循环。

### Q4: 如何知道循环执行了几次？

**A:** 可以在 state 中维护计数器：

```python
# In a sub-agent
instruction="""
Current iteration count: {iteration_count:0}
Increment it by 1 and store back to state.
"""
```

### Q5: LoopAgent 和 while 循环有什么区别？

| 特性 | LoopAgent | while 循环 |
|------|-----------|-----------|
| 执行环境 | Agent 框架内 | 普通 Python 代码 |
| 状态管理 | 自动管理 state | 手动管理变量 |
| 安全性 | 强制 max_iterations | 容易无限循环 |
| AI 集成 | 原生支持 LLM Agents | 需要手动集成 |

## 🎉 恭喜！

你已经成功创建了一个 Loop Agent 并理解了循环工作流的概念！

**你学到了：**
- ✅ LoopAgent 的创建和配置
- ✅ 循环终止机制（max_iterations + exit_loop）
- ✅ 在循环中使用 state 传递和更新数据
- ✅ 组合 SequentialAgent 和 LoopAgent
- ✅ 实际应用：迭代文档改进流水线

## 参考资源

- [ADK 官方文档 - Loop Agents](https://google.github.io/adk-docs/agents/workflow-agents/loop-agents/)
- [ADK 官方文档 - Workflow Agents](https://google.github.io/adk-docs/agents/workflow-agents/)
- [ADK Python API 文档](https://google.github.io/adk-docs/api-reference/python/)
- [ADK GitHub 仓库](https://github.com/google/adk-python)



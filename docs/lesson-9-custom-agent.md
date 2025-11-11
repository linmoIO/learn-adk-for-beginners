# Lesson 9: Custom Agent (自定义智能体)

## 课程目标

本课程将指导你创建一个 Custom Agent（自定义智能体），学习如何：
1. 理解 Custom Agent 的概念和适用场景
2. 通过继承 BaseAgent 实现自定义编排逻辑
3. 在 `_run_async_impl` 方法中实现复杂的控制流
4. 构建自适应故事创作工作流（包含条件分支逻辑）

## 前置要求

- ✅ 完成 Lesson 0 的环境配置
- ✅ 完成 Lesson 1-8 的课程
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

我们将创建一个**自适应故事创作智能体**，它会：
1. 📝 **故事生成** - 根据主题生成初始故事
2. 🔄 **批评-改进循环** - 迭代地审查和改进故事（最多2次）
3. 📊 **后处理检查** - 顺序执行语法检查和语气检查
4. 🎯 **条件重新生成** - 如果语气为负面，则重新生成故事

这个示例展示了如何使用 Custom Agent 实现**超越预定义工作流**的复杂编排逻辑。

## 什么是 Custom Agent？

### Custom Agent vs Workflow Agents

在前面的课程中，我们学习了三种预定义的 Workflow Agents：

| Workflow Agent | 执行模式 | 适用场景 |
|---------------|---------|---------|
| **SequentialAgent** | 固定顺序执行 | 流水线处理 |
| **LoopAgent** | 循环执行直到条件满足 | 迭代优化 |
| **ParallelAgent** | 并发执行所有子智能体 | 独立并行任务 |

这些 Workflow Agents 覆盖了许多常见场景，但当你需要：
- ❌ 基于运行时条件选择不同的执行路径
- ❌ 动态决定调用哪些子智能体
- ❌ 实现复杂的状态管理逻辑
- ❌ 集成外部 API 或数据库调用
- ❌ 创建独特的编排模式

你就需要 **Custom Agent**！

### Custom Agent 的核心特点

**Custom Agent** 通过直接继承 `BaseAgent` 并实现 `_run_async_impl` 方法来提供最大的灵活性：

```python
from google.adk.agents import BaseAgent
from google.adk.common.invocation_context import InvocationContext
from google.adk.events import Event
from typing import AsyncGenerator

class MyCustomAgent(BaseAgent):
    def __init__(self, name: str, sub_agents: list, **kwargs):
        super().__init__(name=name, **kwargs)
        self.sub_agents = sub_agents
    
    async def _run_async_impl(
        self,
        ctx: InvocationContext
    ) -> AsyncGenerator[Event, None]:
        # 你的自定义编排逻辑
        # 完全控制何时、如何调用子智能体
        pass
```

**关键特性：**
- ✅ 完全控制执行流程
- ✅ 可以实现任意条件逻辑（if/elif/else）
- ✅ 可以实现自定义循环逻辑
- ✅ 可以访问和管理 session state
- ✅ 可以集成外部系统
- ✅ 可以组合使用 Workflow Agents

## 步骤 1: 创建项目结构

创建 `lesson-9-custom-agent` 文件夹和必要的文件：

```powershell
# 确保在 learn-adk-for-beginners\code 目录下
# 创建 lesson-9-custom-agent 目录
mkdir lesson-9-custom-agent

# 创建必要的文件
New-Item -Path "lesson-9-custom-agent\__init__.py" -ItemType File
New-Item -Path "lesson-9-custom-agent\agent.py" -ItemType File
```

**项目结构：**
```
learn-adk-for-beginners\code\
├── lesson-9-custom-agent\
│   ├── __init__.py
│   └── agent.py
├── .env
└── env\
```

## 步骤 2: 理解自适应故事工作流

查看 `lesson-9-custom-agent\agent.py`，我们的自定义工作流包含四个阶段：

### 完整工作流图

```
用户输入（主题: topic）
    ↓
┌─────────────────────────────────────────┐
│  Stage 1: 故事生成                       │
│  [StoryGenerator]                        │
│  → state['current_story'] = "初始故事..."│
└──────────────┬──────────────────────────┘
               ↓
        检查故事是否生成成功
               ↓
┌─────────────────────────────────────────┐
│  Stage 2: 批评-改进循环（最多2次迭代）   │
│  ┌────────────────────────────────────┐ │
│  │ [CriticAgent]                      │ │
│  │ → 审查故事，输出批评或"完成"信号     │ │
│  │ → state['criticism']               │ │
│  └────────────┬───────────────────────┘ │
│               ↓                          │
│  ┌────────────────────────────────────┐ │
│  │ [ReviserAgent]                     │ │
│  │ → 如果"完成" → 调用 exit_loop      │ │
│  │ → 否则 → 改进故事                  │ │
│  │ → 更新 state['current_story']      │ │
│  └────────────────────────────────────┘ │
└──────────────┬──────────────────────────┘
               ↓
┌─────────────────────────────────────────┐
│  Stage 3: 后处理检查（顺序执行）         │
│  ┌────────────────────────────────────┐ │
│  │ [GrammarCheckAgent]                │ │
│  │ → state['grammar_suggestions']     │ │
│  └────────────┬───────────────────────┘ │
│               ↓                          │
│  ┌────────────────────────────────────┐ │
│  │ [ToneCheckAgent]                   │ │
│  │ → state['tone_check_result']       │ │
│  │   ("positive"/"negative"/"neutral")│ │
│  └────────────────────────────────────┘ │
└──────────────┬──────────────────────────┘
               ↓
        读取 tone_check_result
               ↓
        ┌─────┴─────┐
        │ 条件判断   │
        └─────┬─────┘
              ↓
    ┌─────────┴─────────┐
    ↓                   ↓
【negative】        【positive/neutral】
    ↓                   ↓
┌─────────────┐   ┌─────────────┐
│  Stage 4:   │   │  Stage 4:   │
│ 重新生成故事 │   │  保持当前   │
│ [Generator] │   │    故事     │
└─────────────┘   └─────────────┘
    ↓                   ↓
    └─────────┬─────────┘
              ↓
          最终输出
```

### 关键特性

**1. 条件检查（Stage 1 → Stage 2）**
```python
# 检查是否成功生成故事
if not current_story or str(current_story).strip() == "":
    print("ERROR: Failed to generate initial story. Aborting.")
    return  # 提前退出
```

**2. 组合 Workflow Agents**
```python
# Stage 2: 使用 LoopAgent
async for event in self.loop_agent.run_async(ctx):
    yield event

# Stage 3: 使用 SequentialAgent
async for event in self.post_processing.run_async(ctx):
    yield event
```

**3. 基于状态的条件分支（Stage 4）**
```python
# 读取状态并做决策
tone_result = ctx.session.state.get(STATE_TONE_RESULT, "").strip().lower()

if tone_result == "negative":
    # 执行路径 A: 重新生成
    async for event in self.story_generator.run_async(ctx):
        yield event
else:
    # 执行路径 B: 保持当前故事
    print("Tone is acceptable. Keeping current story.")
```

## 步骤 3: 理解代码结构

### 3.1 定义子智能体

首先定义所有需要的子智能体（与之前的 Lesson 类似）：

```python
# 1. Story Generator - LLM Agent
story_generator = LlmAgent(
    name="StoryGenerator",
    model=VOLCENGINE_MODEL,
    instruction="...",
    output_key=STATE_CURRENT_STORY
)

# 2. Critic Agent - LLM Agent (inside loop)
critic_agent = LlmAgent(
    name="CriticAgent",
    model=VOLCENGINE_MODEL,
    instruction="...",
    output_key=STATE_CRITICISM
)

# 3. Reviser Agent - LLM Agent (inside loop, with exit_loop tool)
reviser_agent = LlmAgent(
    name="ReviserAgent",
    model=VOLCENGINE_MODEL,
    tools=[exit_loop],
    output_key=STATE_CURRENT_STORY
)

# 4. Loop Agent - Workflow Agent
critic_reviser_loop = LoopAgent(
    name="CriticReviserLoop",
    sub_agents=[critic_agent, reviser_agent],
    max_iterations=2
)

# 5 & 6. Grammar and Tone Check Agents
grammar_check_agent = LlmAgent(...)
tone_check_agent = LlmAgent(...)

# 7. Sequential Post-Processing Agent
post_processing_agent = SequentialAgent(
    name="PostProcessingAgent",
    sub_agents=[grammar_check_agent, tone_check_agent]
)
```

### 3.2 创建 Custom Agent 类

**继承 BaseAgent：**
```python
from google.adk.agents import BaseAgent

class StoryFlowAgent(BaseAgent):
    """Custom agent implementing adaptive story writing workflow."""
    
    def __init__(
        self,
        name: str,
        story_generator: LlmAgent,
        loop_agent: LoopAgent,
        post_processing: SequentialAgent,
        **kwargs
    ):
        super().__init__(name=name, **kwargs)
        # 存储子智能体为实例属性
        self.story_generator = story_generator
        self.loop_agent = loop_agent
        self.post_processing = post_processing
```

**关键点：**
- 必须继承 `BaseAgent`
- 在 `__init__` 中调用 `super().__init__(...)`
- 存储子智能体为实例属性（`self.xxx`）

### 3.3 实现 _run_async_impl 方法

这是 Custom Agent 的核心：

```python
async def _run_async_impl(
    self,
    ctx: InvocationContext
) -> AsyncGenerator[Event, None]:
    """Core custom orchestration logic."""
    
    # Stage 1: Generate initial story
    async for event in self.story_generator.run_async(ctx):
        yield event
    
    # Check if story was generated
    current_story = ctx.session.state.get(STATE_CURRENT_STORY)
    if not current_story or str(current_story).strip() == "":
        print("ERROR: Failed to generate story.")
        return  # Early exit
    
    # Stage 2: Run critic-reviser loop
    async for event in self.loop_agent.run_async(ctx):
        yield event
    
    # Stage 3: Run post-processing
    async for event in self.post_processing.run_async(ctx):
        yield event
    
    # Stage 4: Conditional regeneration
    tone_result = ctx.session.state.get(STATE_TONE_RESULT, "").strip().lower()
    if tone_result == "negative":
        # Regenerate story
        async for event in self.story_generator.run_async(ctx):
            yield event
    else:
        # Keep current story
        print("Tone is acceptable.")
```

**方法签名要点：**
- `async def` - 必须是异步方法
- 参数 `ctx: InvocationContext` - 提供运行时上下文
- 返回类型 `AsyncGenerator[Event, None]` - 生成器，yield 事件
- `yield event` - 将子智能体的事件传递给调用者

**调用子智能体的标准模式：**
```python
async for event in self.some_sub_agent.run_async(ctx):
    yield event
```

### 3.4 访问和管理状态

在 `_run_async_impl` 中，你可以完全访问 session state：

```python
# 读取状态
value = ctx.session.state.get("key_name")
value_with_default = ctx.session.state.get("key_name", "default_value")

# 写入状态（通常通过子智能体的 output_key，但也可以直接写入）
ctx.session.state["key_name"] = "new_value"

# 检查状态
if "key_name" in ctx.session.state:
    # ...
```

### 3.5 实现条件逻辑

Custom Agent 的最大优势是可以实现任意条件逻辑：

```python
# 简单条件
if some_condition:
    async for event in self.agent_a.run_async(ctx):
        yield event
else:
    async for event in self.agent_b.run_async(ctx):
        yield event

# 多路分支
result = ctx.session.state.get("result")
if result == "option_a":
    # Path A
    async for event in self.agent_a.run_async(ctx):
        yield event
elif result == "option_b":
    # Path B
    async for event in self.agent_b.run_async(ctx):
        yield event
else:
    # Default path
    async for event in self.agent_default.run_async(ctx):
        yield event

# 基于多个条件
quality = ctx.session.state.get("quality_score", 0)
tone = ctx.session.state.get("tone")

if quality < 5 and tone == "negative":
    # Needs major revision
    async for event in self.major_revision_agent.run_async(ctx):
        yield event
elif quality < 7:
    # Needs minor revision
    async for event in self.minor_revision_agent.run_async(ctx):
        yield event
else:
    # Good enough
    pass
```

### 3.6 实现自定义循环逻辑

虽然 LoopAgent 已经提供了循环功能，但你也可以在 Custom Agent 中实现自定义循环：

```python
# 自定义循环
max_attempts = 3
attempt = 0

while attempt < max_attempts:
    print(f"Attempt {attempt + 1}/{max_attempts}")
    
    # Run some agent
    async for event in self.some_agent.run_async(ctx):
        yield event
    
    # Check exit condition
    result = ctx.session.state.get("result")
    if result == "success":
        print("Success! Exiting loop.")
        break
    
    attempt += 1

if attempt == max_attempts:
    print("Max attempts reached.")
```

### 3.7 创建根智能体实例

```python
# 实例化你的 Custom Agent
root_agent = StoryFlowAgent(
    name="AdaptiveStoryWorkflow",
    description="Custom agent with adaptive story writing workflow.",
    story_generator=story_generator,
    loop_agent=critic_reviser_loop,
    post_processing=post_processing_agent
)
```

## 步骤 4: 运行 Custom Agent

### 使用 ADK CLI 运行

在 `learn-adk-for-beginners\code` 目录下运行：

```powershell
# 运行 lesson-9-custom-agent 的智能体
adk run lesson-9-custom-agent/agent.py
```

或使用 adk web 界面：

```powershell
# 启动 Web 界面
adk web --no-reload

# 在浏览器中选择 lesson-9-custom-agent
```

### 测试查询

启动 Web 界面后，尝试以下查询：

**简单主题：**
```
Write a story about a brave kitten.
```

**复杂主题：**
```
Write a story about a time traveler who accidentally changes history.
```

**中文主题：**
```
写一个关于勇敢小猫的故事。
```

### 预期执行流程

在终端或 Web 界面中，你会看到：

```
[AdaptiveStoryWorkflow] Starting adaptive story workflow...
[AdaptiveStoryWorkflow] Stage 1: Generating initial story...
[StoryGenerator] ...
[AdaptiveStoryWorkflow] Story generated: Once upon a time...

[AdaptiveStoryWorkflow] Stage 2: Running critic-reviser loop...
  [Iteration 1]
  [CriticAgent] Reviewing...
  [ReviserAgent] Revising...
  [Iteration 2]
  [CriticAgent] Reviewing...
  [ReviserAgent] Story is excellent! Calling exit_loop...
  [Tool Call] exit_loop triggered by ReviserAgent

[AdaptiveStoryWorkflow] Stage 3: Running post-processing checks...
[GrammarCheckAgent] Grammar is good!
[ToneCheckAgent] positive

[AdaptiveStoryWorkflow] Tone check result: positive
[AdaptiveStoryWorkflow] Stage 4: Tone is acceptable. Keeping current story.
[AdaptiveStoryWorkflow] Workflow complete!
```

如果语气是负面的：

```
[AdaptiveStoryWorkflow] Tone check result: negative
[AdaptiveStoryWorkflow] Stage 4: Tone is negative. Regenerating story...
[StoryGenerator] ...
[AdaptiveStoryWorkflow] Story regenerated: ...
[AdaptiveStoryWorkflow] Workflow complete!
```

## 核心概念总结

### 1. Custom Agent vs Workflow Agents

| 特性 | Workflow Agents | Custom Agent |
|------|----------------|--------------|
| 实现方式 | 使用预定义类 | 继承 BaseAgent |
| 控制流 | 固定（顺序/循环/并行） | 完全自定义 |
| 条件逻辑 | 不支持 | 完全支持 |
| 动态决策 | 不支持 | 完全支持 |
| 复杂性 | 简单 | 中等 |
| 灵活性 | 有限 | 最大 |
| 适用场景 | 常见模式 | 独特需求 |

### 2. _run_async_impl 方法的关键要素

| 要素 | 说明 | 示例 |
|------|------|------|
| **方法签名** | 必须是 async def，返回 AsyncGenerator | `async def _run_async_impl(self, ctx) -> AsyncGenerator[Event, None]` |
| **参数 ctx** | InvocationContext，提供运行时上下文 | `ctx.session.state.get("key")` |
| **调用子智能体** | 使用 `run_async(ctx)` 并 yield 事件 | `async for event in self.sub_agent.run_async(ctx): yield event` |
| **访问状态** | 读写 `ctx.session.state` | `ctx.session.state.get("key")` |
| **条件逻辑** | 使用标准 Python if/elif/else | `if condition: ...` |
| **循环逻辑** | 使用标准 Python for/while | `while condition: ...` |
| **提前退出** | 使用 return 语句 | `if error: return` |

### 3. 何时使用 Custom Agent

✅ **适合使用 Custom Agent：**
- 需要基于运行时条件选择不同执行路径
- 需要动态决定调用哪些子智能体
- 需要实现复杂的状态管理逻辑
- 需要集成外部 API、数据库或系统
- 需要实现独特的编排模式（不符合标准 Workflow Agents）

❌ **不适合使用 Custom Agent（应使用 Workflow Agents）：**
- 简单的顺序执行（使用 SequentialAgent）
- 简单的循环执行（使用 LoopAgent）
- 简单的并行执行（使用 ParallelAgent）

### 4. Custom Agent 的设计模式

**模式 1: 条件路由**
```python
async def _run_async_impl(self, ctx):
    # 根据输入选择不同的处理路径
    task_type = ctx.session.state.get("task_type")
    
    if task_type == "analyze":
        async for event in self.analyzer.run_async(ctx):
            yield event
    elif task_type == "generate":
        async for event in self.generator.run_async(ctx):
            yield event
    else:
        async for event in self.default_handler.run_async(ctx):
            yield event
```

**模式 2: 迭代改进与条件退出**
```python
async def _run_async_impl(self, ctx):
    # 生成初始结果
    async for event in self.generator.run_async(ctx):
        yield event
    
    # 迭代改进直到满足条件
    max_iterations = 5
    for i in range(max_iterations):
        async for event in self.evaluator.run_async(ctx):
            yield event
        
        quality = ctx.session.state.get("quality_score")
        if quality >= 0.9:
            break  # 达到目标质量
        
        async for event in self.improver.run_async(ctx):
            yield event
```

**模式 3: 多阶段流水线与条件分支**
```python
async def _run_async_impl(self, ctx):
    # Stage 1: 数据获取
    async for event in self.fetcher.run_async(ctx):
        yield event
    
    # Stage 2: 数据处理
    async for event in self.processor.run_async(ctx):
        yield event
    
    # Stage 3: 条件分支
    data_type = ctx.session.state.get("data_type")
    if data_type == "text":
        async for event in self.text_analyzer.run_async(ctx):
            yield event
    elif data_type == "image":
        async for event in self.image_analyzer.run_async(ctx):
            yield event
    
    # Stage 4: 结果汇总
    async for event in self.summarizer.run_async(ctx):
        yield event
```

**模式 4: 组合 Workflow Agents**
```python
async def _run_async_impl(self, ctx):
    # 使用 ParallelAgent 并发获取数据
    async for event in self.parallel_fetcher.run_async(ctx):
        yield event
    
    # 使用 LoopAgent 迭代处理
    async for event in self.processing_loop.run_async(ctx):
        yield event
    
    # 使用 SequentialAgent 进行后处理
    async for event in self.post_processing.run_async(ctx):
        yield event
    
    # 条件决策
    if ctx.session.state.get("needs_review"):
        async for event in self.reviewer.run_async(ctx):
            yield event
```

## 进阶技巧

### 技巧 1: 错误处理

在 Custom Agent 中实现错误处理：

```python
async def _run_async_impl(self, ctx):
    try:
        async for event in self.risky_agent.run_async(ctx):
            yield event
    except Exception as e:
        print(f"Error occurred: {e}")
        # 使用备用智能体
        async for event in self.fallback_agent.run_async(ctx):
            yield event
```

### 技巧 2: 日志记录

添加详细的日志记录帮助调试：

```python
async def _run_async_impl(self, ctx):
    print(f"[{self.name}] Starting workflow...")
    print(f"[{self.name}] Initial state: {ctx.session.state}")
    
    async for event in self.some_agent.run_async(ctx):
        print(f"[{self.name}] Event from {event.author}: {event.content}")
        yield event
    
    print(f"[{self.name}] State after agent: {ctx.session.state}")
```

### 技巧 3: 动态智能体选择

基于状态动态选择智能体：

```python
async def _run_async_impl(self, ctx):
    # 根据难度选择不同的处理器
    difficulty = ctx.session.state.get("difficulty", "medium")
    
    agent_map = {
        "easy": self.simple_agent,
        "medium": self.standard_agent,
        "hard": self.advanced_agent
    }
    
    selected_agent = agent_map.get(difficulty, self.standard_agent)
    async for event in selected_agent.run_async(ctx):
        yield event
```

### 技巧 4: 集成外部系统

在 Custom Agent 中调用外部 API：

```python
import aiohttp

async def _run_async_impl(self, ctx):
    # 调用 LLM Agent
    async for event in self.llm_agent.run_async(ctx):
        yield event
    
    # 调用外部 API
    result = ctx.session.state.get("result")
    async with aiohttp.ClientSession() as session:
        async with session.post("https://api.example.com/process", json={"data": result}) as resp:
            external_result = await resp.json()
    
    # 存储外部结果
    ctx.session.state["external_result"] = external_result
    
    # 继续处理
    async for event in self.next_agent.run_async(ctx):
        yield event
```

## 最佳实践

### 1. 何时使用 Custom Agent

**应该使用 Custom Agent：**
- ✅ 需要复杂的条件逻辑（if/elif/else）
- ✅ 需要动态决定执行路径
- ✅ 标准 Workflow Agents 无法满足需求
- ✅ 需要集成外部系统
- ✅ 需要实现独特的编排模式

**应该使用 Workflow Agents：**
- ✅ 简单的顺序、循环或并行执行
- ✅ 不需要条件逻辑
- ✅ 执行流程固定且简单

### 2. 代码组织

**推荐结构：**
```python
# 1. 导入和配置
import ...
load_dotenv()

# 2. 定义常量和状态键
STATE_KEY_1 = "key1"
STATE_KEY_2 = "key2"

# 3. 定义工具函数（如果需要）
def some_tool(tool_context: ToolContext):
    ...

# 4. 定义子智能体
sub_agent_1 = LlmAgent(...)
sub_agent_2 = LlmAgent(...)
workflow_agent = LoopAgent(...)

# 5. 定义 Custom Agent 类
class MyCustomAgent(BaseAgent):
    def __init__(self, ...):
        ...
    
    async def _run_async_impl(self, ctx):
        ...
    
    async def _run_live_impl(self, ctx):
        ...

# 6. 创建根智能体实例
root_agent = MyCustomAgent(...)
```

### 3. 状态管理

**良好的状态管理实践：**
```python
# 使用明确的状态键常量
STATE_RESULT = "result"
STATE_QUALITY = "quality_score"

# 提供默认值
value = ctx.session.state.get(STATE_RESULT, "default")

# 检查状态存在
if STATE_RESULT in ctx.session.state:
    # ...

# 清理不再需要的状态
if "temp_data" in ctx.session.state:
    del ctx.session.state["temp_data"]
```

### 4. 事件传递

**始终 yield 子智能体的事件：**
```python
# 正确：传递所有事件
async for event in self.sub_agent.run_async(ctx):
    yield event

# 错误：不传递事件（用户不会看到子智能体的输出）
async for event in self.sub_agent.run_async(ctx):
    pass  # 事件被丢弃
```

### 5. 可选：检查和过滤事件

有时你可能想要检查或过滤事件：

```python
async for event in self.sub_agent.run_async(ctx):
    # 检查事件
    if event.final_response:
        print(f"Final response from {event.author}")
    
    # 可以选择性地修改或过滤
    # 但通常应该 yield 所有事件
    yield event
```

## 常见问题解答

### Q1: Custom Agent 和 LLM Agent 有什么区别？

**A:** 
- **LLM Agent**: 由大语言模型驱动，可以智能调用工具，但本身是一个执行单元
- **Custom Agent**: 是一个编排器，不直接与 LLM 交互，而是控制何时、如何调用其他 agents（包括 LLM Agents）

### Q2: 必须实现 _run_live_impl 吗？

**A:** 如果你不需要支持 live（实时流式）模式，可以简单地抛出 NotImplementedError：

```python
async def _run_live_impl(self, ctx):
    raise NotImplementedError("Live mode not implemented.")
```

### Q3: 可以在 Custom Agent 中调用另一个 Custom Agent 吗？

**A:** 可以！Custom Agent 本身也是 BaseAgent 的子类，可以像调用其他 agent 一样调用：

```python
async for event in self.other_custom_agent.run_async(ctx):
    yield event
```

### Q4: 如何在 Custom Agent 中实现并发？

**A:** 使用 ParallelAgent 或 Python 的 asyncio 库：

```python
import asyncio

async def _run_async_impl(self, ctx):
    # 方式 1: 使用 ParallelAgent（推荐）
    async for event in self.parallel_agent.run_async(ctx):
        yield event
    
    # 方式 2: 使用 asyncio.gather（高级）
    results = await asyncio.gather(
        self.agent1.run_async(ctx),
        self.agent2.run_async(ctx)
    )
    for result in results:
        async for event in result:
            yield event
```

### Q5: Custom Agent 的性能如何？

**A:** Custom Agent 本身的开销极小（几乎没有），性能主要取决于：
- 你调用的子智能体数量和类型
- 条件逻辑的复杂度
- 外部 API 调用（如果有）

### Q6: 可以在运行时修改子智能体吗？

**A:** 可以，因为子智能体存储为实例属性：

```python
async def _run_async_impl(self, ctx):
    # 根据条件修改子智能体配置
    if some_condition:
        # 创建新的临时智能体
        temp_agent = LlmAgent(
            name="TempAgent",
            model=self.model,
            instruction="Special instruction..."
        )
        async for event in temp_agent.run_async(ctx):
            yield event
    else:
        async for event in self.default_agent.run_async(ctx):
            yield event
```

## 🎉 恭喜！

你已经成功创建了一个 Custom Agent 并掌握了自定义编排逻辑的精髓！

**你学到了：**
- ✅ Custom Agent 的概念和适用场景
- ✅ 通过继承 BaseAgent 创建自定义智能体
- ✅ 实现 `_run_async_impl` 方法定义编排逻辑
- ✅ 在自定义智能体中实现条件分支
- ✅ 组合使用 Workflow Agents 和自定义逻辑
- ✅ 访问和管理 session state
- ✅ 实际应用：自适应故事创作工作流

**完整的 ADK Agent 体系：**
- Lesson 1-5: **LLM Agents** - AI 驱动的智能体
- Lesson 6: **SequentialAgent** - 顺序工作流
- Lesson 7: **LoopAgent** - 循环工作流
- Lesson 8: **ParallelAgent** - 并行工作流
- Lesson 9: **Custom Agent** - 完全自定义编排 🎯

## 参考资料

- [ADK 官方文档 - Custom Agents](https://google.github.io/adk-docs/agents/custom-agents/)
- [ADK 官方文档 - BaseAgent API](https://google.github.io/adk-docs/api-reference/python/)
- [ADK 官方文档 - InvocationContext](https://google.github.io/adk-docs/context/)
- [ADK GitHub 仓库](https://github.com/google/adk-python)

## 下一步

现在你已经掌握了 ADK 的所有核心 Agent 类型！可以：
- 🔧 尝试修改 Custom Agent 添加更多条件逻辑
- 🎨 创建自己的 Custom Agent 实现独特的工作流
- 📚 探索 ADK 的其他高级功能（Callbacks, Events, Memory 等）
- 🚀 将你的 Agent 部署到生产环境（参考 Deploy 文档）



# Lesson 10: Multi-Agent System (多智能体系统)

## 课程目标

本课程将指导你全面理解 ADK 多智能体系统，学习如何：
1. 掌握 ADK 多智能体组合原语（层次结构、工作流编排、交互通信）
2. 了解常见的多智能体模式（协调者、流水线、并行、层次化等）
3. 实现 Human-in-the-Loop（人在回路）审批工作流
4. 综合运用前面课程学到的 Workflow Agents 知识

## 前置要求

- ✅ 完成 Lesson 0 的环境配置
- ✅ 完成 Lesson 1-9 的课程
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

本课程是 ADK 多智能体系统的总结课，我们将：
1. 📚 **系统学习**多智能体组合原语和常见模式
2. 💼 **实践演示** Human-in-the-Loop 审批工作流
3. 🔗 **综合应用**前面学习的 SequentialAgent、LoopAgent、ParallelAgent

这个示例展示了如何构建需要人工审批的工作流，是实际应用中常见的场景。

## 第一部分：ADK 多智能体组合原语

参考：`https://google.github.io/adk-docs/agents/multi-agents/`

### 1.1 Agent Hierarchy（智能体层次结构）

**核心概念：**
- 通过 `sub_agents=[...]` 建立父子关系
- 框架自动设置每个子智能体的 `parent_agent` 属性
- 单父规则：一个 Agent 实例只能属于一个父 Agent
- 可通过 `agent.parent_agent` 访问父智能体，通过 `agent.find_agent(name)` 查找后代

**示例代码：**

```python
from google.adk.agents import LlmAgent

# 创建子智能体
greeter = LlmAgent(name="Greeter", model=VOLCENGINE_MODEL)
task_doer = LlmAgent(name="TaskDoer", model=VOLCENGINE_MODEL)

# 创建父智能体并建立层次关系
coordinator = LlmAgent(
    name="Coordinator",
    model=VOLCENGINE_MODEL,
    description="Coordinates greetings and tasks.",
    sub_agents=[greeter, task_doer],  # 指定子智能体
)
# 框架自动设置: greeter.parent_agent == coordinator
```

**单父规则说明：**

如果需要在多个父 Agent 中使用相同配置的智能体，应分别创建独立实例：

```python
# ❌ 错误：同一实例不能有多个父 Agent
shared = LlmAgent(name="Shared", model=VOLCENGINE_MODEL)
parent1 = LlmAgent(name="P1", sub_agents=[shared])  # OK
parent2 = LlmAgent(name="P2", sub_agents=[shared])  # Error!

# ✅ 正确：创建独立实例
shared1 = LlmAgent(name="Shared", model=VOLCENGINE_MODEL)
shared2 = LlmAgent(name="Shared", model=VOLCENGINE_MODEL)
parent1 = LlmAgent(name="P1", sub_agents=[shared1])
parent2 = LlmAgent(name="P2", sub_agents=[shared2])
```

### 1.2 Workflow Agents as Orchestrators（工作流智能体作为编排器）

ADK 提供三种内置工作流智能体：

| Workflow Agent | 执行模式 | 适用场景 | 参考课程 |
|---------------|---------|---------|----------|
| `SequentialAgent` | 顺序执行 | 流水线处理、步骤依赖 | Lesson 6 |
| `LoopAgent` | 循环执行 | 迭代改进、质量检查 | Lesson 7 |
| `ParallelAgent` | 并发执行 | 独立任务、提高效率 | Lesson 8 |

**示例代码：**

```python
from google.adk.agents import SequentialAgent, LoopAgent, ParallelAgent

# 顺序执行：步骤1 → 步骤2 → 步骤3
sequential = SequentialAgent(
    name="Pipeline",
    sub_agents=[step1, step2, step3]
)

# 循环执行：(生成器 → 检查器) × 最多3次
loop = LoopAgent(
    name="Refinement",
    sub_agents=[generator, checker],
    max_iterations=3
)

# 并发执行：工作者A、B、C 同时运行
parallel = ParallelAgent(
    name="FanOut",
    sub_agents=[worker_a, worker_b, worker_c]
)
```

### 1.3 交互与通信机制（Interaction & Communication Mechanisms）

#### a) Shared Session State（共享会话状态）

所有子智能体通过 `session.state` 共享数据：

```python
# 在 Custom Agent 中读写 state
value = ctx.session.state.get("key", "default")
ctx.session.state["key"] = "new_value"

# LLM Agent 通过 output_key 自动写入 state
worker = LlmAgent(
    name="Worker",
    model=VOLCENGINE_MODEL,
    output_key="result_key"  # 结果自动存入 state["result_key"]
)
```

#### b) LLM-Driven Delegation（LLM 驱动的委派）

Root Agent 基于子智能体的 `description` 自动路由请求：

```python
# 子智能体有清晰的 description
specialist = LlmAgent(
    name="Specialist",
    model=VOLCENGINE_MODEL,
    description="Handles specific type X requests."
)

# Root Agent 根据 description 自动委派
router = LlmAgent(
    name="Router",
    model=VOLCENGINE_MODEL,
    description="Analyzes user intent and delegates to specialists.",
    sub_agents=[specialist]
)
```

#### c) Explicit Invocation（显式调用）

**方式1：使用 AgentTool 将 Agent 包装为工具**

```python
from google.adk.tools.agent_tool import AgentTool

# 将 Agent 包装为工具
helper = LlmAgent(name="Helper", model=VOLCENGINE_MODEL)
helper_tool = AgentTool(agent=helper)

# 在另一个 Agent 中使用
caller = LlmAgent(
    name="Caller",
    model=VOLCENGINE_MODEL,
    tools=[helper_tool]
)
```

**方式2：使用 transfer_to_agent 显式移交**

```python
from google.adk.tools.transfer_to_agent_tool import transfer_to_agent

def escalate_to_expert(tool_context):
    """Explicitly transfer to expert agent."""
    transfer_to_agent(agent_name="ExpertAgent", tool_context=tool_context)
```

## 第二部分：常见多智能体模式

### 模式概览

| 模式 | 说明 | 典型结构 |
|------|------|---------|
| **Coordinator/Dispatcher** | 中央路由协调 | Root Agent + 多个专门子 Agent |
| **Sequential Pipeline** | 串行流水线 | A → B → C |
| **Parallel Fan-Out/Gather** | 并行扇出/汇聚 | A、B、C 并发 → 聚合 |
| **Hierarchical Task Decomposition** | 层次化任务分解 | 多层父子结构 |
| **Review/Critique (Generator-Critic)** | 生成-批评 | 生成器 ↔ 批评家 循环 |
| **Iterative Refinement** | 迭代改进 | 评估 → 改进 循环 |
| **Human-in-the-Loop** | 人在回路 | 准备 → 人审 → 处理 |

### 模式代码示例

（略）保留模式清单即可，具体实现见前面各 Lesson 与本课示例。

## 第三部分：实践示例 - Human-in-the-Loop 审批工作流

### 步骤 1: 创建项目结构

项目结构已创建：

```
learn-adk-for-beginners\code\
├── lesson-10-multi-agent\
│   ├── __init__.py
│   └── agent.py
├── .env
└── env\
```

### 步骤 2: 理解工作流设计

我们将实现一个审批工作流，模拟企业中常见的人工审批场景：

```
HumanApprovalWorkflow (SequentialAgent)
    ↓
    ├─→ PrepareApproval (LlmAgent)
    │   - 解析用户输入
    │   - 提取 amount 和 reason
    │   - 输出 JSON → state['approval_request']
    │
    ├─→ RequestHumanApproval (LlmAgent)
    │   - 读取 state['approval_request']
    │   - 调用 external_approval_tool(amount, reason)
    │   - 输出 "approved" / "rejected" → state['human_decision']
    │
    └─→ ProcessDecision (LlmAgent)
        - 读取 state['human_decision']
        - 根据结果反馈给用户（中文）
```

**数据流：**
```
用户输入: "申请报销 500 元差旅费用"
    ↓
state['approval_request'] = '{"amount": 500, "reason": "travel"}'
    ↓
external_approval_tool(500, "travel") → "approved"
    ↓
state['human_decision'] = "approved"
    ↓
最终输出: "您的申请已通过，金额：500元，原因：差旅费用。请继续后续报销流程。"
```

### 步骤 3: 理解代码实现

#### 3.1 状态键定义

```python
STATE_APPROVAL_REQUEST = "approval_request"  # JSON 字符串
STATE_HUMAN_DECISION = "human_decision"      # "approved" | "rejected"
```

#### 3.2 外部审批工具（Mock 实现）

```python
def external_approval_tool(amount: float, reason: str) -> str:
    """
    Simulates human approval by returning a decision.
    
    In production, this would:
    1. Send request to external approval system
    2. Wait for human decision
    3. Return the decision
    
    Mock policy: amount <= 1000 → approved, else → rejected
    """
    try:
        amt = float(amount)
        _ = reason.strip()  # Ensure reason is used
        return "approved" if amt <= 1000 else "rejected"
    except (ValueError, TypeError, AttributeError):
        return "rejected"
```

（Mock 已足够演示；生产对接请按需集成审批系统并返回真实决策。）

#### 3.3 准备审批智能体

```python
prepare_request = LlmAgent(
    name="PrepareApproval",
    model=VOLCENGINE_MODEL,
    description="Prepares approval request from user input",
    instruction=(
        "Extract 'amount' (number) and 'reason' (text) from user message. "
        "Output ONLY a compact JSON: {\"amount\": number, \"reason\": \"text\"}"
    ),
    output_key=STATE_APPROVAL_REQUEST
)
```

#### 3.4 请求审批智能体

```python
request_approval = LlmAgent(
    name="RequestHumanApproval",
    model=VOLCENGINE_MODEL,
    description="Requests human approval via tool",
    instruction=(
        "Input JSON below: {approval_request}. "
        "Call 'external_approval_tool' with (amount, reason). "
        "Output ONLY the decision: 'approved' or 'rejected'."
    ),
    tools=[external_approval_tool],
    output_key=STATE_HUMAN_DECISION
)
```

#### 3.5 处理决策智能体

```python
process_decision = LlmAgent(
    name="ProcessDecision",
    model=VOLCENGINE_MODEL,
    description="Processes decision and informs user",
    instruction=(
        "Decision: {human_decision}. "
        "If 'approved': inform user and state next steps. "
        "If 'rejected': inform user and suggest alternatives. "
        "Answer in Chinese."
    )
)
```

#### 3.6 组合为顺序工作流

```python
root_agent = SequentialAgent(
    name="HumanApprovalWorkflow",
    description="Sequential approval workflow",
    sub_agents=[
        prepare_request,
        request_approval,
        process_decision,
    ]
)
```

### 步骤 4: 运行工作流

在 `learn-adk-for-beginners\code` 目录下运行：

#### 使用 ADK 开发界面 (推荐)

```powershell
# 启动 Web 界面
adk web --no-reload
```

**使用步骤：**
1. 打开浏览器访问 `http://localhost:8000`
2. 在左上角下拉菜单选择 `lesson-10-multi-agent`
3. 在聊天框输入审批请求进行测试

#### 使用终端命令

```powershell
adk run lesson-10-multi-agent/agent.py
```

按 `Ctrl+C` 退出。

### 步骤 5: 测试工作流

#### 📝 测试提示词示例

**测试场景1：小额审批（应通过）**
- "申请报销 500 元差旅费用"
- "需要审批 800 元的办公用品采购"
- "申请 300 USD 的培训费用"

**测试场景2：大额审批（应拒绝）**
- "申请 2000 USD 办公设备采购审批"
- "需要批准 5000 元的市场推广费用"
- "申请 1500 元的团建活动经费"

**测试场景3：边界值**
- "申请报销 1000 元差旅费用"（恰好通过）
- "申请 1001 元的采购审批"（应拒绝）

#### 观察执行过程

在 ADK Web UI 中，你会看到：

```
[PrepareApproval] 执行
→ 提取: {"amount": 500, "reason": "travel"}
→ 存入 state['approval_request']

[RequestHumanApproval] 执行
→ 读取 state['approval_request']
→ 调用 external_approval_tool(500, "travel")
→ 工具返回: "approved"
→ 存入 state['human_decision']

[ProcessDecision] 执行
→ 读取 state['human_decision'] = "approved"
→ 输出中文反馈
```

**预期输出示例：**
```
您的申请已通过！
审批金额：500 元
申请原因：差旅费用
下一步：请填写报销单并提交财务部门审核。
```

## 核心概念总结

### 1. 多智能体系统的优势

| 优势 | 说明 |
|------|------|
| **模块化** | 每个 Agent 职责清晰，易于维护 |
| **专业化** | Agent 专注于特定任务，提高质量 |
| **可重用性** | Agent 可在多个系统中复用 |
| **可扩展性** | 易于添加新的专门 Agent |
| **结构化控制流** | 使用 Workflow Agents 定义执行流程 |

### 2. 组合原语对比

| 原语 | 作用 | 使用场景 |
|------|------|---------|
| **Agent Hierarchy** | 建立父子关系 | 所有多智能体系统 |
| **Workflow Agents** | 控制执行流程 | 需要固定流程的场景 |
| **Session State** | 共享数据 | Agent 间数据传递 |
| **LLM-Driven Delegation** | 智能路由 | 需要灵活委派的场景 |
| **Explicit Invocation** | 显式调用 | 需要精确控制的场景 |

### 3. 选择合适的模式（简）
Human-in-the-Loop：需要人工审批/确认；Sequential：有依赖的固定流程；Parallel：独立并发；Loop：迭代改进。

### 4. 最佳实践（简）
保持清晰的 description、明确的状态键常量、必要的错误处理。

## 常见问题解答

### Q1: 一个 Agent 实例为什么只能属于一个父 Agent？

**A:** 这是 ADK 的单父规则（Single Parent Rule）。原因包括：
- **避免歧义**：如果一个 Agent 有多个父，`parent_agent` 属性无法明确
- **简化管理**：清晰的层次结构易于理解和维护
- **解决方案**：需要在多处使用时，创建配置相同的独立实例

### Q2: LoopAgent 的 sub_agents 必须是两个吗？

**A:** 不是。`sub_agents` 可以是任意数量（≥1）：
- 1个：简单的重复执行
- 2个：常见的"生成-批评"模式
- 3个以上：复杂的多步迭代（如"生成 → 评估 → 改进 → 验证"）

（其余常见问题略，聚焦本课两点：单父规则与 sub_agents 数量。）

## 🎉 恭喜！

你已经完成了 ADK 多智能体系统的学习，并实现了 Human-in-the-Loop 工作流！

**你学到了：**
- ✅ ADK 多智能体组合原语（层次、工作流、通信）
- ✅ 7种常见多智能体模式
- ✅ Human-in-the-Loop 实践应用
- ✅ 如何选择和组合不同的模式
- ✅ 多智能体系统的最佳实践

**完整的 ADK 学习路径：**
- Lesson 1: Multi-tool Agent - 工具使用基础
- Lesson 2: Agent Team - 多智能体协作
- Lesson 6: SequentialAgent - 顺序工作流
- Lesson 7: LoopAgent - 循环工作流
- Lesson 8: ParallelAgent - 并行工作流
- Lesson 9: Custom Agent - 自定义编排
- **Lesson 10: Multi-Agent System - 多智能体系统总结** 🎯

## 参考资料

- [ADK 官方文档 - Multi-Agent Systems](https://google.github.io/adk-docs/agents/multi-agents/)
- [ADK 官方文档 - Agent Team Tutorial](https://google.github.io/adk-docs/tutorials/agent-team/)
- [ADK 官方文档 - Workflow Agents](https://google.github.io/adk-docs/agents/workflow-agents/)
- [ADK Python API 文档](https://google.github.io/adk-docs/api-reference/python/)
- [ADK GitHub 仓库](https://github.com/google/adk-python)

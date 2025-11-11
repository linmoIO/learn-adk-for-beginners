# Lesson 5: LLM Agent 深度配置

## 课程目标

本课程将深入探讨 LLM Agent 的核心配置，学习如何：
1. 定义 Agent 的身份和目标 (Identity & Purpose)
2. 编写有效的指令 (Instructions)
3. 配置生成参数 (Generate Content Config)
4. 结构化输入输出 (Input/Output Schema)
5. 状态管理 (Output Key)

## 前置要求

- ✅ 完成 Lesson 0-4
- ✅ 理解 Agent、Tool 和 Runner 的基本概念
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

## 官方文档参考

本课程严格遵循官方文档：
- **主要参考**: https://google.github.io/adk-docs/agents/llm-agents/

## 课程概述

LLM Agent 是 ADK 的核心组件，它利用大型语言模型 (LLM) 进行推理、理解自然语言、做出决策、生成响应并与工具交互。

与遵循预定义执行路径的工作流 Agent (Workflow Agents) 不同，**LLM Agent 的行为是非确定性的**。它使用 LLM 来解释指令和上下文，动态决定如何继续、使用哪些工具或是否转移控制权给其他 Agent。

## LLM Agent 核心配置

### 1. 定义 Agent 的身份和目标

每个 Agent 都需要明确的身份标识：

```python
from google.adk.agents import Agent
from google.adk.models.lite_llm import LiteLlm

agent = Agent(
    # 必需：唯一标识符
    name="capital_agent",
    
    # 可选但推荐：在多 Agent 系统中用于路由决策
    description="Answers questions about capital cities of countries.",
    
    # 必需：底层 LLM 模型
    model=LiteLlm(
        model="volcengine/your-endpoint-id",
        temperature=0.7,
    ),
)
```

**关键参数说明：**

- `name` (必需): 唯一字符串标识符
  - 在多 Agent 系统中用于引用和委托
  - 选择描述性名称，如 `customer_support_router`
  - 避免使用保留名称如 `user`

- `description` (可选，多 Agent 推荐): 简洁的能力摘要
  - 供其他 LLM Agent 判断是否应将任务路由到此 Agent
  - 需要足够具体以区分其他 Agent

- `model` (必需): 指定底层 LLM
  - 如 `"gemini-2.0-flash"` (使用 Gemini)
  - 或 `"volcengine/endpoint-id"` (使用 LiteLLM)
  - 影响 Agent 的能力、成本和性能

### 2. 指导 Agent：指令 (instruction)

`instruction` 参数是塑造 LLM Agent 行为的**最关键参数**：

```python
agent = Agent(
    name="capital_agent",
    model=LiteLlm(model="volcengine/endpoint-id", temperature=0.7),
    
    instruction="""You are a helpful geography assistant specializing in capital cities.

Your task:
1. Identify the country name from the user's query.
2. Use the 'get_capital_city' tool to find the capital.
3. Respond clearly and conversationally to the user.

Examples:
- User: "What's the capital of France?"
- You: "The capital of France is Paris."

Be friendly and informative. Answer in Chinese when user asks in Chinese.""",
    
    tools=[get_capital_city],
)
```

**有效指令的编写技巧：**

1. **清晰具体**：避免歧义，明确说明期望的行为和结果
2. **使用 Markdown**：对复杂指令使用标题、列表等提高可读性
3. **提供示例 (Few-Shot)**：为复杂任务或特定输出格式提供示例
4. **指导工具使用**：不仅列出工具，还要说明何时、为何使用它们

**动态指令（使用状态变量）：**

```python
instruction = """You are a personalized assistant.

User Preferences (from state):
- Language preference: {language_preference?}
- Detail level: {detail_level?}

Note: {var?} syntax means "use if exists, otherwise ignore."
"""
```

- `{var}`: 插入名为 `var` 的状态变量值
- `{artifact.var}`: 插入名为 `var` 的 artifact 文本内容
- `{var?}`: 如果变量不存在，忽略错误（可选变量）

### 3. 装备 Agent：工具 (tools)

工具赋予 Agent 执行操作的能力：

```python
def get_capital_city(country: str) -> str:
    """Retrieves the capital city of a given country.
    
    Args:
        country (str): The country name.
    
    Returns:
        str: The capital city name.
    """
    capitals = {
        "france": "Paris",
        "japan": "Tokyo",
        "canada": "Ottawa",
    }
    return capitals.get(country.lower(), f"Sorry, I don't know the capital of {country}.")

agent = Agent(
    name="capital_agent",
    model=...,
    instruction=...,
    tools=[get_capital_city],  # List of tool functions
)
```

**工具使用要点：**
- 工具是普通的 Python 函数
- 必须有清晰的 docstring（LLM 会读取它来理解工具用途）
- 在 `instruction` 中指导 Agent 何时使用工具
- 可以提供多个工具，LLM 会根据指令选择使用

### 4. 高级配置：生成内容配置 (generate_content_config)

控制 LLM 生成行为：

```python
from google.genai.types import GenerateContentConfig

agent = Agent(
    name="precise_agent",
    model=LiteLlm(model="volcengine/endpoint-id", temperature=0.3),
    instruction=...,
    tools=...,
    
    # 高级生成配置
    generate_content_config=GenerateContentConfig(
        temperature=0.3,       # 覆盖 model 的 temperature，更确定性的输出
        max_output_tokens=150, # 限制响应长度
        top_p=0.8,            # Nucleus 采样参数
        top_k=20,             # Top-k 采样参数
    ),
)
```

**关键参数：**

- `temperature` (0.0-1.0): 控制随机性
  - `0.0`: 最确定性，一致的响应
  - `0.5`: 平衡创造性和一致性
  - `1.0`: 最有创造性，响应多样化

- `max_output_tokens`: 限制生成的 token 数量（控制响应长度）

- `top_p`: Nucleus 采样（通常 0.8-0.95）

- `top_k`: Top-k 采样（限制候选 token 数量）

### 5. 结构化数据 (input_schema, output_schema, output_key)

#### Input Schema（输入结构）

约束 Agent 期望的输入格式。根据[官方文档](https://google.github.io/adk-docs/agents/llm-agents/)，**Python ADK 使用 Pydantic BaseModel**：

```python
from pydantic import BaseModel, Field

class CountryInput(BaseModel):
    """Input schema for country queries."""
    country: str = Field(description="The country name")

agent = Agent(
    name="structured_agent",
    model=...,
    instruction=...,
    tools=...,
    input_schema=CountryInput,  # 期望结构化输入（Pydantic BaseModel）
)
```

#### Output Schema（输出结构）

强制 Agent 返回特定 JSON 格式。根据[官方文档](https://google.github.io/adk-docs/agents/llm-agents/)，**Python ADK 使用 Pydantic BaseModel**：

```python
from pydantic import BaseModel, Field

class CapitalInfo(BaseModel):
    """Structured output for capital info."""
    country: str = Field(description="Country name")
    capital: str = Field(description="Capital city")
    confidence: str = Field(description="high, medium, or low")

agent = Agent(
    name="structured_output_agent",
    model=...,
    instruction="Return JSON matching the output schema format.",
    # tools=...,  # Cannot use tools effectively with output_schema
    output_schema=CapitalInfo,  # 强制 JSON 输出（Pydantic BaseModel）
)
```

**重要提示：** 根据[官方文档](https://google.github.io/adk-docs/agents/llm-agents/)，当使用 `output_schema` 时，Agent 会被强制以 JSON 格式响应，**这会阻止工具使用**！

官方示例中明确展示：
- **Agent 1**: 使用 `tools` + `input_schema` + `output_key` ✅
- **Agent 2**: 使用 `output_schema` + `input_schema` + `output_key`（**无 tools**）✅

如果需要同时使用工具和结构化输出，应通过 `instruction` 引导 JSON 格式，而不使用 `output_schema`。

#### Output Key（状态管理）

将 Agent 的最终响应存储到会话状态：

```python
agent = Agent(
    name="stateful_agent",
    model=...,
    instruction=...,
    tools=...,
    output_key="last_response",  # 结果将存储在 state["last_response"]
)
```

**用途：**
- 在多轮对话中保持上下文
- 供其他 Agent 或后续调用访问
- 可用于分析或日志记录

## 实践：文件结构

Lesson 5 代码已准备好，文件结构如下：

```
lesson-5-llm-agent/
├── __init__.py                 # 包初始化
├── agent.py                    # 5 个 Agent：4个专业Agent + 1个Coordinator
│                                # - root_agent (Coordinator) 智能路由
│                                # - basic_capital_agent
│                                # - configured_capital_agent
│                                # - structured_capital_agent
│                                # - stateful_capital_agent
└── advanced_example.py         # 可独立运行的高级特性演示脚本
```

## Agent 配置详解

## 步骤 1: 基础 Agent 配置

在 `lesson-5-llm-agent/agent.py` 中，我们定义了 4 个 Agent，每个展示不同特性：

### Agent 1: Basic Capital Agent

展示核心配置：`name`, `description`, `model`, `instruction`, `tools`

```python
basic_capital_agent = Agent(
    name="basic_capital_agent",
    description="Answers user questions about the capital city of a given country.",
    model=LiteLlm(model=f"volcengine/{endpoint_id}", temperature=0.7),
    instruction="""You are a helpful geography assistant...
Use the 'get_capital_city' tool to find capitals.
Respond clearly and conversationally.""",
    tools=[get_capital_city],
)
```

### Agent 2: Configured Capital Agent

展示：`generate_content_config` 控制生成行为

```python
configured_capital_agent = Agent(
    name="configured_capital_agent",
    description="Capital city agent with controlled generation parameters.",
    model=LiteLlm(model=f"volcengine/{endpoint_id}", temperature=0.3),
    instruction="""You are a precise geography assistant...""",
    tools=[get_capital_city],
    generate_content_config=GenerateContentConfig(
        temperature=0.3,       # 更确定性
        max_output_tokens=150, # 简洁响应
        top_p=0.8,
        top_k=20,
    ),
)
```

### Agent 3: Structured Capital Agent (使用 output_schema)

展示：`input_schema`, `output_schema`, `output_key` 结构化数据

**重要提示**：根据[官方文档](https://google.github.io/adk-docs/agents/llm-agents/)，**使用 `output_schema` 会阻止工具使用**。因此此 Agent 不使用工具，而是依赖 LLM 的内置知识。

```python
from pydantic import BaseModel, Field

class CountryInput(BaseModel):
    country: str = Field(description="The country to get information about.")

class CapitalInfo(BaseModel):
    country: str = Field(description="The country name")
    capital: str = Field(description="The capital city")
    confidence: str = Field(description="Confidence level: high, medium, or low")

structured_capital_agent = Agent(
    name="structured_capital_agent",
    description="Returns capital information in structured JSON format using LLM knowledge.",
    model=LiteLlm(model=f"volcengine/{endpoint_id}", temperature=0.5),
    instruction="""You are a geography data provider.
Respond ONLY with a JSON object matching the exact output schema.
Use your built-in knowledge to determine the capital and assess confidence.""",
    
    # 不使用工具 - output_schema 会阻止工具使用
    input_schema=CountryInput,  # Pydantic BaseModel
    output_schema=CapitalInfo,  # Pydantic BaseModel
    output_key="capital_info",
)
```

### Agent 4: Stateful Capital Agent

展示：`output_key` 用于状态管理（无 output_schema）

```python
stateful_capital_agent = Agent(
    name="stateful_capital_agent",
    description="Stores capital city responses in session state.",
    model=LiteLlm(model=f"volcengine/{endpoint_id}", temperature=0.7),
    instruction="""You are a friendly geography assistant...""",
    tools=[get_capital_city],
    output_key="last_capital_response",  # 存储响应
)
```

## 步骤 2: 运行 Agent

在 `learn-adk-for-beginners\code` 目录下运行：

### 方法 1: 使用 ADK 开发界面 (推荐)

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
2. 在左上角下拉菜单选择 `lesson-5-llm-agent`
3. 开始对话！Lesson-5 使用了智能路由的 **Coordinator Agent**，它会根据您的查询自动选择最合适的 sub-agent

**明确指定 Agent：**

您需要明确指定使用哪个 Agent：

- **Agent 1** (基础 Agent) → `basic_capital_agent`
  - 说明："Use agent 1" 或 "basic agent"
  - 示例："Use agent 1: What is the capital of France?"
  
- **Agent 2** (精确配置) → `configured_capital_agent`
  - 说明："Use agent 2" 或 "configured agent"
  - 示例："Use agent 2: Canada's capital?"
  
- **Agent 3** (结构化输出) → `structured_capital_agent`
  - 说明："Use agent 3" 或 "structured agent"
  - 示例："Use agent 3: {"country": "Germany"}"
  
- **Agent 4** (状态管理) → `stateful_capital_agent`
  - 说明："Use agent 4" 或 "stateful agent"
  - 示例："Use agent 4: Spain's capital?"

### 方法 2: 使用终端命令

```bash
# 确保在 learn-adk-for-beginners\code 目录下，且虚拟环境已激活
adk run lesson-5-llm-agent
```

按 `Ctrl+C` 退出。

## 步骤 3: 测试不同的 Agent 配置

### 📝 智能对话测试示例

#### 🌟 首先，了解系统能力

**输入**：
```
你好，能告诉我你有什么能力吗？
```

**预期响应**：
```
你好！我是 Lesson 5 协调员。我管理着 4 个专业的首都查询 Agent，每个都展示不同的配置：

1️⃣ 基础 Agent (basic_capital_agent)
   - 特点：使用工具，对话式响应
   - 使用方式：说 'use agent 1' 或 'basic agent'
   - 示例："Use agent 1: 法国的首都是什么？"

2️⃣ 精确配置 Agent (configured_capital_agent)
   - 特点：低温度参数，简洁精确
   - 使用方式：说 'use agent 2' 或 'configured agent'
   - 示例："Use agent 2: 加拿大的首都是什么？"

3️⃣ 结构化输出 Agent (structured_capital_agent)
   - 特点：返回 JSON 格式，使用 LLM 内置知识（不调用工具）
   - 使用方式：说 'use agent 3' 或 'structured agent'
   - 示例："Use agent 3: {"country": "Germany"}"

4️⃣ 状态管理 Agent (stateful_capital_agent)
   - 特点：存储对话历史，支持多轮对话
   - 使用方式：说 'use agent 4' 或 'stateful agent'
   - 示例："Use agent 4: 西班牙的首都是什么？"

请指定您想使用哪个 Agent！
```

---

#### 测试场景 1: 基础对话式查询

**输入**：
```
Use agent 1: 法国的首都是什么？
```

**路由到**：`basic_capital_agent`  
**特点**：调用 `get_capital_city` 工具，友好对话式响应

---

#### 测试场景 2: 精确简洁查询

**输入**：
```
Use agent 2: 加拿大的首都是什么？
```

**路由到**：`configured_capital_agent`  
**特点**：temperature=0.3，max_tokens=150，简洁事实性响应

---

#### 测试场景 3: 结构化 JSON 输出

**输入**：
```
Use agent 3: {"country": "Germany"}
```

**路由到**：`structured_capital_agent`  
**特点**：返回 JSON 格式，使用 LLM 内置知识（不调用工具）

**预期输出**：
```json
{
  "country": "Germany",
  "capital": "Berlin",
  "confidence": "high"
}
```

---

#### 测试场景 4: 多轮对话

**第 1 轮**：
```
Use agent 4: 西班牙的首都是什么？
```

**第 2 轮**（同一会话）：
```
那中国呢？
```

**第 3 轮**（同一会话）：
```
印度的首都呢？
```

**路由到**：`stateful_capital_agent`  
**特点**：使用 `output_key` 存储响应，支持上下文理解

## 步骤 4: 高级特性演示

运行高级示例脚本，探索动态指令和多工具协作：

```powershell
# 确保在 learn-adk-for-beginners\code 目录下，且虚拟环境已激活
python -m lesson-5-llm-agent.advanced_example
```

**这将展示：**

1. **动态指令**：使用状态变量 `{language_preference?}` 和 `{detail_level?}` 个性化响应

2. **多工具协作**：Agent 同时使用 `get_country_info` 和 `get_population` 提供完整信息

3. **Temperature 对比**：
   - Temperature = 0.0: 最确定性，一致的响应
   - Temperature = 0.5: 平衡创造性和一致性
   - Temperature = 1.0: 最有创造性，响应多样化

**预期输出示例：**

```
======================================================================
  Advanced LLM Agent Features Demo
======================================================================

----------------------------------------------------------------------
Test 1: Dynamic Instructions (State Variables)
----------------------------------------------------------------------

State Set: language_preference='casual', detail_level='brief'
Query: Tell me about France

Response: Hey! France is in Europe, capital's Paris. Uses Euro. They speak French!

----------------------------------------------------------------------
Test 2: Multi-Tool Comprehensive Agent
----------------------------------------------------------------------

>>> Query 1: Tell me about Japan
<<< Response: 日本是一个位于亚洲的国家...

...（更多测试输出）
```

## 核心概念对比

| 特性 | basic_capital_agent | configured_capital_agent | structured_capital_agent | stateful_capital_agent |
|------|---------------------|--------------------------|--------------------------|------------------------|
| **Tools** | ✅ get_capital_city | ✅ get_capital_city | ❌ 无（使用 LLM 知识） | ✅ get_capital_city |
| **Temperature** | 0.7 (默认) | 0.3 (低，更确定) | 0.5 (平衡) | 0.7 (默认) |
| **generate_content_config** | ❌ | ✅ 自定义参数 | ❌ | ❌ |
| **input_schema** | ❌ | ❌ | ✅ Pydantic BaseModel | ❌ |
| **output_schema** | ❌ | ❌ | ✅ 强制 JSON | ❌ |
| **output_key** | ❌ | ❌ | ✅ capital_info | ✅ last_capital_response |
| **数据来源** | 工具 | 工具 | LLM 内置知识 | 工具 |
| **响应风格** | 对话式 | 简洁、事实性 | 结构化 JSON | 对话式 |
| **使用场景** | 通用聊天 | 精确查询 | 结构化 API | 多轮对话 |

## Temperature 影响对比

运行同一查询，使用不同 temperature：

```python
# Temperature = 0.0 (最确定)
"France is a country in Western Europe with the capital Paris."

# Temperature = 0.5 (平衡)
"France is a beautiful European nation known for its rich history and culture. Its capital is the romantic city of Paris."

# Temperature = 1.0 (最创造性)
"Ah, France! The land of wine, cheese, and the Eiffel Tower! Its magnificent capital, Paris, is often called the City of Light and has been inspiring artists and dreamers for centuries!"
```

## 关键要点总结

### 1. Agent 身份定义
- `name`: 必需的唯一标识符
- `description`: 多 Agent 系统中的路由依据
- `model`: 选择合适的 LLM

### 2. 指令编写最佳实践
- 清晰、具体、无歧义
- 使用示例（Few-Shot）
- 指导工具使用
- 支持动态变量 `{var?}`

### 3. 生成控制
- `temperature`: 控制确定性 vs 创造性
- `max_output_tokens`: 限制长度
- `top_p`, `top_k`: 微调采样

### 4. 数据结构化
- `input_schema`: 约束输入格式（使用 **Pydantic BaseModel**）
- `output_schema`: 强制 JSON 输出（使用 **Pydantic BaseModel**）
  - ⚠️ **重要**：会阻止工具使用（官方文档明确说明："Cannot use tools effectively here"）
- `output_key`: 存储响应到状态

### 5. 状态管理
- `output_key` 在会话状态中存储响应
- 支持多轮对话和上下文保持
- 可在指令中通过 `{var?}` 访问

## 最佳实践建议

1. **从简单开始**：先定义基础 Agent，再逐步添加高级特性

2. **测试不同 Temperature**：找到适合你用例的平衡点

3. **明确工具使用**：在 instruction 中详细说明何时、如何使用工具

4. **小心 output_schema**：它会阻止工具使用，仅在需要纯 JSON 响应时使用

5. **利用状态管理**：使用 `output_key` 在多轮对话中保持上下文

6. **动态指令**：使用 `{var?}` 实现个性化

7. **Few-Shot 示例**：在 instruction 中包含示例以提高准确性

## 相关概念（延伸主题）

以下高级概念将在其他课程中详细介绍：

- **Callbacks**: 拦截执行点（before/after model, before/after tool）
- **Multi-Agent 控制**: Planning, 控制 Agent 转移
- **Context 管理**: `include_contents` 控制上下文
- **Code Execution**: 内置代码执行能力

## 参考资料

- **官方文档**: https://google.github.io/adk-docs/agents/llm-agents/
- **Models 配置**: https://google.github.io/adk-docs/agents/models/
- **Multi-Agent 系统**: https://google.github.io/adk-docs/agents/multi-agents/
- **Callbacks**: https://google.github.io/adk-docs/callbacks/

## 🎉 恭喜！

你已经深入学习了 LLM Agent 的核心配置特性！

## 课程总结

完成本课程后，你应该能够：
- ✅ 定义具有明确身份的 LLM Agent (name, description, model)
- ✅ 编写有效的指令来指导 Agent 行为 (instruction)
- ✅ 配置生成参数以控制输出 (generate_content_config)
- ✅ 使用 Schema 结构化输入输出 (input_schema, output_schema)
- ✅ 利用状态管理实现多轮对话 (output_key)
- ✅ 使用动态指令进行个性化 ({var?} syntax)
- ✅ 理解 temperature 对 Agent 行为的影响

---

**Happy Coding! 🚀**



# Lesson 2: Agent Team (多智能体协作)

## 课程目标

本课程将指导你创建一个多智能体团队，学习如何：
1. 创建专门的子智能体 (Sub-agents)
2. 配置智能体委派 (Agent Delegation)
3. 使用自动流转 (Auto Flow) 路由请求
4. 理解多智能体协作模式

## 前置要求

- ✅ 完成 Lesson 0 的环境配置
- ✅ 完成 Lesson 1 的多工具智能体
- ✅ 虚拟环境已激活
- ✅ ADK 已正确安装

## 准备工作

### 进入项目目录并激活虚拟环境

```powershell
# From ADK learning folder, enter project directory
cd learn-adk-for-beginners\code

# Activate virtual environment (PowerShell)
.\env\Scripts\Activate.ps1

# If using CMD:
# .\env\Scripts\activate.bat
```

激活成功后，命令提示符前会出现 `(env)` 标识。

**注意：** 后续所有命令都假设你在 `learn-adk-for-beginners\code` 目录下，且虚拟环境已激活。

## 课程概述

我们将创建一个**天气智能体团队**，包括：
- 🤖 主智能体 (Root Agent) - 协调和委派任务
- 👋 问候智能体 (Greeting Agent) - 处理打招呼
- 👋 告别智能体 (Farewell Agent) - 处理再见
- 🌤️ 天气查询功能

这个示例展示了如何让多个专门的智能体协作完成不同的任务。

## 步骤 1: 创建项目结构

创建 `lesson-2-agent-team` 文件夹和必要的文件：

```powershell
# Make sure you are in learn-adk-for-beginners\code directory
# Create lesson-2-agent-team directory
mkdir lesson-2-agent-team

# Create necessary files
New-Item -Path "lesson-2-agent-team\__init__.py" -ItemType File
New-Item -Path "lesson-2-agent-team\agent.py" -ItemType File
```

**项目结构：**
```
learn-adk-for-beginners\code\
├── lesson-2-agent-team\
│   ├── __init__.py
│   └── agent.py
├── .env
└── requirements.txt
```

## 步骤 2: 编写 agent.py

### 理解多智能体架构

在多智能体系统中：
- ✅ 每个 Agent 负责特定领域
- ✅ Root Agent 负责路由和委派
- ✅ Sub-agents 专注于各自的任务
- ✅ 通过 description 实现自动路由

将以下代码复制到 `lesson-2-agent-team\agent.py`：

```python
"""
Agent Team example - Weather bot with greeting and farewell agents
"""

import os
from pathlib import Path
from typing import Optional
from dotenv import load_dotenv
from google.adk.agents import Agent
from google.adk.models.lite_llm import LiteLlm

# Load environment variables
env_path = Path(__file__).parent.parent / '.env'
load_dotenv(env_path)

# Weather tool function
def get_weather(city: str) -> dict:
    """Retrieves the current weather report for a specified city.

    Args:
        city (str): The name of the city (e.g., "New York", "London", "Tokyo").

    Returns:
        dict: A dictionary containing the weather information.
              Includes a 'status' key ('success' or 'error').
              If 'success', includes a 'report' key with weather details.
              If 'error', includes an 'error_message' key.
    """
    print(f"--- Tool: get_weather called for city: {city} ---")  # Log tool execution
    city_normalized = city.lower().replace(" ", "")  # Basic normalization

    # Mock weather database
    mock_weather_db = {
        "newyork": {"status": "success", "report": "The weather in New York is sunny with a temperature of 25°C."},
        "london": {"status": "success", "report": "It's cloudy in London with a temperature of 15°C."},
        "tokyo": {"status": "success", "report": "Tokyo is experiencing light rain and a temperature of 18°C."},
    }
    
    if city_normalized in mock_weather_db:
        return mock_weather_db[city_normalized]
    else:
        return {"status": "error", "error_message": f"Sorry, I don't have weather information for '{city}'."}


# Tools for sub-agents
def say_hello(name: Optional[str] = None) -> str:
    """Provides a simple greeting. If a name is provided, it will be used.

    Args:
        name (str, optional): The name of the person to greet. Defaults to a generic greeting if not provided.

    Returns:
        str: A friendly greeting message.
    """
    if name:
        greeting = f"Hello, {name}!"
        print(f"--- Tool: say_hello called with name: {name} ---")
    else:
        greeting = "Hello there!"  # Default greeting if name is None or not explicitly passed
        print(f"--- Tool: say_hello called without a specific name (name_arg_value: {name}) ---")
    return greeting


def say_goodbye() -> str:
    """Provides a simple farewell message to conclude the conversation."""
    print("--- Tool: say_goodbye called ---")
    return "Goodbye! Have a great day."


# Create specialized sub-agents
endpoint_id = os.getenv('VOLCENGINE_ENDPOINT_ID')

# Greeting Agent
greeting_agent = Agent(
    name="greeting_agent",
    model=LiteLlm(
        model=f"volcengine/{endpoint_id}",
        temperature=0.7,
    ),
    description="Handles simple greetings and hellos using the 'say_hello' tool.",
    instruction=(
        "You are the Greeting Agent. Your ONLY task is to provide a friendly greeting using the 'say_hello' tool. "
        "Do nothing else. Answer in Chinese."
    ),
    tools=[say_hello],
)

# Farewell Agent
farewell_agent = Agent(
    name="farewell_agent",
    model=LiteLlm(
        model=f"volcengine/{endpoint_id}",
        temperature=0.7,
    ),
    description="Handles simple farewells and goodbyes using the 'say_goodbye' tool.",
    instruction=(
        "You are the Farewell Agent. Your ONLY task is to provide a polite goodbye message using the 'say_goodbye' tool. "
        "Do not perform any other actions. Answer in Chinese."
    ),
    tools=[say_goodbye],
)

# Root Agent - coordinates the team
root_agent = Agent(
    name="weather_agent_v2",  # Give it a version name
    model=LiteLlm(
        model=f"volcengine/{endpoint_id}",
        temperature=0.7,
    ),
    description="The main coordinator agent. Handles weather requests and delegates greetings/farewells to specialists.",
    instruction=(
        "You are the main Weather Agent coordinating a team. Your primary responsibility is to provide weather information. "
        "Use the 'get_weather' tool ONLY for specific weather requests (e.g., 'weather in London'). "
        "You have specialized sub-agents: "
        "1. 'greeting_agent': Handles simple greetings like 'Hi', 'Hello'. Delegate to it for these. "
        "2. 'farewell_agent': Handles simple farewells like 'Bye', 'See you'. Delegate to it for these. "
        "Analyze the user's query. If it's a greeting, delegate to 'greeting_agent'. If it's a farewell, delegate to 'farewell_agent'. "
        "If it's a weather request, handle it yourself using 'get_weather'. "
        "For anything else, respond appropriately or state you cannot handle it. "
        "Answer in Chinese."
    ),
    tools=[get_weather],  # Root agent still needs the weather tool for its core task
    # Key change: Link the sub-agents here!
    sub_agents=[greeting_agent, farewell_agent],
)
```

### 编写 __init__.py

将以下代码复制到 `lesson-2-agent-team\__init__.py`：

```python
from . import agent
```

## 步骤 3: 理解代码结构

### 子智能体设计

**`greeting_agent` - 问候智能体**
- 专门处理用户的问候
- 使用友好的语气回应
- description 帮助 Root Agent 识别何时委派

**`farewell_agent` - 告别智能体**
- 专门处理用户的告别
- 提供温暖的道别
- description 帮助 Root Agent 识别何时委派

### Root Agent 配置

```python
root_agent = Agent(
    name="weather_agent_v2",
    model=LiteLlm(...),
    description="The main coordinator agent...",
    instruction="You are the main Weather Agent coordinating a team...",
    tools=[get_weather],           # Root agent still needs the weather tool for its core task
    sub_agents=[greeting_agent, farewell_agent]  # Link the sub-agents here!
)
```

**关键参数：**
- `name`: Agent 版本标识
- `tools`: Root Agent 自己的工具
- `sub_agents`: 子智能体列表
- `description`: 用于自动路由的关键描述
- `instruction`: 明确的委派逻辑说明

### 自动委派流程

1. 用户输入到达 Root Agent
2. Root Agent 分析用户意图
3. 根据 sub-agent 的 description 自动路由：
   - 问候 → `greeting_agent`
   - 告别 → `farewell_agent`
   - 天气查询 → Root Agent (使用 `get_weather` 工具)

## 步骤 4: 运行 Agent Team

在 `learn-adk-for-beginners\code` 目录下运行：

### 使用 ADK 开发界面 (推荐)

```bash
# Make sure you are in learn-adk-for-beginners\code directory with activated virtual environment
adk web
```

**Windows 用户注意：**
如果遇到 `NotImplementedError` 错误，使用：
```bash
adk web --no-reload
```

**使用步骤：**

1. 打开浏览器访问 `http://localhost:8000`
2. 在左上角下拉菜单选择 `lesson-2-agent-team`
3. 在聊天框输入问题进行测试

### 使用终端命令

```bash
# Make sure you are in learn-adk-for-beginners\code directory with activated virtual environment
adk run lesson-2-agent-team
```

按 `Ctrl+C` 退出。

## 步骤 5: 测试 Agent Team

### 📝 测试提示词示例

**测试问候 (应委派给 greeting_agent):**
- "Hello"
- "Hi there"
- "你好"

**测试天气查询 (Root Agent 使用工具):**
- "What is the weather in New York?"
- "Tell me about the weather in London"
- "巴黎的天气怎么样？"

**测试告别 (应委派给 farewell_agent):**
- "Goodbye"
- "Bye"
- "再见"

### 观察委派过程

在 ADK Web UI 中，你可以看到：
- 哪个 Agent 处理了请求
- 是否发生了委派
- 工具调用的详细信息

## 核心概念总结

### 1. 专门化智能体 (Specialized Agents)
- 每个 Agent 专注于特定任务
- 通过 description 定义职责范围
- 提高系统的模块化和可维护性

### 2. 智能体委派 (Agent Delegation)
- Root Agent 作为协调者
- 根据 sub-agent 的 description 自动路由
- 无需手动编写路由逻辑

### 3. 多智能体协作模式
- Root Agent 拥有自己的工具
- Sub-agents 处理特定类型的请求
- 灵活的任务分配机制

### 4. Description 的重要性
- Sub-agent 的 description 是路由的关键
- 应该清晰描述 Agent 的职责
- 帮助 Root Agent 做出正确的委派决策

## 参考资源

- [ADK 官方文档 - Multi-Agent Systems](https://google.github.io/adk-docs/agents/multi-agents/)
- [ADK 官方文档 - Agent Team Tutorial](https://google.github.io/adk-docs/tutorials/agent-team/)
- [ADK Python API 文档](https://google.github.io/adk-docs/api-reference/python/)




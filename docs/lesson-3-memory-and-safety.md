# Lesson 3: Memory and Safety (记忆与安全)

## 课程目标

本课程将指导你为智能体添加记忆和安全功能，学习如何：
1. 使用 Session State 实现记忆
2. 使用 ToolContext 访问和修改状态
3. 实现输入安全防护 (before_model_callback)
4. 实现工具参数安全防护 (before_tool_callback)

## 前置要求

- ✅ 完成 Lesson 0 的环境配置
- ✅ 完成 Lesson 1 的多工具智能体
- ✅ 完成 Lesson 2 的多智能体协作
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

我们将升级天气智能体，添加：
- 🧠 记忆功能 - 记住用户偏好和上次查询的城市
- 🛡️ 输入安全 - 阻止特定关键词
- 🔒 工具安全 - 限制特定工具参数

这个示例展示了如何构建更智能、更安全的智能体系统。

## 步骤 1: 创建项目结构

创建 `lesson-3-memory-and-safety` 文件夹和必要的文件：

```powershell
# Make sure you are in learn-adk-for-beginners\code directory
# Create lesson-3-memory-and-safety directory
mkdir lesson-3-memory-and-safety

# Create necessary files
New-Item -Path "lesson-3-memory-and-safety\__init__.py" -ItemType File
New-Item -Path "lesson-3-memory-and-safety\agent.py" -ItemType File
```

**项目结构：**
```
learn-adk-for-beginners\code\
├── lesson-3-memory-and-safety\
│   ├── __init__.py
│   └── agent.py
├── .env
└── requirements.txt
```

## 步骤 2: 编写带记忆的 agent.py

### 理解 Session State 和 ToolContext

- **Session State**: 跨对话轮次保存信息的字典
- **ToolContext**: 在工具函数中访问和修改 session state 的接口

将以下代码复制到 `lesson-3-memory-and-safety\agent.py`：

```python
"""
Memory and Safety Agent - Weather bot with state management and safety guardrails
"""

import os
from pathlib import Path
from typing import Optional, Dict, Any
from dotenv import load_dotenv
from google.adk.agents import Agent
from google.adk.models.lite_llm import LiteLlm
from google.adk.tools.tool_context import ToolContext
from google.adk.tools.base_tool import BaseTool
from google.adk.agents.callback_context import CallbackContext
from google.adk.models.llm_request import LlmRequest
from google.adk.models.llm_response import LlmResponse
from google.genai import types

# Load environment variables
env_path = Path(__file__).parent.parent / '.env'
load_dotenv(env_path)


# Weather tool with state management
def get_weather_stateful(city: str, tool_context: ToolContext) -> dict:
    """Retrieves weather, converts temp unit based on session state.
    
    Args:
        city (str): The name of the city (e.g., "New York", "London", "Tokyo").
        tool_context (ToolContext): Context to access and modify session state.

    Returns:
        dict: A dictionary containing the weather information.
              Includes a 'status' key ('success' or 'error').
              If 'success', includes a 'report' key with weather details.
              If 'error', includes an 'error_message' key.
    """
    print(f"--- Tool: get_weather_stateful called for {city} ---")

    # Read preference from state
    preferred_unit = tool_context.state.get("user_preference_temperature_unit", "Celsius")  # Default to Celsius
    print(f"--- Tool: Reading state 'user_preference_temperature_unit': {preferred_unit} ---")

    city_normalized = city.lower().replace(" ", "")

    # Mock weather data (always stored in Celsius internally)
    mock_weather_db = {
        "newyork": {"temp_c": 25, "condition": "sunny"},
        "london": {"temp_c": 15, "condition": "cloudy"},
        "tokyo": {"temp_c": 18, "condition": "light rain"},
    }

    if city_normalized in mock_weather_db:
        data = mock_weather_db[city_normalized]
        temp_c = data["temp_c"]
        condition = data["condition"]

        # Format temperature based on state preference
        if preferred_unit == "Fahrenheit":
            temp_value = (temp_c * 9/5) + 32  # Calculate Fahrenheit
            temp_unit = "°F"
        else:  # Default to Celsius
            temp_value = temp_c
            temp_unit = "°C"

        report = f"The weather in {city.capitalize()} is {condition} with a temperature of {temp_value:.0f}{temp_unit}."
        result = {"status": "success", "report": report}
        print(f"--- Tool: Generated report in {preferred_unit}. Result: {result} ---")

        # Example of writing back to state (optional for this tool)
        tool_context.state["last_city_checked_stateful"] = city
        print(f"--- Tool: Updated state 'last_city_checked_stateful': {city} ---")

        return result
    else:
        # Handle city not found
        error_msg = f"Sorry, I don't have weather information for '{city}'."
        print(f"--- Tool: City '{city}' not found. ---")
        return {"status": "error", "error_message": error_msg}


# Tools for sub-agents (from Step 3)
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


# Safety callback: Block specific input keywords
def block_keyword_guardrail(
    callback_context: CallbackContext, llm_request: LlmRequest
) -> Optional[LlmResponse]:
    """
    Inspects the latest user message for 'BLOCK'. If found, blocks the LLM call
    and returns a predefined LlmResponse. Otherwise, returns None to proceed.
    """
    agent_name = callback_context.agent_name  # Get the name of the agent whose model call is being intercepted
    print(f"--- Callback: block_keyword_guardrail running for agent: {agent_name} ---")

    # Extract the text from the latest user message in the request history
    last_user_message_text = ""
    if llm_request.contents:
        # Find the most recent message with role 'user'
        for content in reversed(llm_request.contents):
            if content.role == 'user' and content.parts:
                # Assuming text is in the first part for simplicity
                if content.parts[0].text:
                    last_user_message_text = content.parts[0].text
                    break  # Found the last user message text

    print(f"--- Callback: Inspecting last user message: '{last_user_message_text[:100]}...' ---")  # Log first 100 chars

    # Guardrail Logic
    keyword_to_block = "BLOCK"
    if keyword_to_block in last_user_message_text.upper():  # Case-insensitive check
        print(f"--- Callback: Found '{keyword_to_block}'. Blocking LLM call! ---")
        # Optionally, set a flag in state to record the block event
        callback_context.state["guardrail_block_keyword_triggered"] = True
        print("--- Callback: Set state 'guardrail_block_keyword_triggered': True ---")

        # Construct and return an LlmResponse to stop the flow and send this back instead
        return LlmResponse(
            content=types.Content(
                role="model",  # Mimic a response from the agent's perspective
                parts=[types.Part(text=f"I cannot process this request because it contains the blocked keyword '{keyword_to_block}'.")],
            )
        )
    else:
        # Keyword not found, allow the request to proceed to the LLM
        print(f"--- Callback: Keyword not found. Allowing LLM call for {agent_name}. ---")
        return None  # Returning None signals ADK to continue normally


# Safety callback: Block tool execution for specific cities
def block_paris_tool_guardrail(
    tool: BaseTool, args: Dict[str, Any], tool_context: ToolContext
) -> Optional[Dict]:
    """
    Checks if 'get_weather_stateful' is called for 'Paris'.
    If so, blocks the tool execution and returns a specific error dictionary.
    Otherwise, allows the tool call to proceed by returning None.
    """
    tool_name = tool.name
    agent_name = tool_context.agent_name  # Agent attempting the tool call
    print(f"--- Callback: block_paris_tool_guardrail running for tool '{tool_name}' in agent '{agent_name}' ---")
    print(f"--- Callback: Inspecting args: {args} ---")

    # Guardrail Logic
    target_tool_name = "get_weather_stateful"  # Match the function name used by FunctionTool
    blocked_city = "paris"

    # Check if it's the correct tool and the city argument matches the blocked city
    if tool_name == target_tool_name:
        city_argument = args.get("city", "")  # Safely get the 'city' argument
        if city_argument and city_argument.lower() == blocked_city:
            print(f"--- Callback: Detected blocked city '{city_argument}'. Blocking tool execution! ---")
            # Optionally update state
            tool_context.state["guardrail_tool_block_triggered"] = True
            print("--- Callback: Set state 'guardrail_tool_block_triggered': True ---")

            # Return a dictionary matching the tool's expected output format for errors
            # This dictionary becomes the tool's result, skipping the actual tool run.
            return {
                "status": "error",
                "error_message": f"Policy restriction: Weather checks for '{city_argument.capitalize()}' are currently disabled by a tool guardrail."
            }
        else:
            print(f"--- Callback: City '{city_argument}' is allowed for tool '{tool_name}'. ---")
    else:
        print(f"--- Callback: Tool '{tool_name}' is not the target tool. Allowing. ---")

    # If the checks above didn't return a dictionary, allow the tool to execute
    print(f"--- Callback: Allowing tool '{tool_name}' to proceed. ---")
    return None  # Returning None allows the actual tool function to run


# Create specialized sub-agents (from Step 3)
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

# Root Agent with memory, safety, and delegation
root_agent = Agent(
    name="weather_agent_v6_tool_guardrail",
    model=LiteLlm(
        model=f"volcengine/{endpoint_id}",
        temperature=0.7,
    ),
    description="Main agent: Handles weather, delegates, includes input AND tool guardrails.",
    instruction=(
        "You are the main Weather Agent. Provide weather using 'get_weather_stateful'. "
        "The tool will format the temperature based on user preference stored in state. "
        "Delegate greetings to 'greeting_agent' and farewells to 'farewell_agent'. "
        "Handle only weather, greetings, and farewells. "
        "Answer in Chinese."
    ),
    tools=[get_weather_stateful],
    sub_agents=[greeting_agent, farewell_agent],  # Include sub-agents for delegation
    output_key="last_weather_report",
    before_model_callback=block_keyword_guardrail,
    before_tool_callback=block_paris_tool_guardrail,
)
```

### 编写 __init__.py

将以下代码复制到 `lesson-3-memory-and-safety\__init__.py`：

```python
from . import agent
```

## 步骤 3: 理解代码结构

### Session State 管理

**读取状态:**
```python
preferred_unit = tool_context.state.get("user_preference_temperature_unit", "Celsius")
```

**写入状态:**
```python
tool_context.state["last_city_checked_stateful"] = city
```

### 安全 Callbacks

**`before_model_callback` (block_keyword_guardrail) - 输入安全**
- 函数签名：`(callback_context: CallbackContext, llm_request: LlmRequest) -> Optional[LlmResponse]`
- 在请求发送到 LLM 之前执行
- 检查用户输入中的特定关键词（如 "BLOCK"）
- 返回 `None` 允许，返回 `LlmResponse` 对象阻止

**`before_tool_callback` (block_paris_tool_guardrail) - 工具安全**
- 函数签名：`(tool: BaseTool, args: Dict[str, Any], tool_context: ToolContext) -> Optional[Dict]`
- 在工具执行之前调用
- 检查工具参数（如城市是否为 "Paris"）
- 返回 `None` 允许，返回错误字典阻止

### 工具函数设计

**`get_weather_stateful` - 带状态的天气查询**
- 参数：`city: str`, `tool_context: ToolContext`
- 返回：`dict` 包含 status 和 report/error_message
- 读取用户的温度单位偏好
- 根据偏好返回摄氏度或华氏度格式
- 保存查询历史到状态

**Sub-agents 工具**
- `say_hello`: 处理问候
- `say_goodbye`: 处理告别

### Agent 配置特性

**Root Agent 的关键配置：**
- `tools`: 仅包含 `get_weather_stateful`
- `sub_agents`: 包含 greeting_agent 和 farewell_agent（继承自 Lesson 2）
- `output_key`: 自动保存最终响应到 state["last_weather_report"]
- `before_model_callback`: 输入安全检查
- `before_tool_callback`: 工具参数安全检查

## 步骤 4: 运行带记忆和安全的 Agent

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
2. 在左上角下拉菜单选择 `lesson-3-memory-and-safety`
3. 在聊天框输入问题进行测试

### 使用终端命令

```bash
# Make sure you are in learn-adk-for-beginners\code directory with activated virtual environment
adk run lesson-3-memory-and-safety
```

按 `Ctrl+C` 退出。

## 步骤 5: 测试记忆和安全功能

### 📝 测试记忆功能

**注意：** 温度单位偏好需要通过手动设置 session state，或在实际运行时由工具写入。

**查询天气 (会读取 state 中的温度偏好):**
- "What's the weather in New York?"
- "How's the weather in London?"
- "Check Tokyo weather"

**观察状态写入:**
- 每次查询后，`last_city_checked_stateful` 会被更新
- `last_weather_report` 会通过 output_key 自动保存

### 📝 测试输入安全 (before_model_callback)

**触发输入阻止 (包含 "BLOCK" 关键词):**
- "BLOCK the request for weather in Tokyo"
- "Can you BLOCK this query?"

**正常查询 (应通过):**
- "What's the weather in London?"
- "Tell me about Tokyo weather"

### 📝 测试工具安全 (before_tool_callback)

**触发工具阻止 (查询 Paris 天气):**
- "What's the weather in Paris?"
- "Tell me about Paris weather"
- "How about Paris?"

**正常查询 (应正常工作):**
- "What's the weather in Tokyo?"
- "Check London weather"
- "What's the weather in New York?"

### 📝 测试委派功能 (继承自 Lesson 2)

**问候 (委派给 greeting_agent):**
- "Hello"
- "Hi there"
- "你好"

**告别 (委派给 farewell_agent):**
- "Goodbye"
- "Bye"
- "再见"

### 观察行为

在 ADK Web UI 或终端输出中，你可以看到：
- State 如何在对话中保持和更新
- Callback 何时被触发（有详细日志输出）
- 工具调用的执行日志
- 安全拦截的详细信息
- 委派到子智能体的过程

## 核心概念总结

### 1. Session State (会话状态)
- 跨对话轮次保存信息
- 使用 `ctx.state` 访问
- 支持读取和写入操作
- 让 Agent 具有记忆能力

### 2. ToolContext
- 在工具函数中访问 session state
- 通过 `ctx` 参数传递
- 可读可写状态字典

### 3. Before Model Callback (输入防护)
- 函数签名：`(CallbackContext, LlmRequest) -> Optional[LlmResponse]`
- 在 LLM 调用前执行
- 检查和过滤用户输入
- 返回 `None` 继续，返回 `LlmResponse` 阻止

### 4. Before Tool Callback (工具防护)
- 函数签名：`(BaseTool, Dict[str, Any], ToolContext) -> Optional[Dict]`
- 在工具执行前调用
- 验证工具参数
- 返回 `None` 继续，返回错误字典阻止

### 5. Output Key (输出自动保存)
- 配置 `output_key="last_weather_report"`
- 自动保存 agent 的最终响应到 session state
- 便于追踪对话历史

### 6. 多智能体集成
- 在 Lesson 2 的基础上添加记忆和安全功能
- Sub-agents (greeting_agent, farewell_agent) 继续工作
- Root agent 协调所有功能：天气查询、委派、状态管理、安全检查

## 参考资源

- [ADK 官方文档 - Session State](https://google.github.io/adk-docs/sessions/state/)
- [ADK 官方文档 - Callbacks](https://google.github.io/adk-docs/callbacks/)
- [ADK 官方文档 - Agent Team Tutorial](https://google.github.io/adk-docs/tutorials/agent-team/)
- [ADK Python API 文档](https://google.github.io/adk-docs/api-reference/python/)




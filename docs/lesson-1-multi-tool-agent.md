# Lesson 1: 创建多工具智能体 (Multi-tool Agent)

## 课程目标

本课程将指导你创建一个带有多个工具的智能体，学习如何：
1. 定义工具函数 (Tool Functions)
2. 创建多工具 Agent
3. 使用 ADK 开发界面测试 Agent
4. 理解工具调用流程

## 前置要求

- ✅ 完成 Lesson 0 的环境配置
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

我们将创建一个**天气和时间查询智能体**，它可以：
- 🌤️ 查询城市天气
- 🕐 查询城市当前时间

这个示例展示了如何让 Agent 使用多个工具来完成不同的任务。

## 步骤 1: 创建项目结构

创建 `lesson-1-multi-tool-agent` 文件夹和必要的文件：

```powershell
# 确保在 learn-adk-for-beginners\code 目录下
# 创建 lesson-1-multi-tool-agent 目录
mkdir lesson-1-multi-tool-agent

# 创建必要的文件
New-Item -Path "lesson-1-multi-tool-agent\__init__.py" -ItemType File
New-Item -Path "lesson-1-multi-tool-agent\agent.py" -ItemType File
```

**项目结构：**
```
learn-adk-for-beginners\code\
├── lesson-1-multi-tool-agent\
│   ├── __init__.py
│   └── agent.py
├── .env
└── requirements.txt
```

## 步骤 2: 编写 agent.py

### 理解工具函数

ADK 中的工具函数就是普通的 Python 函数，但需要：
- ✅ 清晰的函数名
- ✅ 完整的 docstring（描述功能、参数、返回值）
- ✅ 类型注解 (Type hints)

将以下代码复制到 `lesson-1-multi-tool-agent\agent.py`：

```python
"""
Multi-tool Agent example - Weather and Time query agent
"""

import os
import datetime
from zoneinfo import ZoneInfo
from pathlib import Path
from dotenv import load_dotenv
from google.adk.agents import Agent
from google.adk.models.lite_llm import LiteLlm

# Load environment variables
env_path = Path(__file__).parent.parent / '.env'
load_dotenv(env_path)

def get_weather(city: str) -> dict:
    """Retrieves the current weather report for a specified city.

    Args:
        city (str): The name of the city for which to retrieve the weather report.

    Returns:
        dict: status and result or error msg.
    """
    # Simple mock data - only supports New York
    if city.lower() == "new york":
        return {
            "status": "success",
            "report": (
                "The weather in New York is sunny with a temperature of 25 degrees"
                " Celsius (77 degrees Fahrenheit)."
            ),
        }
    else:
        return {
            "status": "error",
            "error_message": f"Weather information for '{city}' is not available.",
        }


def get_current_time(city: str) -> dict:
    """Returns the current time in a specified city.

    Args:
        city (str): The name of the city for which to retrieve the current time.

    Returns:
        dict: status and result or error msg.
    """
    # Simple mock data - only supports New York
    if city.lower() == "new york":
        tz_identifier = "America/New_York"
    else:
        return {
            "status": "error",
            "error_message": (
                f"Sorry, I don't have timezone information for {city}."
            ),
        }

    tz = ZoneInfo(tz_identifier)
    now = datetime.datetime.now(tz)
    report = (
        f'The current time in {city} is {now.strftime("%Y-%m-%d %H:%M:%S %Z%z")}'
    )
    return {"status": "success", "report": report}


# Create the multi-tool agent
endpoint_id = os.getenv('VOLCENGINE_ENDPOINT_ID')

root_agent = Agent(
    name="weather_time_agent",
    model=LiteLlm(
        model=f"volcengine/{endpoint_id}",
        temperature=0.7,
    ),
    description=(
        "Agent to answer questions about the time and weather in a city."
    ),
    instruction=(
        "You are a helpful agent who can answer user questions about the time and weather in a city. "
        "Use the provided tools to get accurate information. Answer in Chinese."
    ),
    tools=[get_weather, get_current_time],
)
```

### 编写 __init__.py

将以下代码复制到 `lesson-1-multi-tool-agent\__init__.py`：

```python
from . import agent
```

## 步骤 3: 理解代码结构

### 工具函数设计

**`get_weather(city: str)` - 天气查询工具**
- 接收城市名称参数
- 返回天气报告（模拟数据）
- 处理错误情况（不支持的城市）

**`get_current_time(city: str)` - 时间查询工具**
- 接收城市名称参数
- 使用时区计算当前时间
- 返回格式化的时间字符串

### Agent 配置

```python
root_agent = Agent(
    name="weather_time_agent",           # Agent 名称
    model=LiteLlm(...),                   # 使用火山引擎模型
    description="...",                    # Agent 描述
    instruction="...",                    # Agent 指令
    tools=[get_weather, get_current_time] # 工具列表
)
```

**关键参数：**
- `name`: Agent 的唯一标识
- `model`: 使用的 LLM 模型
- `description`: 简短描述 Agent 的功能
- `instruction`: 给 Agent 的详细指令
- `tools`: 可用工具函数列表

## 步骤 4: 运行 Agent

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
2. 在左上角下拉菜单选择 `lesson-1-multi-tool-agent`
3. 在聊天框输入问题进行测试

### 使用终端命令

```bash
# 确保在 learn-adk-for-beginners\code 目录下，且虚拟环境已激活
adk run lesson-1-multi-tool-agent
```

按 `Ctrl+C` 退出。

## 步骤 5: 测试 Agent

### 📝 测试提示词示例

- "What is the weather in New York?"
- "What is the time in New York?"
- "What is the weather in Paris?"
- "What is the time in Paris?"

## 核心概念总结

### 1. 工具函数 (Tool Functions)
- Python 函数可以直接作为 Agent 工具
- 需要完整的 docstring 和类型注解
- Agent 会根据 docstring 理解工具的用途

### 2. 多工具协作
- Agent 可以配备多个工具
- Agent 自动选择合适的工具
- 工具可以组合使用完成复杂任务

### 3. 错误处理
- 工具函数应该返回清晰的错误信息
- Agent 会将错误信息传达给用户

## 🎉 恭喜！

你已经成功创建并与你的第一个多工具 Agent 进行了交互！

---

## 🛣️ 下一步

- **参考官方教程**: 了解如何添加 memory、session、state 等功能
- **深入配置**: 探索高级配置选项
- **理解核心概念**: 学习更多关于 Agent 的概念

## 参考资源

- [ADK 官方文档 - Multi-tool Agent](https://google.github.io/adk-docs/get-started/quickstart/)
- [ADK Python API 文档](https://google.github.io/adk-docs/api-reference/python/)
- [ADK GitHub 仓库](https://github.com/google/adk-python)



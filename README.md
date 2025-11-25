# ADK 学习项目

Google Agent Development Kit (ADK) 学习项目。

## 项目结构

```
learn-adk-for-beginners/
├── code/                                  # 代码目录
│   ├── env/                               # Python 虚拟环境
│   ├── lesson-0-init/                     # Lesson 0: 环境配置
│   ├── lesson-1-multi-tool-agent/         # Lesson 1: 多工具智能体
│   ├── lesson-2-agent-team/               # Lesson 2: 多智能体协作
│   ├── lesson-3-memory-and-safety/        # Lesson 3: 记忆与安全
│   ├── lesson-4-streaming-agent/          # Lesson 4: 流式智能体
│   ├── lesson-5-llm-agent/                # Lesson 5: LLM 智能体
│   ├── lesson-6-sequential-agent/         # Lesson 6: 顺序工作流智能体
│   ├── lesson-7-loop-agent/               # Lesson 7: 循环工作流智能体
│   ├── lesson-8-parallel-agent/           # Lesson 8: 并行工作流智能体
│   ├── lesson-9-custom-agent/             # Lesson 9: 自定义智能体
│   ├── lesson-10-multi-agent/             # Lesson 10: 多智能体系统
│   ├── lesson-11-config-agent/            # Lesson 11: 配置式 Agent
│   ├── lesson-12-custom-tools/            # Lesson 12: 自定义工具
│   ├── .env.example                       # 环境变量模板
│   ├── requirements.txt                   # 依赖列表
│   └── hello_adk.py                       # 示例代码
├── docs/                                  # 教程文档
│   ├── lesson-0-init.md                   # Lesson 0: 环境配置教程
│   ├── lesson-1-multi-tool-agent.md       # Lesson 1: 多工具智能体教程
│   ├── lesson-2-agent-team.md             # Lesson 2: 多智能体协作教程
│   ├── lesson-3-memory-and-safety.md      # Lesson 3: 记忆与安全教程
│   ├── lesson-4-streaming-agent.md        # Lesson 4: 流式智能体教程
│   ├── lesson-5-llm-agent.md              # Lesson 5: LLM 智能体教程
│   ├── lesson-6-sequential-agent.md       # Lesson 6: 顺序工作流智能体教程
│   ├── lesson-7-loop-agent.md             # Lesson 7: 循环工作流智能体教程
│   ├── lesson-8-parallel-agent.md         # Lesson 8: 并行工作流智能体教程
│   ├── lesson-9-custom-agent.md           # Lesson 9: 自定义智能体教程
│   ├── lesson-10-multi-agent.md           # Lesson 10: 多智能体系统教程
│   ├── lesson-11-config-agent.md          # Lesson 11: 配置式 Agent 教程
│   └── lesson-12-custom-tools.md          # Lesson 12: 自定义工具教程
└── README.md
```

## 快速开始

### 1. 进入项目并激活虚拟环境

```powershell
# 从 ADK学习 文件夹开始
cd learn-adk-for-beginners\code

# 激活虚拟环境（PowerShell）
.\env\Scripts\Activate.ps1

# 如果使用 CMD：
# .\env\Scripts\activate.bat
```

### 2. 安装依赖

```bash
# 确保在 learn-adk-for-beginners\code 目录下
pip install -r requirements.txt
```

### 3. 配置火山引擎 API

1. 访问 [火山引擎控制台](https://console.volcengine.com/)
2. 获取 API Key 和 Endpoint ID

```bash
# 复制模板
copy .env.example .env

# 编辑 .env 文件，填入：
# VOLCENGINE_API_KEY=your_volcengine_api_key_here
# VOLCENGINE_ENDPOINT_ID=your_endpoint_id_here
```

### 4. 运行测试

```bash
# 运行示例
python hello_adk.py

# 或运行 lesson-0-init 测试脚本
python lesson-0-init/test_agent.py
```

### 5. 学习课程

**Lesson 0: 环境配置**
```bash
# 查看教程：learn-adk-for-beginners\docs\lesson-0-init.md

# 确保在 learn-adk-for-beginners\code 目录下
python lesson-0-init/test_agent.py
```

**Lesson 1: 多工具智能体**
```bash
# 查看教程：learn-adk-for-beginners\docs\lesson-1-multi-tool-agent.md

# 确保在 learn-adk-for-beginners\code 目录下，且虚拟环境已激活
# 使用开发界面（推荐）
adk web

# 或使用终端
adk run lesson-1-multi-tool-agent
```

**Lesson 2: 多智能体协作 (Agent Team)**
```bash
# 查看教程：learn-adk-for-beginners\docs\lesson-2-agent-team.md

# 确保在 learn-adk-for-beginners\code 目录下，且虚拟环境已激活
# 使用开发界面（推荐）
adk web

# 或使用终端
adk run lesson-2-agent-team
```

**Lesson 3: 记忆与安全 (Memory and Safety)**
```bash
# 查看教程：learn-adk-for-beginners\docs\lesson-3-memory-and-safety.md

# 确保在 learn-adk-for-beginners\code 目录下，且虚拟环境已激活
# 使用开发界面（推荐）
adk web

# 或使用终端
adk run lesson-3-memory-and-safety
```

**Lesson 4: 流式智能体 (Streaming Agent)**
```bash
# 查看教程：learn-adk-for-beginners\docs\lesson-4-streaming-agent.md

# 确保在 learn-adk-for-beginners\code 目录下，且虚拟环境已激活
# 使用开发界面（推荐）
adk web

# 或使用终端
adk run lesson-4-streaming-agent
```

**Lesson 5: LLM 智能体 (LLM Agent)**
```bash
# 查看教程：learn-adk-for-beginners\docs\lesson-5-llm-agent.md

# 确保在 learn-adk-for-beginners\code 目录下，且虚拟环境已激活
# 使用开发界面（推荐）
adk web

# 或使用终端
adk run lesson-5-llm-agent
```

**Lesson 6: 顺序工作流智能体 (Sequential Agent)**
```bash
# 查看教程：learn-adk-for-beginners\docs\lesson-6-sequential-agent.md

# 确保在 learn-adk-for-beginners\code 目录下，且虚拟环境已激活
# 使用开发界面（推荐）
adk web

# 或使用终端
adk run lesson-6-sequential-agent
```

**Lesson 7: 循环工作流智能体 (Loop Agent)**
```bash
# 查看教程：learn-adk-for-beginners\docs\lesson-7-loop-agent.md

# 确保在 learn-adk-for-beginners\code 目录下，且虚拟环境已激活
# 使用开发界面（推荐）
adk web

# 或使用终端
adk run lesson-7-loop-agent
```

**Lesson 8: 并行工作流智能体 (Parallel Agent)**
```bash
# 查看教程：learn-adk-for-beginners\docs\lesson-8-parallel-agent.md

# 确保在 learn-adk-for-beginners\code 目录下，且虚拟环境已激活
# 使用开发界面（推荐）
adk web

# 或使用终端
adk run lesson-8-parallel-agent
```

**Lesson 9: 自定义智能体 (Custom Agent)**
```bash
# 查看教程：learn-adk-for-beginners\docs\lesson-9-custom-agent.md

# 确保在 learn-adk-for-beginners\code 目录下，且虚拟环境已激活
# 使用开发界面（推荐）
adk web

# 或使用终端
adk run lesson-9-custom-agent
```

**Lesson 10: 多智能体系统 (Multi-Agent)**
```bash
# 查看教程：learn-adk-for-beginners\docs\lesson-10-multi-agent.md

# 确保在 learn-adk-for-beginners\code 目录下，且虚拟环境已激活
# 使用开发界面（推荐）
adk web

# 或使用终端
adk run lesson-10-multi-agent
```

**Lesson 11: 配置式 Agent (Config Agent)**
```bash
# 查看教程：learn-adk-for-beginners\docs\lesson-11-config-agent.md

# 确保在 learn-adk-for-beginners\code 目录下，且虚拟环境已激活
# 使用开发界面（推荐）
adk web

# 或使用终端
adk run lesson-11-config-agent
```

**Lesson 12: 自定义工具 (Custom Tools)**
```bash
# 查看教程：learn-adk-for-beginners\docs\lesson-12-custom-tools.md

# 确保在 learn-adk-for-beginners\code 目录下，且虚拟环境已激活
# 使用开发界面（推荐）
adk web

# 或使用终端
adk run lesson-12-custom-tools
```

## 参考资源

- [ADK 官方文档](https://google.github.io/adk-docs/)
- [ADK GitHub](https://github.com/google/adk-python)
- [火山引擎控制台](https://console.volcengine.com/)
- [LiteLLM 文档](https://docs.litellm.ai/)

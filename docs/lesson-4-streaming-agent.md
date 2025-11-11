# Lesson 4: Streaming Agent (流式Agent)

本课程基于 [ADK官方Java Streaming教程](https://google.github.io/adk-docs/get-started/streaming/quickstart-streaming-java/)。

## ⚠️ 重要：模型支持说明

| 功能 | 火山引擎模型 | Gemini 模型 |
|------|------------|------------|
| **文本流式** | ✅ 完全支持 | ✅ 完全支持 |
| **音频流式 (BIDI)** | ❌ 不支持 | ✅ 完全支持 |

**原因：** ADK 的 BIDI 音频流式依赖 **Gemini Live API**，火山引擎及其他第三方模型不支持此协议。

**建议：**
- 使用火山引擎模型学习**文本流式**（本课程第一、二部分）
- 需要学习**音频流式**请切换到 Gemini 模型（见第三部分说明）

---

## 课程目标

学习如何创建支持流式响应的Agent，包括：
1. **文本流式** - 使用 Dev UI 测试文本流式输出（所有模型支持）
2. **音频流式** - 创建自定义双向语音对话应用（仅 Gemini 模型）

## 前置要求

- ✅ 完成 Lesson 0-3
- ✅ 虚拟环境已激活
- ✅ ADK 已正确安装

## 项目结构

```
learn-adk-for-beginners\code\lesson-4-streaming-agent\
├── __init__.py           # 包初始化
├── agent.py              # Science Teacher Agent 定义
└── live_audio_app.py     # 自定义音频应用（可选）
```

---

## 第一部分：创建Agent

### 1. Agent代码

`agent.py` 中的Agent定义非常简单，**不需要任何流式相关的特殊代码**：

```python
root_agent = Agent(
    name="science_teacher_agent",
    model=LiteLlm(
        model=f"volcengine/{endpoint_id}",
        temperature=0.7,
    ),
    description="Science teacher agent that explains concepts to kids and teenagers.",
    instruction=(
        "You are a helpful science teacher that explains science concepts to kids and teenagers. "
        "Make your explanations clear, engaging, and age-appropriate. "
        "Use examples and analogies to help students understand complex topics. "
        "Answer in Chinese when user asks in Chinese, otherwise answer in English."
    ),
)
```

> **重要**: 官方教程明确指出："text streaming is a built-in feature of ADK Agents, requiring no additional specific code"

---

## 第二部分：使用 Dev UI 测试文本流式

### 1. 启动 Dev UI

```bash
# 确保在 learn-adk-for-beginners\code 目录下
cd learn-adk-for-beginners\code

# 激活虚拟环境
.\env\Scripts\Activate.ps1

# 启动 Dev UI
adk web
# Windows 遇到错误使用: adk web --no-reload
```

### 2. 在浏览器中测试

1. 打开浏览器访问 `http://localhost:8000`
2. 在左上角下拉菜单选择 `lesson-4-streaming-agent`
3. **点击右上角的 "Token Streaming" 开关**
4. 输入问题，例如：
   - "What's the electron?" (英文)
   - "？" (中文)

你会看到回答逐字显示（流式效果）。

### 3. 停止服务

在终端按 `Ctrl+C` 停止。

---

## 第三部分：创建自定义音频应用

> **⚠️ 注意：** 此部分需要 **Gemini 模型**。如使用火山引擎模型，请跳过此部分或先切换模型。

### 切换到 Gemini 模型（可选）

如果你想体验音频流式功能，需要修改 `agent.py`：

```python
# 修改前（火山引擎）
from google.adk.models.lite_llm import LiteLlm
model=LiteLlm(model=f"volcengine/{endpoint_id}", ...)

# 修改后（Gemini）
from google.adk.models.gemini_llm import Gemini
model=Gemini(model="gemini-2.0-flash-exp")  # 或 "gemini-2.0-flash-live-001"
```

并在 `.env` 文件中配置：
```bash
GOOGLE_API_KEY=your_google_api_key_here
GOOGLE_GENAI_USE_VERTEXAI=FALSE
```

获取 API Key：访问 [Google AI Studio](https://makersuite.google.com/app/apikey)

---

### 1. 安装音频依赖

```bash
# 安装 PyAudio
pip install pyaudio
```

**Windows安装注意事项：**
如果 `pip install pyaudio` 失败，可以尝试：
1. 下载预编译的wheel文件
2. 或使用 `conda install pyaudio`

### 2. 运行音频应用

```bash
# 确保在 lesson-4-streaming-agent 目录下
cd lesson-4-streaming-agent

# 运行音频应用
python live_audio_app.py
```

### 3. 使用说明

程序启动后会看到：

```
Initializing microphone input and speaker output...
Conversation started. Press Ctrl+C to stop...
Microphone initialized. Start speaking...
------------------------------------------------------------
```

**开始对话：**
- 直接对着麦克风说话，例如："What's the electron?"
- Agent会实时语音回答
- 按 `Ctrl+C` 停止对话

---

## 核心概念

### 1. 文本流式 (Text Streaming)

- **内置功能** - Agent无需特殊配置
- **Dev UI支持** - 通过UI开关启用
- **用户体验** - 回答逐字显示，实时反馈

### 2. 音频流式 (Audio Streaming)

使用 **BIDI (Bidirectional) 模式**：

```python
run_config = RunConfig(
    streaming_mode=StreamingMode.BIDI,
    response_modalities=["AUDIO"],
    speech_config=types.SpeechConfig(
        voice_config=types.VoiceConfig(
            prebuilt_voice_config=types.PrebuiltVoiceConfig(
                voice_name="Aoede"
            )
        ),
        language_code="en-US"
    )
)
```

### 3. LiveRequestQueue

用于双向实时通信：

```python
live_request_queue = LiveRequestQueue()

# 发送音频数据
audio_blob = types.Blob(data=audio_data, mime_type="audio/pcm")
live_request_queue.send_realtime(audio_blob)

# 接收音频响应
async for event in runner.run_live(session, live_request_queue, run_config):
    # 处理音频事件
    ...
```

---

## 常见问题

### Q1: Dev UI 看不到流式效果？

**A:** 确保点击了右上角的 "Token Streaming" 开关。

### Q2: PyAudio 安装失败？

**A:** Windows用户可能需要：
```bash
# 使用预编译版本
pip install pipwin
pipwin install pyaudio
```

或使用 Conda:
```bash
conda install pyaudio
```

### Q3: 音频应用报错 "Live connection is not supported"？

**A:** 这表示你使用的模型不支持 Live API。解决方案：
1. **确认使用 Gemini 模型**（不是火山引擎）
2. 修改 `agent.py` 使用 `Gemini(model="gemini-2.0-flash-exp")`
3. 配置 `GOOGLE_API_KEY` 环境变量

### Q4: Agent持续说话不停或音频有问题？

**A:** 
1. **使用耳机**避免扬声器声音被麦克风捕获（回声）
2. 检查麦克风和扬声器是否正常
3. 确认没有其他程序占用音频设备
4. 确认 PyAudio 已正确安装

### Q5: 为什么需要 `live_audio_app.py`？

**A:** 
- `agent.py` = Agent 定义（支持文本流式）
- `live_audio_app.py` = 音频应用（管理麦克风和扬声器，实现语音对话）

`live_audio_app.py` 等价于官方 Java 教程的 `LiveAudioRun.java`，负责音频输入输出处理。

---

## 总结

根据[官方教程](https://google.github.io/adk-docs/get-started/streaming/quickstart-streaming-java/)：

> "Streaming for ADK enables developers to create agents capable of low-latency, bidirectional voice and video communication, enhancing interactive experiences."

**本课程学习了：**

✅ **文本流式** - 内置功能，通过 Dev UI 测试（所有模型支持）  
✅ **音频流式** - 自定义双向语音应用（需 Gemini 模型）  

---

## 🎉 恭喜！

你已经完成了 ADK Streaming Agent 的学习！

## 参考资源

- [ADK官方Streaming教程 (Java)](https://google.github.io/adk-docs/get-started/streaming/quickstart-streaming-java/)
- [ADK Streaming配置文档](https://google.github.io/adk-docs/streaming/configuration/)
- [Gemini Live API文档](https://cloud.google.com/vertex-ai/generative-ai/docs/live-api)
- [PyAudio文档](https://people.csail.mit.edu/hubert/pyaudio/docs/)



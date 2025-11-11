# Lesson 0: ADK 环境配置

## 课程目标

本课程将指导你完成 Google Agent Development Kit (ADK) 的环境配置，包括：
1. 创建和激活 Python 虚拟环境
2. 安装 ADK 和相关依赖
3. 配置火山引擎豆包大模型凭证
4. 验证安装并测试 Agent

## 前置要求

- Python 3.9 或更高版本
- 已安装 pip
- 火山引擎账号（用于访问豆包大模型）或其他 LLM 服务提供商账号

## 步骤 1: 创建虚拟环境

虚拟环境可以让你的项目依赖保持独立，不会影响系统的 Python 环境。

### Windows PowerShell:
```powershell
# 从 ADK学习 文件夹开始，进入项目目录
cd learn-adk-for-beginners\code

# 创建虚拟环境（如果还没创建）
python -m venv env

# 激活虚拟环境
.\env\Scripts\Activate.ps1
```

### Windows CMD:
```cmd
# 从 ADK学习 文件夹开始
cd learn-adk-for-beginners\code
python -m venv env
.\env\Scripts\activate.bat
```

激活成功后，命令提示符前面会出现 `(env)` 标识。

## 步骤 2: 安装依赖包

确保虚拟环境已激活，然后安装所需的 Python 包。

### 安装命令：

```bash
# 确保在 learn-adk-for-beginners\code 目录下，且虚拟环境已激活
pip install --upgrade pip
pip install -r requirements.txt
```

这将安装：
- `google-adk`: ADK 核心库
- `litellm`: LLM 统一接口，用于接入火山引擎等模型
- `python-dotenv`: 环境变量管理工具

安装过程可能需要几分钟，请耐心等待。

### 验证 Python 版本

```bash
python lesson-0-init/verify_python.py
```

## 步骤 3: 配置火山引擎凭证

### 获取火山引擎 API 凭证

1. 访问 [火山引擎控制台](https://console.volcengine.com/)
2. 创建或选择模型推理服务
3. 获取 API Key 和 Endpoint ID
4. 在 `learn-adk-for-beginners\code` 目录下，复制 `.env.example` 文件并重命名为 `.env`

```powershell
# 确保在 learn-adk-for-beginners\code 目录下
# PowerShell
copy .env.example .env

# 或者使用 CMD
# copy .env.example .env
```

5. 编辑 `.env` 文件，填入你的实际配置：
```env
VOLCENGINE_API_KEY=your_volcengine_api_key_here
VOLCENGINE_ENDPOINT_ID=your_endpoint_id_here
```

**重要提示：** 
- `.env` 文件包含敏感信息，已添加到 `.gitignore`，请勿提交到 Git
- 将 `your_volcengine_api_key_here` 和 `your_endpoint_id_here` 替换为实际的值


## 步骤 4: 验证安装

运行以下代码来验证 ADK 是否正确安装并配置。

### 验证 ADK 安装

```bash
python lesson-0-init/verify_adk.py
```

### 检查环境变量配置

```bash
python lesson-0-init/check_env.py
```

## 步骤 5: 创建并测试 Agent

运行完整的 Agent 测试，包括创建 Agent 和执行测试对话：

```bash
python lesson-0-init/test_agent.py
```

这个脚本会：
- 🔐 加载环境配置
- 🤖 创建 Agent
- ⚙️  初始化 Runner
- 🧪 执行测试对话
- 📊 显示结果

## 总结

恭喜！你已经完成了 ADK 环境的配置。现在你已经：

✅ 创建并激活了 Python 虚拟环境  
✅ 安装了 ADK 和相关依赖  
✅ 配置了火山引擎凭证  
✅ 验证了安装并成功运行了第一个 Agent  

### 常用命令速查

**激活虚拟环境:**
```powershell
# 从 ADK学习 文件夹开始
cd learn-adk-for-beginners\code

# PowerShell
.\env\Scripts\Activate.ps1

# CMD
.\env\Scripts\activate.bat
```

**运行 Python 脚本:**
```bash
# 确保在 learn-adk-for-beginners\code 目录下
python your_script.py
```

### 参考资源

- [ADK 官方文档](https://google.github.io/adk-docs/)
- [ADK GitHub 仓库](https://github.com/google/adk-python)
- [火山引擎控制台](https://console.volcengine.com/)
- [LiteLLM 文档](https://docs.litellm.ai/)

---

**提示:** 如果遇到问题，请检查：
1. 虚拟环境是否已激活
2. .env 文件是否正确配置
3. 火山引擎 API 密钥和 Endpoint ID 是否有效
4. 网络连接是否正常



# 云端伯乐 - AI 求职训练平台

一个面向求职者的全栈 AI 训练系统，提供：
- 🎤 **AI 模拟面试** - 多轮对话、语音交互、实时反馈
- 📝 **简历智能优化** - AI 解析、润色、个性化建议
- 🔍 **AI 搜索学习** - 岗位知识检索、智能题库
- 📊 **评估与成长** - 多维度评分、成长曲线、历史记录

当前支持 `Java 后端`、`Web 前端`、`Python`、`Go`、`算法` 等多个岗位。

---

## 功能特性

- 文本/语音双输入
- LangGraph 多轮提问与追问
- Doubao / DeepSeek LLM 支持
- Qwen ASR/TTS 语音能力
- 浏览器端 MediaPipe 视觉特征采集
- 结构化评估报告
- 历史记录与成长曲线

---

## 1. 环境要求

### 必装软件
- **Python 3.11+ 或 3.12+**
- **Node.js 18+**
- Windows PowerShell

### 需要准备的 API 密钥

| 服务 | 变量名 | 获取地址 | 说明 |
|------|--------|----------|------|
| 火山引擎 Ark | `SF_API_KEY` / `ARK_API_KEY` | https://console.volcengine.com/ark | 用于大模型推理 |
| 通义千问 DashScope | `QWEN_AUDIO_API_KEY` | https://dashscope.console.aliyun.com | 用于 ASR 语音识别和 TTS 语音合成 |
| Tavily (可选) | `TAVILY_API_KEY` | https://tavily.com | 用于 AI 搜索功能 |
| MySQL (可选) | `MYSQL_*` | 自建或云数据库 | 用于数据持久化，默认使用 SQLite |

---

## 2. 快速开始

### 步骤 1：配置环境变量

1. 复制 `.env.example` 为 `.env`（已为你准备好）
2. 打开 `.env` 文件，填写以下必填项：

```env
# ========== 大模型配置 ==========
SF_API_KEY=your_ark_api_key_here          # 必填：火山引擎 Ark API Key
SF_LLM_MODEL=doubao-seed-2-0-pro-260215   # 模型 ID，或使用 ep-xxxxxx 接入点

# ========== 语音服务配置 ==========
QWEN_AUDIO_API_KEY=your_dashscope_api_key_here  # 必填：通义千问 API Key
```

**可选配置**（根据需要填写）：
```env
# ========== 搜索服务 ==========
TAVILY_API_KEY=your_tavily_api_key_here

# ========== 数据库配置（默认 SQLite） ==========
MYSQL_HOST=your-mysql-host
MYSQL_USER=your-mysql-user
MYSQL_PASSWORD=your-mysql-password
MYSQL_DATABASE=interview
```

### 步骤 2：安装依赖并启动

**方式一：使用项目脚本（推荐）**
```powershell
# 启动后端
powershell -ExecutionPolicy Bypass -File .\scripts\dev-backend.ps1

# 启动前端（新开终端）
powershell -ExecutionPolicy Bypass -File .\scripts\dev-frontend.ps1
```

**方式二：手动启动**

后端启动：
```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python -m uvicorn backend.main:app --host 0.0.0.0 --port 8011
```

前端启动：
```powershell
cd frontend
npm install
npm run dev
```

### 步骤 3：验证服务

1. 打开浏览器访问：http://localhost:5173
2. 后端健康检查：http://localhost:8011/health

健康检查返回示例：
```json
{
  "status": "ok",
  "llm_provider": "doubao_ark_compatible",
  "asr_provider": "qwen_dashscope",
  "tts_provider": "qwen_dashscope",
  "sf_api_configured": true,
  "sf_llm_model_configured": true,
  "qwen_audio_api_configured": true
}
```

---

## 3. 技术栈

### 前端
- Vue 3 + TypeScript
- Vite
- MediaPipe Tasks Vision
- WebSocket
- ECharts (图表)

### 后端
- FastAPI
- LangGraph
- SQLite / MySQL
- httpx
- Uvicorn

### 模型与能力
- LLM: Doubao / DeepSeek
- ASR: qwen3-asr-flash
- TTS: qwen3-tts-flash

---

## 4. 项目结构

```text
云端伯乐/
├── backend/
│   ├── langgraph/           # Agent 编排
│   ├── services/            # 业务服务
│   ├── main.py              # FastAPI 入口
│   └── config.py            # 配置管理
├── frontend/
│   ├── src/
│   │   ├── views/           # 页面组件
│   │   ├── components/      # 通用组件
│   │   └── composables/     # 组合式函数
│   └── package.json
├── interview_system/        # 题库与知识库
├── docs/                    # 技术文档
├── .env.example             # 环境变量模板
└── README.md
```

---

## 5. 常见问题

### Q: 页面显示"未连接"
A: 检查：
- 后端是否启动在 `8011` 端口
- 浏览器控制台是否有 WebSocket 报错
- 尝试 `Ctrl+F5` 强制刷新页面

### Q: 健康检查显示 `sf_api_configured: false`
A: 说明 `.env` 文件中的 `SF_API_KEY` 未正确配置，请重新检查并重启后端。

### Q: 语音功能不工作
A: 检查 `QWEN_AUDIO_API_KEY` 是否正确配置，浏览器是否授权麦克风权限。

### Q: 如何切换使用 DeepSeek 模型？
A: 在 `.env` 中修改：
```env
SF_API_BASE=https://api.siliconflow.cn/v1
SF_LLM_MODEL=Pro/deepseek-ai/DeepSeek-V3.2
SF_API_KEY=your_siliconflow_key
```

---

## 6. License

MIT License

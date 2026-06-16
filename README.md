# AI 视频内容创作助手 - 轻量版

## 项目简介

基于 Claude + Stable Diffusion 的自动化短视频生成工具，轻量级架构，适合个人部署和快速验证。

## 技术栈（精简版）

- **后端**: FastAPI (单体应用)
- **前端**: React + Vite
- **AI**: Claude API + Replicate API (无需自建GPU)
- **数据库**: SQLite (轻量化，后续可升级PostgreSQL)
- **文件存储**: 本地存储 (可升级到S3)
- **任务队列**: 简化版异步处理 (无Celery依赖)

## 项目结构

```
ai-video-generator/
├── backend/              # FastAPI 后端
│   ├── app/
│   │   ├── main.py      # 应用入口
│   │   ├── models.py    # 数据模型
│   │   ├── services/    # 业务逻辑
│   │   │   ├── script_generator.py
│   │   │   ├── image_generator.py
│   │   │   ├── tts_service.py
│   │   │   └── video_composer.py
│   │   └── api/         # API路由
│   ├── requirements.txt
│   └── .env.example
├── frontend/            # React 前端
│   ├── src/
│   ├── package.json
│   └── vite.config.js
├── storage/             # 本地文件存储
│   ├── videos/
│   ├── images/
│   └── audio/
├── database.db          # SQLite 数据库
├── docker-compose.yml   # Docker 配置（可选）
└── README.md
```

## 快速开始

### 前置要求

- Python 3.10+
- Node.js 18+
- FFmpeg (视频处理)

### 1. 安装依赖

```bash
# 后端
cd backend
pip install -r requirements.txt

# 前端
cd ../frontend
npm install
```

### 2. 配置环境变量

```bash
cd backend
cp .env.example .env
# 编辑 .env 填入 API Keys
```

### 3. 启动服务

```bash
# 后端 (终端1)
cd backend
uvicorn app.main:app --reload --port 8000

# 前端 (终端2)
cd frontend
npm run dev
```

访问: http://localhost:5173

## 核心功能 (MVP)

- ✅ AI 脚本生成 (Claude)
- ✅ 场景图片生成 (Stable Diffusion)
- ✅ 文字转语音 (Edge TTS - 免费)
- ✅ 视频自动合成 (MoviePy + FFmpeg)
- ✅ 实时进度显示
- ✅ 视频预览播放

## 开发计划

- [x] 项目初始化
- [ ] 后端核心服务
- [ ] 前端界面开发
- [ ] 集成测试
- [ ] 部署文档

## License

MIT

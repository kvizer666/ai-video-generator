# 快速启动指南

## 环境要求

- Python 3.10+
- Node.js 18+
- FFmpeg (视频处理)

## 安装步骤

### 1. 安装 FFmpeg

**Windows**:
```bash
# 使用 Chocolatey
choco install ffmpeg

# 或下载: https://www.gyan.dev/ffmpeg/builds/
```

**Linux**:
```bash
sudo apt update
sudo apt install ffmpeg
```

**macOS**:
```bash
brew install ffmpeg
```

### 2. 配置后端

```bash
cd backend

# 创建虚拟环境
python -m venv venv

# 激活虚拟环境
# Windows:
venv\Scripts\activate
# Linux/macOS:
source venv/bin/activate

# 安装依赖
pip install -r requirements.txt

# 配置环境变量
cp .env.example .env
# 编辑 .env 文件，填入你的 API Keys:
# - ANTHROPIC_API_KEY: https://console.anthropic.com/
# - REPLICATE_API_TOKEN: https://replicate.com/account/api-tokens
```

### 3. 配置前端

```bash
cd frontend
npm install
```

### 4. 启动服务

**终端 1 - 后端**:
```bash
cd backend
source venv/bin/activate  # Windows: venv\Scripts\activate
uvicorn app.main:app --reload --port 8000
```

**终端 2 - 前端**:
```bash
cd frontend
npm run dev
```

访问: http://localhost:5173

## 获取 API Keys

### Anthropic Claude API
1. 访问: https://console.anthropic.com/
2. 注册并创建 API Key
3. 复制到 `.env` 的 `ANTHROPIC_API_KEY`

### Replicate API
1. 访问: https://replicate.com/
2. 注册并进入 Account Settings
3. 创建 API Token
4. 复制到 `.env` 的 `REPLICATE_API_TOKEN`

## 使用流程

1. **注册账户**: 访问 http://localhost:5173/register
2. **登录**: 输入用户名和密码
3. **创建项目**: 点击"创建新项目"
4. **填写信息**:
   - 视频主题（例如：如何学习Python）
   - 视频风格（教育/娱乐/营销/故事）
   - 时长（30-120秒）
   - 图像风格和配音
5. **等待生成**: 5-10分钟，实时显示进度
6. **预览下载**: 生成完成后可预览和下载视频

## 目录结构

```
ai-video-generator/
├── backend/              # FastAPI 后端
│   ├── app/
│   │   ├── main.py      # 应用入口
│   │   ├── models.py    # 数据模型
│   │   ├── database.py  # 数据库配置
│   │   ├── config.py    # 配置管理
│   │   ├── api/         # API 路由
│   │   └── services/    # 业务逻辑
│   └── requirements.txt
├── frontend/            # React 前端
│   ├── src/
│   │   ├── pages/       # 页面组件
│   │   ├── stores/      # 状态管理
│   │   ├── api/         # API 客户端
│   │   └── App.jsx
│   └── package.json
├── storage/             # 本地文件存储
│   ├── videos/
│   ├── images/
│   └── audio/
└── database.db          # SQLite 数据库
```

## 常见问题

### 1. FFmpeg 未找到
确保 FFmpeg 已安装并添加到系统 PATH。验证：
```bash
ffmpeg -version
```

### 2. 端口已被占用
修改端口：
- 后端: `backend/.env` 中修改 `PORT=8000`
- 前端: `frontend/vite.config.js` 中修改 `port: 5173`

### 3. API 调用失败
检查：
- `.env` 中的 API Keys 是否正确
- 网络连接是否正常
- API 额度是否充足

### 4. 视频生成失败
查看后端日志获取详细错误信息，常见原因：
- API Key 无效
- 网络超时
- 磁盘空间不足

## 成本估算

单个 60 秒视频约 $0.06：
- Claude 脚本生成: ~$0.015
- Stable Diffusion 图片(5张): ~$0.015
- Edge TTS 语音: 免费
- 视频合成: 本地处理

## 下一步优化

- [ ] 添加背景音乐生成
- [ ] 支持更多语言
- [ ] 视频模板库
- [ ] 批量生成功能
- [ ] 导出多种格式

## 技术支持

遇到问题？
- 查看日志: `backend/` 目录下的输出
- GitHub Issues: [创建 Issue]
- 邮箱: your-email@example.com

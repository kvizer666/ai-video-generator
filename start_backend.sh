#!/bin/bash

echo "🚀 启动 AI 视频生成器 - 后端服务"
echo "================================"

cd backend

# 检查虚拟环境
if [ ! -d "venv" ]; then
    echo "📦 创建 Python 虚拟环境..."
    python -m venv venv
fi

# 激活虚拟环境
echo "🔧 激活虚拟环境..."
source venv/bin/activate

# 安装依赖
echo "📥 安装依赖..."
pip install -r requirements.txt

# 检查 .env 文件
if [ ! -f ".env" ]; then
    echo "⚠️  未找到 .env 文件，请先配置："
    echo "   1. 复制 .env.example 为 .env"
    echo "   2. 填入你的 API Keys"
    exit 1
fi

# 启动服务
echo "✅ 启动后端服务..."
uvicorn app.main:app --reload --port 8000

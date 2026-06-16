#!/bin/bash

echo "🚀 启动 AI 视频生成器 - 前端服务"
echo "================================"

cd frontend

# 检查 node_modules
if [ ! -d "node_modules" ]; then
    echo "📦 安装前端依赖..."
    npm install
fi

# 启动开发服务器
echo "✅ 启动前端服务..."
npm run dev

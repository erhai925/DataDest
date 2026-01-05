#!/bin/bash
# 前端启动脚本

cd frontend
if [ ! -d "node_modules" ]; then
    echo "安装依赖..."
    npm install
fi

echo "启动前端服务..."
npm run dev






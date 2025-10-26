#!/bin/bash

# 小说漫画生成应用启动脚本

set -e

# 获取脚本所在目录的父目录(项目根目录)
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
PROJECT_DIR="$( cd "$SCRIPT_DIR/.." && pwd )"

# 切换到项目根目录
cd "$PROJECT_DIR"

echo "=========================================="
echo "小说漫画生成应用启动脚本"
echo "=========================================="
echo "项目目录: $PROJECT_DIR"
echo ""

# 检查Python版本
echo "检查Python版本..."
python_version=$(python3 --version 2>&1 | awk '{print $2}')
echo "Python版本: $python_version"

# 创建虚拟环境（如果不存在）
if [ ! -d "venv" ]; then
    echo "创建虚拟环境..."
    python3 -m venv venv
fi

# 激活虚拟环境
echo "激活虚拟环境..."
source venv/bin/activate

# 安装依赖
echo "安装依赖..."
pip install --upgrade pip
pip install -r requirements.txt

# 检查.env文件
if [ ! -f ".env" ]; then
    echo "警告: 未找到.env文件"
    echo "正在从.env.example创建.env文件..."
    cp .env.example .env
    echo "请编辑.env文件并添加您的API密钥:"
    echo "  - OPENAI_API_KEY"
    echo "  - STABILITY_API_KEY (可选)"
    echo "  - STABLE_DIFFUSION_API"
    echo ""
    echo "编辑完成后，请重新运行此脚本。"
    exit 1
fi

# 检查API密钥
if [ -z "$OPENAI_API_KEY" ]; then
    echo "从.env文件加载环境变量..."
    export $(cat .env | grep -v '^#' | xargs)
fi

if [ -z "$OPENAI_API_KEY" ]; then
    echo "错误: 未设置OPENAI_API_KEY"
    echo "请在.env文件中设置OPENAI_API_KEY"
    exit 1
fi

echo "OPENAI_API_KEY已设置"

# 创建必要的目录
echo "创建必要的目录..."
mkdir -p data uploads outputs temp

# 启动应用
echo ""
echo "=========================================="
echo "启动应用..."
echo "=========================================="
echo "应用将在 http://0.0.0.0:8000 启动"
echo "按 Ctrl+C 停止应用"
echo ""

python app.py


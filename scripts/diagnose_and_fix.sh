#!/bin/bash

# 获取脚本所在目录的父目录(项目根目录)
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
PROJECT_DIR="$( cd "$SCRIPT_DIR/.." && pwd )"

# 切换到项目根目录
cd "$PROJECT_DIR"

echo "================================"
echo "诊断和修复脚本"
echo "================================"
echo "项目目录: $PROJECT_DIR"
echo ""

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# 1. 检查Git状态
echo -e "${YELLOW}[1/7] 检查Git状态...${NC}"
git status --short
if [ $? -eq 0 ]; then
    echo -e "${GREEN}✓ Git状态正常${NC}"
else
    echo -e "${RED}✗ Git状态异常${NC}"
fi
echo ""

# 2. 拉取最新代码
echo -e "${YELLOW}[2/7] 拉取最新代码...${NC}"
git pull origin main
if [ $? -eq 0 ]; then
    echo -e "${GREEN}✓ 代码已更新${NC}"
else
    echo -e "${RED}✗ 拉取失败${NC}"
    exit 1
fi
echo ""

# 3. 检查文件完整性
echo -e "${YELLOW}[3/7] 检查关键文件...${NC}"
files=("app.py" "database.py" "frontend/app.js" "frontend/index.html" "frontend/style.css")
for file in "${files[@]}"; do
    if [ -f "$file" ]; then
        echo -e "${GREEN}✓ $file 存在${NC}"
    else
        echo -e "${RED}✗ $file 缺失${NC}"
    fi
done
echo ""

# 4. 创建必要的目录
echo -e "${YELLOW}[4/7] 创建必要的目录...${NC}"
mkdir -p uploads outputs temp data/novels data/tasks data/results
echo -e "${GREEN}✓ 目录已创建${NC}"
echo ""

# 5. 检查Python依赖
echo -e "${YELLOW}[5/7] 检查Python依赖...${NC}"
if command -v python3 &> /dev/null; then
    python3 -c "import fastapi, pydantic, uvicorn" 2>/dev/null
    if [ $? -eq 0 ]; then
        echo -e "${GREEN}✓ Python依赖正常${NC}"
    else
        echo -e "${YELLOW}⚠ 部分依赖缺失,尝试安装...${NC}"
        pip3 install -r requirements.txt
    fi
else
    echo -e "${RED}✗ Python3未安装${NC}"
fi
echo ""

# 6. 检查环境变量
echo -e "${YELLOW}[6/7] 检查环境变量...${NC}"
if [ -f ".env" ]; then
    echo -e "${GREEN}✓ .env 文件存在${NC}"
    if grep -q "OPENAI_API_KEY" .env; then
        echo -e "${GREEN}✓ API密钥已配置${NC}"
    else
        echo -e "${RED}✗ API密钥未配置${NC}"
    fi
else
    echo -e "${YELLOW}⚠ .env 文件不存在,从示例创建...${NC}"
    if [ -f ".env.example" ]; then
        cp .env.example .env
        echo -e "${YELLOW}⚠ 请编辑 .env 文件填写API密钥${NC}"
    fi
fi
echo ""

# 7. 显示文件哈希值
echo -e "${YELLOW}[7/7] 验证文件版本...${NC}"
echo "app.py MD5: $(md5sum app.py | cut -d' ' -f1)"
echo "frontend/app.js MD5: $(md5sum frontend/app.js | cut -d' ' -f1)"
echo ""

# 最终提示
echo "================================"
echo -e "${GREEN}诊断完成!${NC}"
echo "================================"
echo ""
echo "下一步操作:"
echo "1. 如果应用正在运行,请先停止 (Ctrl+C)"
echo "2. 启动应用: python3 app.py"
echo "3. 打开浏览器: http://localhost:8000"
echo "4. ${RED}重要: 清除浏览器缓存 (Ctrl+Shift+R)${NC}"
echo "5. 测试所有功能"
echo ""
echo "如果仍有问题,请检查:"
echo "- 浏览器开发者工具 (F12) 的Console和Network标签"
echo "- 应用日志输出"
echo "- .env 文件中的API密钥是否正确"
echo ""


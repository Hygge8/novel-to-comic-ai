#!/bin/bash
# 中文字体安装脚本

echo "================================"
echo "中文字体安装脚本"
echo "================================"

# 检测操作系统
if [[ "$OSTYPE" == "linux-gnu"* ]]; then
    echo "检测到Linux系统"
    
    # 检测发行版
    if [ -f /etc/debian_version ]; then
        echo "Debian/Ubuntu系统，使用apt安装..."
        sudo apt-get update
        sudo apt-get install -y fonts-noto-cjk fonts-wqy-microhei fonts-wqy-zenhei
        echo "✓ 中文字体安装完成"
    elif [ -f /etc/redhat-release ]; then
        echo "RedHat/CentOS系统，使用yum安装..."
        sudo yum install -y google-noto-sans-cjk-fonts wqy-microhei-fonts wqy-zenhei-fonts
        echo "✓ 中文字体安装完成"
    else
        echo "⚠ 未识别的Linux发行版，请手动安装中文字体"
    fi
    
elif [[ "$OSTYPE" == "darwin"* ]]; then
    echo "检测到macOS系统"
    
    # 检查是否安装了Homebrew
    if command -v brew &> /dev/null; then
        echo "使用Homebrew安装字体..."
        brew tap homebrew/cask-fonts
        brew install --cask font-noto-sans-cjk-sc
        echo "✓ 中文字体安装完成"
    else
        echo "⚠ 未安装Homebrew，macOS系统已自带中文字体"
        echo "如需安装更多字体，请先安装Homebrew: https://brew.sh"
    fi
    
elif [[ "$OSTYPE" == "msys" || "$OSTYPE" == "cygwin" ]]; then
    echo "检测到Windows系统"
    echo "Windows系统通常已自带中文字体（微软雅黑、宋体等）"
    echo "如果字体显示异常，请从控制面板安装中文语言包"
    
else
    echo "⚠ 未识别的操作系统: $OSTYPE"
fi

echo ""
echo "================================"
echo "字体安装完成！"
echo "================================"
echo ""
echo "已安装的中文字体："

# 列出已安装的中文字体
if [[ "$OSTYPE" == "linux-gnu"* ]]; then
    fc-list :lang=zh | head -10
elif [[ "$OSTYPE" == "darwin"* ]]; then
    system_profiler SPFontsDataType | grep -i "chinese\|cjk\|noto" | head -10
fi

echo ""
echo "提示：重启应用后字体将生效"


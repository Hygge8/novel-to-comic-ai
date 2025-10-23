@echo off
REM 小说漫画生成应用启动脚本 (Windows)

echo ==========================================
echo 小说漫画生成应用启动脚本
echo ==========================================

REM 检查Python版本
echo 检查Python版本...
python --version

REM 创建虚拟环境（如果不存在）
if not exist "venv" (
    echo 创建虚拟环境...
    python -m venv venv
)

REM 激活虚拟环境
echo 激活虚拟环境...
call venv\Scripts\activate.bat

REM 安装依赖
echo 安装依赖...
python -m pip install --upgrade pip
pip install -r requirements.txt

REM 检查.env文件
if not exist ".env" (
    echo 警告: 未找到.env文件
    echo 正在从.env.example创建.env文件...
    copy .env.example .env
    echo 请编辑.env文件并添加您的API密钥:
    echo   - OPENAI_API_KEY
    echo   - STABILITY_API_KEY (可选)
    echo   - STABLE_DIFFUSION_API
    echo.
    echo 编辑完成后，请重新运行此脚本。
    pause
    exit /b 1
)

echo.
echo ==========================================
echo 启动应用...
echo ==========================================
echo 应用将在 http://0.0.0.0:8000 启动
echo 按 Ctrl+C 停止应用
echo.

python app.py

pause


# 脚本工具

本目录包含项目的实用脚本。

## 📁 文件说明

| 脚本 | 说明 | 用途 |
|------|------|------|
| [run.sh](run.sh) | 应用启动脚本 | 快速启动应用 |
| [install_fonts.sh](install_fonts.sh) | 字体安装脚本 | 安装中文字体支持 |
| [diagnose_and_fix.sh](diagnose_and_fix.sh) | 诊断和修复脚本 | 自动检查和修复常见问题 |

## 🚀 使用方法

### 1. 启动应用

```bash
./scripts/run.sh
```

或

```bash
cd scripts
./run.sh
```

**功能**:
- 检查Python环境
- 检查依赖包
- 启动FastAPI应用
- 显示访问地址

### 2. 安装中文字体

```bash
./scripts/install_fonts.sh
```

**功能**:
- 下载并安装中文字体
- 配置字体缓存
- 支持PDF中文显示

**适用系统**:
- Ubuntu/Debian
- CentOS/RHEL
- macOS

### 3. 诊断和修复

```bash
./scripts/diagnose_and_fix.sh
```

**功能**:
- ✅ 检查Git状态
- ✅ 验证代码版本
- ✅ 检查文件完整性
- ✅ 验证目录权限
- ✅ 检查Python依赖
- ✅ 验证环境变量
- ✅ 自动修复常见问题

**输出示例**:
```
[✓] Git状态正常
[✓] 代码已更新
[✓] 关键文件存在
[✓] 目录已创建
[✓] Python依赖正常
[✓] 环境变量已配置

所有检查通过! 应用应该可以正常运行。
```

## 🔧 脚本详解

### run.sh

**完整流程**:
1. 检查Python版本 (需要3.8+)
2. 检查必要的依赖包
3. 创建必要的目录
4. 启动Uvicorn服务器
5. 显示访问地址

**环境变量**:
- `APP_HOST`: 服务器地址 (默认: 0.0.0.0)
- `APP_PORT`: 服务器端口 (默认: 8000)
- `DEBUG`: 调试模式 (默认: false)

**示例**:
```bash
# 使用默认配置
./scripts/run.sh

# 自定义端口
APP_PORT=8080 ./scripts/run.sh

# 开启调试模式
DEBUG=true ./scripts/run.sh
```

### install_fonts.sh

**支持的字体**:
- Noto Sans CJK (思源黑体)
- Noto Serif CJK (思源宋体)
- WenQuanYi Micro Hei (文泉驿微米黑)

**安装位置**:
- Linux: `/usr/share/fonts/`
- macOS: `~/Library/Fonts/`

**注意事项**:
- 需要sudo权限 (Linux)
- 下载大小约50-100MB
- 安装后需要重启应用

### diagnose_and_fix.sh

**检查项目**:

1. **Git状态**
   - 是否在Git仓库中
   - 是否有未提交的更改
   - 当前分支和提交

2. **代码版本**
   - 关键文件的MD5哈希
   - 是否与最新版本一致

3. **文件完整性**
   - app.py
   - database.py
   - frontend/app.js
   - index.html

4. **目录结构**
   - data/
   - uploads/
   - outputs/
   - temp/

5. **Python依赖**
   - fastapi
   - uvicorn
   - python-multipart
   - openai

6. **环境变量**
   - OPENAI_API_KEY
   - QINIU_API_KEY
   - STABLE_DIFFUSION_API

**自动修复**:
- 创建缺失的目录
- 设置正确的权限
- 提示安装缺失的依赖

## 📋 使用场景

### 场景1: 首次部署

```bash
# 1. 克隆仓库
git clone https://github.com/Hygge8/sd_test.git
cd sd_test

# 2. 安装依赖
pip install -r requirements.txt

# 3. 安装字体 (可选)
./scripts/install_fonts.sh

# 4. 配置环境变量
cp .env.example .env
# 编辑 .env 文件

# 5. 启动应用
./scripts/run.sh
```

### 场景2: 更新代码后

```bash
# 1. 拉取最新代码
git pull origin main

# 2. 运行诊断
./scripts/diagnose_and_fix.sh

# 3. 重启应用
./scripts/run.sh
```

### 场景3: 遇到问题时

```bash
# 1. 运行诊断脚本
./scripts/diagnose_and_fix.sh

# 2. 根据提示修复问题

# 3. 重启应用
./scripts/run.sh
```

## 🔐 权限设置

确保脚本有执行权限:

```bash
chmod +x scripts/*.sh
```

或单独设置:

```bash
chmod +x scripts/run.sh
chmod +x scripts/install_fonts.sh
chmod +x scripts/diagnose_and_fix.sh
```

## 🐛 故障排除

### 问题1: 脚本无法执行

**错误**: `Permission denied`

**解决**:
```bash
chmod +x scripts/脚本名.sh
```

### 问题2: Python版本不符

**错误**: `Python 3.8+ is required`

**解决**:
```bash
# 安装Python 3.8+
# Ubuntu/Debian
sudo apt install python3.8

# macOS
brew install python@3.8
```

### 问题3: 依赖包缺失

**错误**: `ModuleNotFoundError: No module named 'xxx'`

**解决**:
```bash
pip install -r requirements.txt
```

## 📚 相关文档

- [快速开始](../docs/setup/QUICKSTART.md)
- [安装配置](../docs/setup/SETUP.md)
- [调试工具](../docs/debug/README.md)
- [故障排除](../docs/fixes/README_FIXES.md)

## 💡 开发技巧

### 开发模式运行

```bash
# 开启自动重载
uvicorn app:app --reload --host 0.0.0.0 --port 8000
```

### 后台运行

```bash
# 使用nohup
nohup ./scripts/run.sh > app.log 2>&1 &

# 或使用screen
screen -S manga
./scripts/run.sh
# Ctrl+A+D 退出screen
```

### 停止应用

```bash
# 查找进程
ps aux | grep "python.*app.py"

# 停止进程
kill <PID>

# 或强制停止
pkill -f "python.*app.py"
```

---

**需要帮助?** 查看 [文档](../docs/) 或在GitHub Issues提问。


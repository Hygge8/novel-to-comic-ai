# 小说漫画生成应用 - 配置指南

## 目录
1. [环境要求](#环境要求)
2. [快速开始](#快速开始)
3. [API配置](#api配置)
4. [常见问题](#常见问题)
5. [故障排查](#故障排查)

## 环境要求

### 系统要求
- **操作系统**：Windows 10+, macOS 10.14+, 或 Linux (Ubuntu 18.04+)
- **Python**：3.8 或更高版本
- **内存**：最少 4GB RAM（推荐 8GB+）
- **磁盘空间**：最少 5GB（用于存储模型和生成的漫画）

### 网络要求
- 稳定的互联网连接
- 能够访问 OpenAI API 和 Stability AI API（如果使用官方API）

## 快速开始

### 方案 A：使用启动脚本（推荐）

#### Linux/macOS
```bash
# 1. 克隆仓库
git clone https://github.com/Hygge8/sd_test.git
cd sd_test

# 2. 使脚本可执行
chmod +x run.sh

# 3. 运行启动脚本
./run.sh
```

#### Windows
```bash
# 1. 克隆仓库
git clone https://github.com/Hygge8/sd_test.git
cd sd_test

# 2. 运行启动脚本
run.bat
```

### 方案 B：手动安装

#### Linux/macOS
```bash
# 1. 克隆仓库
git clone https://github.com/Hygge8/sd_test.git
cd sd_test

# 2. 创建虚拟环境
python3 -m venv venv
source venv/bin/activate

# 3. 安装依赖
pip install -r requirements.txt

# 4. 配置环境变量
cp .env.example .env
# 编辑.env文件，添加API密钥

# 5. 运行应用
python app.py
```

#### Windows
```bash
# 1. 克隆仓库
git clone https://github.com/Hygge8/sd_test.git
cd sd_test

# 2. 创建虚拟环境
python -m venv venv
venv\Scripts\activate.bat

# 3. 安装依赖
pip install -r requirements.txt

# 4. 配置环境变量
copy .env.example .env
# 编辑.env文件，添加API密钥

# 5. 运行应用
python app.py
```

## API配置

### 1. OpenAI API 配置

#### 获取API密钥
1. 访问 [OpenAI API官网](https://platform.openai.com/api-keys)
2. 登录或注册账户
3. 创建新的API密钥
4. 复制密钥

#### 在.env文件中配置
```bash
OPENAI_API_KEY=sk-your-api-key-here
OPENAI_BASE_URL=https://openai.qiniu.com/v1 # 如果使用七牛云兼容API，请配置此项
```

**注意**：
- **OPENAI_BASE_URL**：如果您使用的是非官方的OpenAI兼容API（例如七牛云、国内代理服务等），请务必配置此项。

- 请妥善保管API密钥，不要将其提交到版本控制系统
- 确保账户有足够的额度
- 如果遇到速率限制，可以在 `novel_processor.py` 中调整请求间隔

### 2. 图像生成 API 配置

有三种方式配置图像生成服务：

#### 选项 1: 七牛云文生图 API (推荐)
七牛云提供了兼容 Stability AI 的文生图 API，性能稳定，推荐使用。

在.env文件中配置:
```bash
# 七牛云 API 端点
STABLE_DIFFUSION_API=https://ai.qiniu.com/v1/image/generate/text-to-image
USE_LOCAL_SD_API=false
# 七牛云 API 密钥（作为 Bearer Token）
STABILITY_API_KEY=sk-your-qiniu-ai-api-key
```
**注意**: 请确保 `STABILITY_API_KEY` 填写的是您在七牛云控制台获取的 AI 推理 API Key。

#### 选项 2: 本地 Stable Diffusion WebUI (Automatic1111)
如果您的本地运行了Stable Diffusion WebUI，并且开启了API，您可以使用此选项。

在.env文件中配置:
```bash
STABLE_DIFFUSION_API=http://localhost:7860
USE_LOCAL_SD_API=true
# STABILITY_API_KEY 无需配置
```
**注意**: 确保您的WebUI API地址正确，并且可以从应用访问。

#### 选项 3: Stability AI 官方 API
如果您有Stability AI的官方API密钥，可以使用此选项。

在.env文件中配置:
```bash
STABLE_DIFFUSION_API=https://api.stability.ai/v1/generate
USE_LOCAL_SD_API=false
STABILITY_API_KEY=sk-your-stability-api-key
```
**注意**: 此选项需要付费，请注意API使用量。





### 3. 完整的.env配置示例

```bash
# OpenAI API配置
OPENAI_API_KEY=sk-your-openai-api-key
OPENAI_BASE_URL=https://openai.qiniu.com/v1 # 可选，如果使用非官方API

# 图像生成 API 配置 (七牛云示例)
STABLE_DIFFUSION_API=https://ai.qiniu.com/v1/image/generate/text-to-image
USE_LOCAL_SD_API=false
STABILITY_API_KEY=sk-your-qiniu-ai-api-key

# 应用配置
APP_HOST=0.0.0.0
APP_PORT=8000
DEBUG=false

# 数据存储配置
DATA_DIR=./data
UPLOADS_DIR=./uploads
OUTPUTS_DIR=./outputs
TEMP_DIR=./temp
```

## 常见问题

### Q1: 运行脚本时出现"Permission denied"错误
**A**: 在Linux/macOS上，需要给脚本添加执行权限：
```bash
chmod +x run.sh
```

### Q2: 无法找到Python
**A**: 
- 确保Python已安装
- 尝试使用 `python3` 而不是 `python`
- 检查Python是否在系统PATH中

### Q3: 虚拟环境激活失败
**A**:
- Linux/macOS: 使用 `source venv/bin/activate`
- Windows: 使用 `venv\Scripts\activate.bat`
- 确保虚拟环境目录存在

### Q4: pip安装依赖失败
**A**:
- 升级pip: `pip install --upgrade pip`
- 检查网络连接
- 尝试使用国内镜像源：
  ```bash
  pip install -r requirements.txt -i https://pypi.tsinghua.edu.cn/simple
  ```

### Q5: 应用启动后无法访问
**A**:
- 检查应用是否正确启动（查看日志）
- 确保端口8000未被占用
- 尝试访问 `http://localhost:8000` 而不是 `http://0.0.0.0:8000`
- 检查防火墙设置

## 故障排查

### 问题：OpenAI客户端初始化失败

**症状**：
```
WARNING:novel_processor:OpenAI客户端初始化失败: The api_key client option must be set
```

**原因**：
- OPENAI_API_KEY环境变量未设置
- API密钥格式不正确
- .env文件未被正确加载

**解决方案**：
1. 检查.env文件是否存在
2. 确保OPENAI_API_KEY已正确设置
3. 重新启动应用
4. 检查API密钥是否有效

### 问题：字体未找到

**症状**：
```
WARNING:image_processor:未找到合适的字体，将使用默认字体
```

**原因**：
- 系统中未安装中文字体
- 字体路径不在搜索列表中

**解决方案**：

**Linux (Ubuntu/Debian)**：
```bash
sudo apt-get install fonts-noto-cjk fonts-liberation
```

**macOS**：
```bash
brew install font-noto-cjk
```

**Windows**：
- 下载并安装[Noto Sans CJK字体](https://github.com/notofonts/noto-cjk)
- 或使用系统自带的字体（如SimHei）

### 问题：Stable Diffusion API连接失败

**症状**：
```
WARNING:manga_generator:本地API http://localhost:7860 不可用
```

**原因**：
- Stable Diffusion WebUI未启动
- API地址配置错误
- 防火墙阻止连接

**解决方案**：
1. 确保Stable Diffusion WebUI正在运行
2. 检查API地址是否正确
3. 测试连接：
   ```bash
   curl http://localhost:7860/api/sd-models
   ```
4. 检查防火墙设置

### 问题：内存不足

**症状**：
- 应用运行缓慢或崩溃
- 生成漫画失败

**解决方案**：
1. 关闭其他应用释放内存
2. 减少同时处理的任务数
3. 使用较小的图像尺寸（在manga_generator.py中修改）
4. 增加系统RAM

### 问题：生成的漫画质量差

**症状**：
- 图像模糊或变形
- 文字显示不正确

**解决方案**：
1. 检查使用的Stable Diffusion模型
2. 调整生成参数（steps、cfg_scale等）
3. 确保提示词清晰准确
4. 尝试使用不同的漫画风格

## 性能优化

### 1. 使用GPU加速

如果使用本地Stable Diffusion WebUI，启用GPU加速：

**NVIDIA GPU**：
```bash
./webui.sh --api --listen 0.0.0.0 --xformers
```

**AMD GPU**：
```bash
./webui.sh --api --listen 0.0.0.0 --opt-split-attention
```

**Apple Silicon**：
```bash
./webui.sh --api --listen 0.0.0.0 --use-cpu=all
```

### 2. 调整生成参数

在 `manga_generator.py` 中修改：
```python
payload = {
    "steps": 20,        # 减少步数以加快生成
    "cfg_scale": 7.5,   # 调整引导强度
    "width": 512,       # 减小图像尺寸
    "height": 512,
}
```

### 3. 缓存优化

- 定期清理 `outputs` 目录中的旧文件
- 使用CDN缓存生成的图像
- 实现数据库缓存层

## 获取帮助

- 📖 查看完整文档：[README.md](README.md)
- 🚀 快速开始指南：[QUICKSTART.md](QUICKSTART.md)
- 🐛 报告问题：[GitHub Issues](https://github.com/Hygge8/sd_test/issues)
- 💬 讨论功能：[GitHub Discussions](https://github.com/Hygge8/sd_test/discussions)

## 许可证

MIT License - 详见 [LICENSE](LICENSE)


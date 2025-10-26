# 快速开始指南

## 5分钟快速上手

### 第一步：环境准备

```bash
# 1. 克隆仓库
git clone https://github.com/Hygge8/sd_test.git
cd sd_test

# 2. 创建虚拟环境
python -m venv venv
source venv/bin/activate  # Linux/Mac
# 或
venv\Scripts\activate  # Windows

# 3. 安装依赖
pip install -r requirements.txt
```

### 第二步：配置API

```bash
# 1. 复制环境配置文件
cp .env.example .env

# 2. 编辑 .env 文件，添加你的API密钥
# 需要配置：
# - OPENAI_API_KEY: 从 https://platform.openai.com/api-keys 获取
# - STABLE_DIFFUSION_API: 本地或云端Stable Diffusion API地址
```

### 第三步：启动应用

```bash
# 运行后端服务
python app.py

# 应用将在 http://localhost:8000 启动
```

### 第四步：使用应用

1. **打开浏览器**访问 `http://localhost:8000`

2. **上传小说**
   - 点击"选择小说文件"按钮
   - 选择TXT、PDF或DOCX格式的小说文件
   - 输入小说标题和作者名称
   - 点击"上传小说"

3. **生成漫画**
   - 在右侧选择已上传的小说
   - 选择漫画风格
   - 点击"开始生成"
   - 等待生成完成（通常需要5-10分钟）

4. **下载结果**
   - 生成完成后点击"查看"预览
   - 点击"下载"获取PDF文件

## 常见问题排查

### 问题1：无法连接到API
**症状**：收到"API连接失败"错误
**解决方案**：
- 检查OPENAI_API_KEY是否正确设置
- 检查网络连接
- 确保API密钥有效且有足够的额度

### 问题2：图像生成失败
**症状**：生成的图像为占位符或错误
**解决方案**：
- 如果使用本地Stable Diffusion，确保服务正在运行
- 检查STABLE_DIFFUSION_API地址是否正确
- 尝试使用官方Stability AI API（需要API密钥）

### 问题3：上传文件失败
**症状**：上传时收到错误信息
**解决方案**：
- 检查文件格式是否为TXT、PDF或DOCX
- 检查文件大小是否超过50MB
- 确保uploads目录存在且有写入权限

### 问题4：生成速度很慢
**症状**：生成漫画需要很长时间
**解决方案**：
- 减少分镜数量
- 检查系统资源（CPU、内存）
- 如果使用本地Stable Diffusion，考虑使用GPU加速

## 配置Stable Diffusion

### 选项A：使用本地Stable Diffusion（推荐用于开发）

1. **安装Stable Diffusion WebUI**
   ```bash
   git clone https://github.com/AUTOMATIC1111/stable-diffusion-webui.git
   cd stable-diffusion-webui
   ./webui.sh  # Linux/Mac
   # 或
   webui.bat  # Windows
   ```

2. **启用API**
   - 使用 `--api` 参数启动WebUI
   - 默认API地址：`http://localhost:7860`

3. **配置应用**
   ```bash
   export STABLE_DIFFUSION_API=http://localhost:7860
   export USE_LOCAL_SD_API=true
   ```

### 选项B：使用Stability AI官方API

1. **获取API密钥**
   - 访问 https://platform.stability.ai/
   - 注册账户并获取API密钥

2. **配置应用**
   ```bash
   export STABILITY_API_KEY=your-api-key
   export USE_LOCAL_SD_API=false
   ```

## 性能优化建议

### 1. 使用GPU加速
```bash
# 如果使用本地Stable Diffusion WebUI
# 启动时添加 --gpu 参数
./webui.sh --gpu
```

### 2. 调整生成参数
- 减少分镜数量可以加快生成速度
- 使用较小的图像尺寸（512x512）
- 减少采样步数（但会影响质量）

### 3. 缓存优化
- 应用会自动缓存已生成的图像
- 定期清理outputs目录中的旧文件

## Docker部署

### 构建Docker镜像
```bash
docker build -t manga-generator:latest .
```

### 运行Docker容器
```bash
docker run -d \
  --name manga-generator \
  -p 8000:8000 \
  -e OPENAI_API_KEY="your-api-key" \
  -e STABLE_DIFFUSION_API="http://host.docker.internal:7860" \
  -v $(pwd)/data:/app/data \
  -v $(pwd)/outputs:/app/outputs \
  manga-generator:latest
```

### 使用Docker Compose
```yaml
version: '3.8'

services:
  manga-generator:
    build: .
    ports:
      - "8000:8000"
    environment:
      - OPENAI_API_KEY=your-api-key
      - STABLE_DIFFUSION_API=http://sd-api:7860
    volumes:
      - ./data:/app/data
      - ./outputs:/app/outputs
    depends_on:
      - sd-api

  sd-api:
    image: ghcr.io/automatic1111/stable-diffusion-webui:latest
    ports:
      - "7860:7860"
    volumes:
      - ./models:/app/models
```

## 开发指南

### 项目结构
```
sd_test/
├── app.py                 # 主应用文件
├── novel_processor.py     # 小说处理模块
├── manga_generator.py     # 漫画生成模块
├── image_processor.py     # 图像处理模块
├── database.py            # 数据库模块
├── index.html             # 前端界面
├── requirements.txt       # Python依赖
├── Dockerfile             # Docker配置
├── README.md              # 项目文档
└── QUICKSTART.md          # 本文件
```

### 添加新功能

1. **添加新的API端点**
   - 在 `app.py` 中添加新的路由
   - 遵循RESTful API设计原则

2. **扩展处理模块**
   - 修改相应的处理模块（如 `novel_processor.py`）
   - 添加新的处理方法

3. **更新前端**
   - 在 `index.html` 中添加新的UI元素
   - 添加对应的JavaScript事件处理

### 测试

```bash
# 运行应用
python app.py

# 在另一个终端测试API
curl http://localhost:8000/api/health

# 或使用Python requests库
python -c "import requests; print(requests.get('http://localhost:8000/api/health').json())"
```

## 获取帮助

- 📖 查看完整文档：[README.md](README.md)
- 🐛 报告问题：[GitHub Issues](https://github.com/Hygge8/sd_test/issues)
- 💬 讨论功能：[GitHub Discussions](https://github.com/Hygge8/sd_test/discussions)

## 许可证

MIT License - 详见 [LICENSE](LICENSE)


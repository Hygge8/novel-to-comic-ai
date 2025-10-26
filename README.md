# 📚 小说漫画生成应用

将小说文本自动转化为精美漫画的AI应用，支持多种漫画风格和在线预览。

![Version](https://img.shields.io/badge/version-1.0.0-blue)
![Python](https://img.shields.io/badge/python-3.11-green)
![FastAPI](https://img.shields.io/badge/FastAPI-0.104.1-teal)
![License](https://img.shields.io/badge/license-MIT-orange)

---

## ✨ 功能特性

### 📖 小说上传
- 支持 **TXT、DOCX、PDF** 格式
- 拖拽上传和点击上传
- 文件大小限制：50MB
- 自动提取文本内容
- 智能编码检测

### 🎨 漫画生成
- **多种风格**：动漫、写实、素描、默认
- **智能分镜**：自动提取情节和对话
- **AI图像生成**：使用七牛云 Gemini 2.5 Flash Image
- **自定义数量**：1-20个分镜
- **后台异步**：不阻塞用户操作

### 🖼️ 在线预览
- 网格布局展示分镜
- 点击查看大图
- 显示分镜编号
- 流畅的加载动画

### 📥 导出下载
- 自动生成PDF漫画
- 一键下载
- 保留高清图像质量

---

## 🚀 快速开始

### 环境要求

- Python 3.11+
- pip 或 conda
- 七牛云AI API密钥

### 安装步骤

1. **克隆仓库**

```bash
git clone https://github.com/Hygge8/sd_test.git
cd sd_test
```

2. **安装依赖**

```bash
pip install -r requirements.txt
```

3. **配置环境变量**

复制 `.env.example` 为 `.env` 并填写配置：

```bash
cp .env.example .env
```

编辑 `.env` 文件：

```bash
# 七牛云AI API配置
OPENAI_API_KEY=your-qiniu-ai-api-key
OPENAI_BASE_URL=https://openai.qiniu.com/v1

# 模型配置
LLM_MODEL=gpt-4o-mini
IMAGE_MODEL=gemini-2.5-flash-image
```

4. **安装中文字体（可选）**

```bash
./scripts/install_fonts.sh
```

5. **启动应用**

```bash
./scripts/run.sh
# 或
python app.py
```

6. **访问应用**

打开浏览器访问：**http://localhost:8000**

---

## 📸 界面预览

![功能预览](docs/assets/screenshot_preview.png)

*AI生成的漫画分镜效果展示*

---

## 📹 演示视频

### 完整功能演示

观看5分钟视频,快速了解如何使用小说转漫画生成器:

**在线观看** (推荐):
- 🎬 [在线播放器](https://hygge8.github.io/sd_test/docs/assets/video_player.html) - 直接在浏览器中观看
- 📥 [下载视频 (259MB)](https://github.com/Hygge8/sd_test/releases/download/v1.0.1/demo_video.mp4) - 下载到本地观看

**视频平台** (待上传):
- 🎬 [YouTube](https://www.youtube.com/) - 国际用户
- 🎬 [Bilibili](https://www.bilibili.com/) - 中国用户

### 视频内容

| 时间段 | 内容 |
|--------|------|
| 0:00-1:00 | 项目介绍和功能概览 |
| 1:00-2:00 | 上传小说和配置参数 |
| 2:00-3:30 | 生成漫画分镜过程 |
| 3:30-4:30 | 查看结果和下载 |
| 4:30-5:00 | 管理功能演示 |

> 💡 **提示**: 建议使用在线播放器观看,无需下载,加载更快。如网络较慢,可下载到本地观看。

访问 http://localhost:8000 即可看到完整的Web界面：

- **左侧面板**：小说上传、小说列表、生成配置
- **右侧面板**：任务列表、漫画预览

---

## 🛠️ 技术栈

### 后端

- **FastAPI**: 现代高性能Web框架
- **OpenAI API**: LLM文本处理（七牛云）
- **Gemini 2.5 Flash Image**: AI图像生成
- **Pillow (PIL)**: 图像处理
- **python-docx**: Word文档解析
- **PyPDF2**: PDF文档解析
- **SQLite**: 轻量级数据库

### 前端

- **HTML5**: 语义化标签
- **CSS3**: Grid + Flexbox布局
- **JavaScript (ES6+)**: Fetch API + Async/Await
- **响应式设计**: 自适应桌面和移动端

---

## 📖 API文档

完整API文档：http://localhost:8000/docs

### 主要端点

| 端点 | 方法 | 说明 |
|------|------|------|
| `/api/upload-novel` | POST | 上传小说 |
| `/api/generate-manga` | POST | 生成漫画 |
| `/api/task-status/{task_id}` | GET | 获取任务状态 |
| `/api/download-manga/{task_id}` | GET | 下载漫画PDF |
| `/api/novels` | GET | 获取小说列表 |
| `/api/tasks` | GET | 获取任务列表 |
| `/api/novel/{novel_id}` | DELETE | 删除小说 |
| `/api/task/{task_id}` | DELETE | 删除任务 |

---

## 🎨 漫画风格

| 风格 | 描述 | 特点 |
|------|------|------|
| **动漫风格** | anime | 鲜艳色彩、夸张表情、动态姿势 |
| **默认风格** | default | 清晰线条、专业漫画风格 |
| **写实风格** | realistic | 逼真细节、照片级质量 |
| **素描风格** | sketch | 黑白线稿、艺术感 |

---

## 📊 工作流程

```
1. 用户上传小说 
   ↓
2. 提取文本内容
   ↓
3. LLM分析情节和对话
   ↓
4. 生成图像提示词
   ↓
5. 调用AI生成分镜图像
   ↓
6. 添加文字和对话框
   ↓
7. 生成PDF漫画
   ↓
8. 用户预览和下载
```

---

## 🔧 配置说明

### 环境变量

| 变量名 | 说明 | 默认值 |
|--------|------|--------|
| `OPENAI_API_KEY` | 七牛云AI API密钥 | - |
| `OPENAI_BASE_URL` | API端点 | https://openai.qiniu.com/v1 |
| `LLM_MODEL` | LLM模型 | gpt-4o-mini |
| `IMAGE_MODEL` | 图像生成模型 | gemini-2.5-flash-image |
| `APP_HOST` | 服务器地址 | 0.0.0.0 |
| `APP_PORT` | 服务器端口 | 8000 |

### 支持的模型

**LLM模型**:
- `gpt-4o-mini` (推荐)
- `gpt-3.5-turbo`
- `gpt-4o`
- `gpt-4-turbo`

**图像模型**:
- `gemini-2.5-flash-image` (Nano Banana)

---

## 🐛 故障排查

### 1. API调用失败

**问题**: `401 Unauthorized`

**解决**:
- 检查 `OPENAI_API_KEY` 是否正确
- 访问 [七牛云控制台](https://portal.qiniu.com/ai-token/key) 查看

### 2. 中文字体乱码

**问题**: 漫画中文字显示为方框

**解决**:
```bash
./install_fonts.sh
```

### 3. 前端无法访问

**问题**: 访问 `/` 返回404

**解决**:
- 确保 `frontend/` 目录存在
- 重启应用

### 4. 前端修改不生效

**问题**: 修改前端代码后刷新无效

**解决**:
- 清除浏览器缓存: `Ctrl + Shift + R`
- 参考 [缓存清除指南](docs/debug/CLEAR_CACHE.md)
- 使用无痕模式测试

### 5. 生成漫画返回404

**问题**: 点击生成返回404错误

**解决**:
```bash
# 运行诊断脚本
./scripts/diagnose_and_fix.sh

# 检查数据库
python docs/debug/debug_database.py
```

更多问题请查看 [故障排除文档](docs/fixes/README_FIXES.md)

---

## 📁 项目结构

```
sd_test/
├── app.py                      # FastAPI主应用
├── database.py                 # 数据库模块
├── manga_generator.py          # 漫画生成模块
├── novel_processor.py          # 小说处理模块
├── image_processor.py          # 图像处理模块
├── requirements.txt            # Python依赖
├── .env.example                # 环境变量示例
├── CHANGELOG.md                # 版本更新日志
├── index.html                  # 主页面入口
├── Dockerfile                  # Docker配置
├── frontend/                   # 前端文件
│   ├── index.html              # 主页面
│   ├── style.css               # 样式文件
│   └── app.js                  # 应用逻辑
├── scripts/                    # 实用脚本
│   ├── run.sh                  # 启动脚本
│   ├── install_fonts.sh        # 字体安装
│   └── diagnose_and_fix.sh     # 诊断修复
├── docs/                       # 项目文档
│   ├── setup/                  # 安装配置
│   ├── api/                    # API集成
│   ├── fixes/                  # 修复记录
│   ├── analysis/               # 项目分析
│   ├── video/                  # 视频制作
│   ├── debug/                  # 调试工具
│   └── assets/                 # 演示资源
├── data/                       # 数据存储
│   ├── novels/                 # 小说数据
│   ├── tasks/                  # 任务数据
│   └── results/                # 结果数据
├── uploads/                    # 上传文件
├── outputs/                    # 输出文件
└── temp/                       # 临时文件
```

---

## 📝 文档

完整文档请查看 [docs/](docs/) 目录

### 📚 文档导航

#### 新手入门
- 📖 [快速开始](docs/setup/QUICKSTART.md) - 5分钟快速上手
- 🔧 [安装说明](docs/setup/SETUP.md) - 详细安装步骤
- ❓ [常见问题](docs/fixes/README_FIXES.md) - FAQ和故障排除

#### API集成
- 🔌 [七牛云API](docs/api/README_QINIU_API.md) - 七牛云AI API集成
- 🎨 [仙宫云GPU](docs/api/XIANGONG_GPU_INTEGRATION.md) - Stable Diffusion集成
- 📡 [API文档](docs/api/) - 完整API集成文档

#### 开发文档
- 🏗️ [技术架构](docs/analysis/technical_architecture.md) - 系统架构设计
- 📊 [代码分析](docs/analysis/CODE_ANALYSIS.md) - 代码结构分析
- 🔀 [Git工作流](docs/GIT_WORKFLOW_SUMMARY.md) - 分支管理规范

#### 工具和资源
- 🎬 [视频制作](docs/video/) - 演示视频录制指南
- 🔧 [调试工具](docs/debug/) - 调试和故障排除工具
- 📜 [脚本工具](scripts/) - 实用脚本集合
- 🐛 [修复记录](docs/fixes/) - Bug修复历史

### 🛠️ 实用工具

#### 脚本工具
```bash
# 启动应用
./scripts/run.sh

# 安装字体
./scripts/install_fonts.sh

# 诊断修复
./scripts/diagnose_and_fix.sh
```

#### 调试工具
```bash
# Web界面API测试
http://localhost:8000/debug.html

# 数据库调试
python docs/debug/debug_database.py
```

详细说明:
- [脚本工具文档](scripts/README.md)
- [调试工具文档](docs/debug/README.md)

---

## 🤝 贡献指南

欢迎提交Issue和Pull Request！

### 提交规范

遵循 [Conventional Commits](https://www.conventionalcommits.org/) 规范：

- `feat`: 新功能
- `fix`: 修复bug
- `docs`: 文档更新
- `style`: 代码格式
- `refactor`: 重构
- `test`: 测试相关

---

## 📄 许可证

本项目采用 MIT 许可证。

---

## 🙏 致谢

- [FastAPI](https://fastapi.tiangolo.com/)
- [七牛云AI](https://www.qiniu.com/products/ai-token)
- [Pillow](https://python-pillow.org/)
- [OpenAI](https://openai.com/)

---

## 📧 联系方式

- GitHub: [@Hygge8](https://github.com/Hygge8)
- 项目地址: https://github.com/Hygge8/sd_test
- 问题反馈: https://github.com/Hygge8/sd_test/issues

---

**最后更新**: 2025-10-26  
**版本**: 1.0.1


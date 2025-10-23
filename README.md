# 小说漫画生成应用

## 项目概述

这是一个创新的AI应用，能够自动将小说文本转化为精美的漫画。通过结合大型语言模型（LLM）和图像生成模型，应用可以智能地提取小说情节、生成分镜描述、创建漫画图像，并进行排版处理，最终生成完整的漫画作品。

## 核心功能

### 1. 小说文本处理
- 支持多种格式输入（TXT、PDF、DOCX）
- 自动文本清洗和分段
- 情节摘要和关键信息抽取
- 实体识别和关系构建

### 2. 分镜生成
- 基于小说情节的自动分镜设计
- 多种漫画风格支持（默认、动漫、写实、素描）
- 智能构图选择
- 人物形象一致性控制

### 3. 图像生成与处理
- 调用Stable Diffusion生成高质量漫画图像
- 图像后处理和风格统一
- 自动文字排版（对话框、旁白框）
- PDF生成和导出

### 4. 用户交互
- 直观的Web界面
- 实时任务进度追踪
- 漫画预览和下载
- 小说和任务管理

## 技术架构

### 后端技术栈
- **框架**：FastAPI（高性能异步Web框架）
- **LLM**：OpenAI Gemini API（文本理解和生成）
- **图像生成**：Stable Diffusion API（漫画图像生成）
- **数据存储**：文件系统数据库（JSON格式）
- **图像处理**：PIL/Pillow、ReportLab

### 前端技术栈
- **HTML5/CSS3/JavaScript**
- **响应式设计**
- **实时状态更新**

### 部署方式
- Docker容器化
- 支持本地部署和云端部署

## 系统架构

```
┌─────────────────────────────────────────────────────────┐
│                    用户前端界面                          │
│              (HTML/CSS/JavaScript)                      │
└─────────────────────────────────────────────────────────┘
                          ↓
┌─────────────────────────────────────────────────────────┐
│                  FastAPI后端服务                        │
│              (app.py - REST API)                        │
└─────────────────────────────────────────────────────────┘
                          ↓
        ┌─────────────────┬──────────────┬──────────────┐
        ↓                 ↓              ↓              ↓
   ┌─────────┐    ┌──────────────┐ ┌──────────┐ ┌──────────┐
   │  小说   │    │  漫画分镜    │ │  图像    │ │  数据库  │
   │  处理   │    │  生成        │ │  处理    │ │  存储    │
   │ 模块    │    │  模块        │ │  模块    │ │  模块    │
   └─────────┘    └──────────────┘ └──────────┘ └──────────┘
        ↓                 ↓              ↓
   ┌─────────┐    ┌──────────────┐ ┌──────────┐
   │ Gemini  │    │ Stable       │ │ PIL/    │
   │ LLM API │    │ Diffusion    │ │ ReportLab
   │         │    │ API          │ │         │
   └─────────┘    └──────────────┘ └──────────┘
```

## 安装与运行

### 前置要求
- Python 3.8+
- pip包管理器
- OpenAI API密钥（用于Gemini模型）
- Stable Diffusion API（本地或云端）

### 安装步骤

1. **克隆仓库**
```bash
git clone https://github.com/Hygge8/sd_test.git
cd sd_test
```

2. **创建虚拟环境**
```bash
python -m venv venv
source venv/bin/activate  # Linux/Mac
# 或
venv\Scripts\activate  # Windows
```

3. **安装依赖**
```bash
pip install -r requirements.txt
```

4. **配置环境变量**
```bash
# 创建 .env 文件
export OPENAI_API_KEY="your-api-key"
export STABLE_DIFFUSION_API="http://localhost:7860"  # 本地API或云端API
export USE_LOCAL_SD_API="false"  # 是否使用本地API
```

5. **运行应用**
```bash
python app.py
```

应用将在 `http://localhost:8000` 启动

### Docker部署

```bash
# 构建镜像
docker build -t manga-generator .

# 运行容器
docker run -p 8000:8000 \
  -e OPENAI_API_KEY="your-api-key" \
  -e STABLE_DIFFUSION_API="http://localhost:7860" \
  manga-generator
```

## 使用指南

### 基本流程

1. **上传小说**
   - 在左侧"上传小说"区域选择小说文件
   - 输入小说标题和作者名称
   - 点击"上传小说"按钮

2. **配置生成参数**
   - 在右侧"生成漫画"区域选择已上传的小说
   - 选择漫画风格（默认、动漫、写实、素描）
   - 可选：指定分镜数量（默认自动判断）

3. **生成漫画**
   - 点击"开始生成"按钮
   - 实时查看生成进度
   - 等待生成完成

4. **预览和下载**
   - 生成完成后点击"查看"预览漫画
   - 点击"下载"获取PDF文件

## API文档

### 主要端点

#### 1. 上传小说
```
POST /api/upload-novel
Content-Type: multipart/form-data

参数：
- file: 小说文件
- title: 小说标题
- author: 作者名称

响应：
{
    "success": true,
    "novel_id": "uuid",
    "title": "小说标题",
    "text_length": 5000
}
```

#### 2. 生成漫画
```
POST /api/generate-manga?novel_id={novel_id}&manga_style={style}&num_panels={num}

参数：
- novel_id: 小说ID
- manga_style: 漫画风格 (default/anime/realistic/sketch)
- num_panels: 分镜数量（可选）

响应：
{
    "success": true,
    "task_id": "uuid",
    "status": "processing"
}
```

#### 3. 查询任务状态
```
GET /api/task-status/{task_id}

响应：
{
    "success": true,
    "task_id": "uuid",
    "status": "processing",
    "progress": 50,
    "panels_count": 10
}
```

#### 4. 下载漫画
```
GET /api/download-manga/{task_id}

响应：PDF文件
```

#### 5. 获取小说列表
```
GET /api/novels

响应：
{
    "success": true,
    "novels": [
        {
            "novel_id": "uuid",
            "title": "小说标题",
            "author": "作者",
            "text_length": 5000,
            "upload_time": "2024-01-01T00:00:00"
        }
    ]
}
```

## 核心模块说明

### novel_processor.py
负责小说文本的处理和分析：
- `extract_text()`: 从各种格式文件中提取文本
- `extract_plot()`: 使用LLM提取关键情节
- `generate_panel_prompts()`: 生成分镜的图像生成提示词

### manga_generator.py
负责漫画图像的生成：
- `generate_panel()`: 生成单个分镜
- `_call_local_sd_api()`: 调用本地Stable Diffusion API
- `_call_stability_api()`: 调用Stability AI官方API
- `_generate_mock_image()`: 生成测试用的模拟图像

### image_processor.py
负责图像的后处理和排版：
- `add_text_to_panel()`: 向分镜添加文字
- `create_manga_pdf()`: 生成PDF文件
- `apply_manga_filter()`: 应用漫画风格滤镜

### database.py
负责数据的存储和管理：
- `save_novel()`: 保存小说元数据
- `save_task()`: 保存任务状态
- `get_task_result()`: 获取任务结果

## 模型选型说明

### 为什么选择Gemini LLM？

1. **强大的文本理解能力**：Gemini模型在理解复杂的小说情节、人物关系和场景描述方面表现卓越
2. **多模态能力**：支持文本、图像等多种模态的理解和生成
3. **长文本处理**：能够处理较长的小说文本，保持上下文连贯性
4. **生成质量**：生成的分镜描述和对话更加自然、符合人物性格

### 为什么选择Stable Diffusion？

1. **图像生成质量**：Stable Diffusion在漫画风格图像生成方面表现优秀
2. **高度可定制**：支持ControlNet、LoRA等技术实现精细控制
3. **开源生态**：丰富的社区资源和扩展模型
4. **成本效益**：相比其他商业模型，成本更低，支持本地部署
5. **风格多样性**：支持多种艺术风格，包括漫画、动漫、素描等

## 未来规划

### 短期（1-2个月）
- [ ] 优化文本处理，提高情节抽取准确度
- [ ] 增加更多漫画风格预设
- [ ] 实现用户账户系统
- [ ] 添加分镜编辑功能

### 中期（3-6个月）
- [ ] 实现角色形象库和一致性控制
- [ ] 添加情感识别和氛围渲染
- [ ] 支持多语言输入和输出
- [ ] 构建社区分享平台

### 长期（6个月+）
- [ ] 3D场景和角色生成
- [ ] AR/VR漫画体验
- [ ] 音效和背景音乐匹配
- [ ] 商业化和变现模式

## 常见问题

### Q: 应用需要多长时间生成一部漫画？
A: 取决于小说长度和分镜数量。通常10个分镜需要5-10分钟。

### Q: 支持哪些小说格式？
A: 支持TXT、PDF、DOCX三种格式。

### Q: 生成的漫画质量如何？
A: 质量取决于所使用的图像生成模型。使用Stable Diffusion可以生成高质量的漫画图像。

### Q: 可以自定义漫画风格吗？
A: 目前支持4种预设风格。未来版本将支持更多自定义选项。

### Q: 生成的漫画可以商用吗？
A: 需要确保小说本身没有版权问题，并遵守相关法律法规。

## 贡献指南

欢迎提交Issue和Pull Request！

## 许可证

MIT License

## 联系方式

- 项目主页：https://github.com/Hygge8/sd_test
- 问题反馈：提交Issue

## 致谢

感谢以下项目和服务的支持：
- OpenAI Gemini API
- Stability AI Stable Diffusion
- FastAPI框架
- 开源社区的贡献


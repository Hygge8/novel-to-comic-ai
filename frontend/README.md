# 小说漫画生成应用 - 前端

## 功能特性

### 📖 小说上传
- 支持拖拽上传和点击上传
- 支持 TXT、DOCX、PDF 格式
- 文件大小限制：50MB
- 自动提取文件名作为标题
- 实时显示文件信息

### 🎨 漫画生成
- 选择已上传的小说
- 多种漫画风格选择：
  - 动漫风格
  - 默认风格
  - 写实风格
  - 素描风格
- 自定义分镜数量（1-20）
- 后台异步生成

### 📋 任务管理
- 实时显示任务状态
- 进度条显示生成进度
- 自动轮询更新状态
- 任务完成通知

### 🖼️ 漫画预览
- 网格布局展示分镜
- 点击查看大图
- 显示分镜编号
- 流畅的加载动画

### 📥 下载功能
- 一键下载PDF漫画
- 支持在新标签页打开

## 技术栈

- **HTML5**: 语义化标签
- **CSS3**: 
  - Flexbox & Grid 布局
  - 渐变背景
  - 动画效果
  - 响应式设计
- **JavaScript (ES6+)**:
  - Fetch API
  - Async/Await
  - DOM 操作
  - 事件处理

## 文件结构

```
frontend/
├── index.html      # 主页面
├── style.css       # 样式文件
├── app.js          # 应用逻辑
└── README.md       # 文档
```

## API 接口

### 上传小说
```javascript
POST /api/upload-novel
Content-Type: multipart/form-data

FormData:
- file: 文件对象
- title: 小说标题
- author: 作者名称
```

### 获取小说列表
```javascript
GET /api/novels

Response:
{
  "success": true,
  "novels": [
    {
      "id": "uuid",
      "title": "小说标题",
      "author": "作者",
      "word_count": 5138
    }
  ]
}
```

### 生成漫画
```javascript
POST /api/generate-manga
Content-Type: application/json

Body:
{
  "novel_id": "uuid",
  "manga_style": "anime",
  "panels_count": 6
}

Response:
{
  "success": true,
  "task_id": "uuid",
  "message": "任务已创建"
}
```

### 获取任务状态
```javascript
GET /api/task-status/{task_id}

Response:
{
  "success": true,
  "task_id": "uuid",
  "status": "completed",
  "progress": 100,
  "novel_title": "小说标题",
  "manga_style": "anime",
  "panels_count": 6,
  "panels": [
    "/outputs/task_id/panel_001.png",
    "/outputs/task_id/panel_002.png"
  ],
  "output_pdf": "/outputs/task_id/manga.pdf"
}
```

### 获取任务列表
```javascript
GET /api/tasks

Response:
{
  "success": true,
  "tasks": [
    {
      "id": "uuid",
      "novel_title": "小说标题",
      "manga_style": "anime",
      "panels_count": 6,
      "status": "completed",
      "progress": 100
    }
  ]
}
```

### 下载漫画
```javascript
GET /api/download-manga/{task_id}

Response: PDF文件流
```

### 删除小说
```javascript
DELETE /api/novel/{novel_id}

Response:
{
  "success": true,
  "message": "小说已删除"
}
```

## 状态管理

### 任务状态
- `pending`: 等待中
- `processing`: 生成中
- `completed`: 已完成
- `failed`: 失败

### 轮询机制
- 每3秒轮询一次任务状态
- 任务完成或失败时停止轮询
- 页面关闭时清理所有轮询

## 用户体验

### 加载提示
- 全屏加载遮罩
- 旋转动画
- 自定义加载文本

### Toast 通知
- 成功提示（绿色）
- 错误提示（红色）
- 信息提示（蓝色）
- 3秒自动消失

### 响应式设计
- 桌面端：双栏布局
- 平板/手机：单栏布局
- 自适应字体和间距

## 浏览器兼容性

- Chrome 90+
- Firefox 88+
- Safari 14+
- Edge 90+

## 开发建议

### 本地开发
```bash
# 启动后端服务
python app.py

# 访问前端
http://localhost:8000
```

### 调试
- 打开浏览器开发者工具
- 查看 Console 日志
- 监控 Network 请求

### 优化建议
1. 添加图片懒加载
2. 实现虚拟滚动（大量分镜）
3. 添加图片预加载
4. 优化轮询频率
5. 添加离线缓存

## 未来功能

- [ ] 图片放大查看器（Lightbox）
- [ ] 拖拽排序分镜
- [ ] 批量下载图片
- [ ] 分镜编辑功能
- [ ] 用户登录和权限
- [ ] 历史记录管理
- [ ] 分享功能
- [ ] 主题切换（暗色模式）

## 贡献

欢迎提交 Issue 和 Pull Request！

## 许可证

MIT License


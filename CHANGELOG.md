# 更新日志

本文档记录项目的所有重要变更。

格式基于 [Keep a Changelog](https://keepachangelog.com/zh-CN/1.0.0/)，
版本号遵循 [语义化版本](https://semver.org/lang/zh-CN/)。

## [1.0.1] - 2025-10-26

### 新增
- 添加删除任务功能 (前端按钮 + 后端API)
- 新增 `DELETE /api/task/{task_id}` API接口
- 在数据库模块添加 `delete_task()` 方法
- 创建统一的文档中心 `docs/`
- 添加文档索引 `docs/README.md`
- 添加更新日志 `CHANGELOG.md`

### 修复
- 修复前端小说列表ID字段错误 (`novel.id` → `novel.novel_id`)
- 修复前端任务列表ID字段错误 (`task.id` → `task.task_id`)
- 修复生成漫画接口中未定义的 `novel_id` 变量
- 修复删除小说功能返回404错误
- 修复字数显示字段 (`word_count` → `text_length`)

### 变更
- 重组文档结构,按类别分类
  - `docs/setup/` - 安装配置文档
  - `docs/api/` - API集成文档
  - `docs/fixes/` - 修复记录
  - `docs/analysis/` - 项目分析
- 删除重复和过时的文档文件
- 更新主README文档链接

### 改进
- 删除任务时自动清理输出文件目录
- 统一前后端数据字段命名
- 完善错误处理和日志记录
- 改进用户体验(确认对话框、加载提示)

## [1.0.0] - 2025-10-24

### 新增
- 初始版本发布
- 小说上传功能 (支持TXT、DOCX、PDF)
- 漫画生成功能 (多种风格)
- 在线预览功能
- PDF导出功能
- 任务管理系统
- 完整的Web界面
- FastAPI后端服务
- 七牛云AI API集成
- Gemini 2.5 Flash Image集成

### 功能特性
- 支持多种漫画风格 (动漫、写实、素描、默认)
- 智能分镜生成 (1-20个分镜)
- 后台异步处理
- 实时进度显示
- 响应式设计

---

## 版本说明

### 版本号格式: MAJOR.MINOR.PATCH

- **MAJOR**: 不兼容的API修改
- **MINOR**: 向下兼容的功能性新增
- **PATCH**: 向下兼容的问题修正

### 变更类型

- **新增** (Added): 新功能
- **变更** (Changed): 现有功能的变更
- **弃用** (Deprecated): 即将移除的功能
- **移除** (Removed): 已移除的功能
- **修复** (Fixed): Bug修复
- **安全** (Security): 安全性修复

---

**维护者**: 项目团队  
**最后更新**: 2025-10-26


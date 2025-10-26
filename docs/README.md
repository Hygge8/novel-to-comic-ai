# 📚 项目文档

欢迎查看小说转漫画生成器的完整文档。

## 📖 文档目录

### 🚀 快速开始

| 文档 | 说明 | 适合人群 |
|------|------|----------|
| [快速开始](setup/QUICKSTART.md) | 5分钟快速上手指南 | 新用户 |
| [安装配置](setup/SETUP.md) | 详细的安装和配置说明 | 所有用户 |

### 🔌 API集成

| 文档 | 说明 | 技术栈 |
|------|------|--------|
| [七牛云API](api/README_QINIU_API.md) | 七牛云AI API集成指南 | OpenAI兼容API |
| [七牛云集成](api/QINIU_API_INTEGRATION.md) | 七牛云详细集成文档 | LLM + 图像生成 |
| [仙宫云GPU](api/XIANGONG_GPU_INTEGRATION.md) | Stable Diffusion集成 | GPU加速 |

### 🐛 故障排除

| 文档 | 说明 | 用途 |
|------|------|------|
| [修复记录](fixes/README_FIXES.md) | Bug修复历史和解决方案 | 问题排查 |
| [API修复](fixes/API_FIX_SUMMARY.md) | API相关问题修复 | API调试 |
| [最终修复](fixes/FINAL_FIX_SUMMARY.md) | 完整修复总结 | 全面了解 |

### 📊 项目分析

| 文档 | 说明 | 内容 |
|------|------|------|
| [技术架构](analysis/technical_architecture.md) | 系统技术架构设计 | 架构图、技术选型 |
| [代码分析](analysis/CODE_ANALYSIS.md) | 代码结构和模块分析 | 代码组织、依赖关系 |
| [产品分析](analysis/product_analysis.md) | 产品功能和市场分析 | 功能特性、用户场景 |

### 🎬 视频制作

| 文档 | 说明 | 时长 |
|------|------|------|
| [快速指南](video/QUICK_VIDEO_GUIDE.md) | 5分钟快速录制视频 | 20-30分钟 |
| [详细脚本](video/DEMO_VIDEO_SCRIPT.md) | 完整的视频录制脚本 | 1-2小时 |
| [README模板](video/README_VIDEO_SECTION.md) | 视频展示部分模板 | - |

### 🔧 调试工具

| 工具 | 说明 | 用途 |
|------|------|------|
| [调试工具](debug/README.md) | 调试工具使用指南 | 问题诊断 |
| [Web测试](debug/debug.html) | Web界面API测试工具 | API测试 |
| [数据库调试](debug/debug_database.py) | 数据库调试脚本 | 数据检查 |
| [缓存清除](debug/CLEAR_CACHE.md) | 浏览器缓存清除指南 | 前端调试 |

### 🛠️ 脚本工具

| 脚本 | 说明 | 用途 |
|------|------|------|
| [脚本工具](../scripts/README.md) | 实用脚本集合 | 自动化 |
| [启动脚本](../scripts/run.sh) | 应用启动脚本 | 快速启动 |
| [字体安装](../scripts/install_fonts.sh) | 中文字体安装 | 中文支持 |
| [诊断修复](../scripts/diagnose_and_fix.sh) | 自动诊断和修复 | 问题修复 |

## 🗺️ 快速导航

### 按角色导航

#### 新用户
1. [快速开始](setup/QUICKSTART.md) - 快速上手
2. [安装配置](setup/SETUP.md) - 详细安装
3. [故障排除](fixes/README_FIXES.md) - 常见问题

#### 开发者
1. [技术架构](analysis/technical_architecture.md) - 了解架构
2. [代码分析](analysis/CODE_ANALYSIS.md) - 代码结构
3. [Git工作流](GIT_WORKFLOW_SUMMARY.md) - 开发规范

#### 运维人员
1. [安装配置](setup/SETUP.md) - 部署指南
2. [脚本工具](../scripts/README.md) - 自动化脚本
3. [调试工具](debug/README.md) - 问题诊断

### 常见问题快速查找

| 问题 | 文档 |
|------|------|
| 如何快速开始? | [快速开始](setup/QUICKSTART.md) |
| 如何配置API? | [七牛云API](api/README_QINIU_API.md) |
| 生成漫画返回404? | [故障排除](fixes/README_FIXES.md) |
| 前端修改不生效? | [缓存清除](debug/CLEAR_CACHE.md) |
| 如何录制视频? | [快速指南](video/QUICK_VIDEO_GUIDE.md) |

### 常用命令

```bash
# 启动应用
./scripts/run.sh

# 诊断修复
./scripts/diagnose_and_fix.sh

# 数据库调试
python docs/debug/debug_database.py

# Web测试
http://localhost:8000/debug.html
```

## 🔗 相关链接

- **主README**: [../README.md](../README.md)
- **更新日志**: [../CHANGELOG.md](../CHANGELOG.md)
- **GitHub仓库**: https://github.com/Hygge8/sd_test
- **问题反馈**: https://github.com/Hygge8/sd_test/issues

---

**最后更新**: 2025-10-26  
**文档版本**: 1.0.1


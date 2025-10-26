# 文档中心

本目录包含项目的所有文档,按类别组织。

## 📁 目录结构

```
docs/
├── README.md                    # 本文件 - 文档索引
├── GIT_WORKFLOW_SUMMARY.md      # Git工作流程说明
├── setup/                       # 安装和配置文档
│   ├── QUICKSTART.md           # 快速开始指南
│   └── SETUP.md                # 详细安装说明
├── api/                         # API集成文档
│   ├── QINIU_API_INTEGRATION.md    # 七牛云API集成
│   ├── README_QINIU_API.md         # 七牛云API使用说明
│   └── XIANGONG_GPU_INTEGRATION.md # 仙宫GPU集成
├── fixes/                       # 问题修复记录
│   ├── API_FIX_SUMMARY.md      # API修复总结
│   ├── FINAL_FIX_SUMMARY.md    # 最终修复总结
│   ├── FIX_NOTES.md            # 修复说明
│   └── README_FIXES.md         # 修复记录索引
└── analysis/                    # 项目分析文档
    ├── CODE_ANALYSIS.md        # 代码分析
    ├── EFFECT_ANALYSIS.md      # 效果分析
    ├── product_analysis.md     # 产品分析
    └── technical_architecture.md # 技术架构
```

## 🚀 快速导航

### 新用户入门
1. [快速开始指南](setup/QUICKSTART.md) - 5分钟快速上手
2. [详细安装说明](setup/SETUP.md) - 完整的安装和配置步骤

### 开发者文档
- [技术架构](analysis/technical_architecture.md) - 系统架构设计
- [代码分析](analysis/CODE_ANALYSIS.md) - 代码结构分析
- [Git工作流程](GIT_WORKFLOW_SUMMARY.md) - 分支管理和提交规范

### API集成
- [七牛云API集成](api/QINIU_API_INTEGRATION.md) - 七牛云服务集成说明
- [仙宫GPU集成](api/XIANGONG_GPU_INTEGRATION.md) - GPU加速服务集成

### 问题修复
- [最新修复记录](fixes/FIX_NOTES.md) - 最近的bug修复说明
- [修复总结](fixes/FINAL_FIX_SUMMARY.md) - 完整的修复历史

### 项目分析
- [产品分析](analysis/product_analysis.md) - 产品功能和定位
- [效果分析](analysis/EFFECT_ANALYSIS.md) - 功能效果评估

## 📝 文档规范

### 文件命名规范
- 使用大写字母和下划线: `API_INTEGRATION.md`
- 或使用小写字母和下划线: `product_analysis.md`
- 保持一致性,避免混用

### 文档结构规范
每个文档应包含:
1. **标题** - 清晰的一级标题
2. **目录** - 对于长文档,提供目录导航
3. **概述** - 简要说明文档内容
4. **正文** - 详细内容,使用合适的标题层级
5. **参考链接** - 相关文档或外部资源链接

### Markdown格式规范
- 使用标准Markdown语法
- 代码块指定语言: \`\`\`python
- 表格对齐清晰
- 链接使用相对路径
- 图片存放在 `docs/images/` 目录

## 🔄 文档更新

### 何时更新文档
- 添加新功能时
- 修复重要bug时
- 修改API接口时
- 更新依赖版本时

### 如何更新文档
1. 在对应目录下编辑或创建文档
2. 更新本索引文件(如有必要)
3. 提交时在commit message中注明文档更新

## 📮 反馈

如发现文档问题或有改进建议,请:
1. 提交Issue
2. 创建Pull Request
3. 联系项目维护者

---

**最后更新**: 2025-10-26
**维护者**: 项目团队


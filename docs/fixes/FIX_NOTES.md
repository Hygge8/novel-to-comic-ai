# 删除功能修复说明

## 修复日期
2025-10-26

## 问题描述

用户报告无法删除生成任务和已上传的小说,点击删除按钮后返回404错误。

## 问题根源分析

### 问题1: 删除小说功能失效

**原因:**
- 前端代码在渲染小说列表时使用了 `novel.id` 作为删除按钮的参数
- 但数据库返回的小说数据中,ID字段实际为 `novel.novel_id`
- 导致传递 `undefined` 到后端API,返回404错误

**影响代码:**
- `frontend/app.js` 第204行: `onclick="deleteNovel('${novel.id}')"`
- `frontend/app.js` 第220行: `<option value="${novel.id}">`

### 问题2: 删除任务功能缺失

**原因:**
- 前端任务列表中完全没有删除按钮
- 后端没有实现删除任务的API接口
- 数据库模块没有提供删除任务的方法

## 修复内容

### 1. 前端修复 (frontend/app.js)

#### 修复小说ID字段问题
```javascript
// 修复前
onclick="deleteNovel('${novel.id}')"
<option value="${novel.id}">

// 修复后
onclick="deleteNovel('${novel.novel_id}')"
<option value="${novel.novel_id}">
```

#### 修复任务ID字段问题
```javascript
// 修复前
onclick="viewManga('${task.id}')"
onclick="downloadManga('${task.id}')"

// 修复后
onclick="viewManga('${task.task_id}')"
onclick="downloadManga('${task.task_id}')"
```

#### 添加删除任务按钮
在任务列表渲染中添加删除按钮:
```javascript
<button class="btn btn-danger" onclick="deleteTask('${task.task_id}')">删除</button>
```

#### 实现deleteTask函数
添加完整的删除任务功能,包括:
- 确认对话框
- API调用
- 加载状态显示
- 错误处理
- 列表刷新

### 2. 后端修复 (app.py)

#### 添加删除任务API接口
```python
@app.delete("/api/task/{task_id}")
async def delete_task(task_id: str):
    """删除任务"""
    # 验证任务存在
    # 删除输出文件目录
    # 删除数据库记录
    # 返回成功响应
```

**功能特性:**
- 验证任务是否存在
- 删除任务相关的输出文件目录
- 删除数据库中的任务和结果记录
- 完整的错误处理和日志记录

### 3. 数据库修复 (database.py)

#### 添加delete_task方法
```python
def delete_task(self, task_id: str) -> bool:
    """删除任务"""
    # 删除任务文件
    # 删除结果文件
    # 从索引中删除
```

**功能特性:**
- 删除任务JSON文件
- 删除结果JSON文件
- 从索引中移除记录
- 完整的错误处理和日志记录

## 修复文件清单

1. **frontend/app.js**
   - 修复小说列表ID字段 (novel.id → novel.novel_id)
   - 修复小说选择下拉框ID字段
   - 修复任务列表ID字段 (task.id → task.task_id)
   - 添加删除任务按钮
   - 实现deleteTask函数

2. **app.py**
   - 添加 `DELETE /api/task/{task_id}` 接口
   - 实现任务删除逻辑
   - 添加文件清理功能

3. **database.py**
   - 添加 `delete_task` 方法
   - 实现任务数据删除逻辑

## 测试建议

### 测试删除小说功能
1. 上传一个小说文件
2. 在"已上传的小说"列表中点击"删除"按钮
3. 确认删除对话框
4. 验证小说从列表中消失
5. 验证文件系统中的文件被删除

### 测试删除任务功能
1. 创建一个漫画生成任务
2. 等待任务完成或处于任意状态
3. 在"生成任务"列表中点击"删除"按钮
4. 确认删除对话框
5. 验证任务从列表中消失
6. 验证输出目录被删除

## 兼容性说明

- 修复向后兼容,不影响现有功能
- 所有修改遵循现有代码风格和架构
- 错误处理机制完善,不会影响其他功能

## 后续优化建议

1. **批量删除**: 支持选择多个项目进行批量删除
2. **软删除**: 实现软删除机制,支持恢复已删除项目
3. **权限控制**: 添加删除权限验证
4. **删除确认**: 增强删除确认对话框,显示更多详细信息
5. **数据统计**: 在删除时显示将要删除的文件大小和数量


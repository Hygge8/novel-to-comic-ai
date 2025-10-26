# 清除浏览器缓存指南

## 为什么需要清除缓存?

前端JavaScript和CSS文件被修改后,浏览器可能仍然使用旧的缓存版本,导致修复后的功能无法生效。

## 快速清除方法

### 方法1: 硬刷新 (推荐)

**Windows/Linux**:
```
Ctrl + Shift + R
```

**Mac**:
```
Cmd + Shift + R
```

**效果**: 强制重新加载当前页面的所有资源

### 方法2: 清除所有缓存

#### Chrome浏览器

1. 打开设置: `Ctrl + Shift + Delete` (Windows/Linux) 或 `Cmd + Shift + Delete` (Mac)
2. 选择时间范围: **全部时间**
3. 勾选: **缓存的图片和文件**
4. 点击: **清除数据**

#### Firefox浏览器

1. 打开设置: `Ctrl + Shift + Delete`
2. 选择时间范围: **全部**
3. 勾选: **缓存**
4. 点击: **立即清除**

#### Edge浏览器

1. 打开设置: `Ctrl + Shift + Delete`
2. 选择时间范围: **所有时间**
3. 勾选: **缓存的图像和文件**
4. 点击: **立即清除**

### 方法3: 无痕模式 (测试用)

**Windows/Linux**:
```
Ctrl + Shift + N  (Chrome/Edge)
Ctrl + Shift + P  (Firefox)
```

**Mac**:
```
Cmd + Shift + N  (Chrome/Edge)
Cmd + Shift + P  (Firefox)
```

**优点**: 每次都是全新环境,无缓存干扰
**缺点**: 需要重新登录,不保存任何数据

### 方法4: 开发者模式禁用缓存 (开发用)

1. 打开开发者工具: `F12`
2. 切换到 **Network** 标签
3. 勾选: **Disable cache**
4. 保持开发者工具打开状态

**优点**: 开发时自动禁用缓存
**缺点**: 需要一直开着开发者工具

## 验证缓存是否清除

### 检查文件版本

1. 打开开发者工具 (F12)
2. 切换到 **Network** 标签
3. 刷新页面 (F5)
4. 找到 `app.js` 文件
5. 查看 **Size** 列:
   - 如果显示 `(disk cache)` 或 `(memory cache)` → 使用了缓存
   - 如果显示文件大小 (如 `16.3 KB`) → 重新加载了

### 检查文件内容

1. 打开开发者工具 (F12)
2. 切换到 **Sources** 标签
3. 找到 `frontend/app.js`
4. 搜索 `deleteTask` 函数
5. 如果找到 → 缓存已清除
6. 如果找不到 → 仍在使用旧缓存

## 常见问题

### Q1: 硬刷新后仍然不生效?

**解决方法**:
1. 完全关闭浏览器
2. 重新打开浏览器
3. 访问页面

### Q2: 清除缓存后登录信息丢失?

**原因**: 清除了所有浏览数据,包括Cookie

**解决方法**:
- 只清除 **缓存的图片和文件**
- 不要勾选 **Cookie和其他网站数据**

### Q3: 如何确认使用的是最新代码?

**方法1**: 查看文件哈希
```bash
md5sum frontend/app.js
```
应该显示: `f2a49e7530d5c77cff16303984c5053a`

**方法2**: 查看版本号
打开 `README.md`,底部应该显示:
```
**版本**: 1.0.1
**最后更新**: 2025-10-26
```

## 测试清单

清除缓存后,请测试以下功能:

- [ ] 上传小说 → 应该显示在列表中
- [ ] 删除小说 → 应该从列表中消失 (不再返回404)
- [ ] 选择小说 → 下拉框应该显示正确的小说
- [ ] 生成漫画 → 应该创建任务 (不再返回404)
- [ ] 查看任务 → 应该显示进度
- [ ] 删除任务 → 应该有删除按钮且功能正常

## 开发者提示

### 自动添加版本号

为了避免缓存问题,可以在HTML中添加版本号:

```html
<script src="app.js?v=1.0.1"></script>
<link rel="stylesheet" href="style.css?v=1.0.1">
```

每次更新时修改版本号,浏览器会自动重新加载。

### 设置HTTP缓存头

在FastAPI中设置缓存策略:

```python
from fastapi.responses import FileResponse

@app.get("/app.js")
async def get_app_js():
    return FileResponse(
        "frontend/app.js",
        headers={
            "Cache-Control": "no-cache, no-store, must-revalidate",
            "Pragma": "no-cache",
            "Expires": "0"
        }
    )
```

## 总结

**最简单的方法**: 使用硬刷新 `Ctrl + Shift + R`

**最彻底的方法**: 清除所有缓存 + 关闭浏览器 + 重新打开

**开发时推荐**: 开启开发者工具的 "Disable cache" 选项

---

**重要提醒**: 每次修改前端代码后,都必须清除浏览器缓存才能看到效果!


# 调试工具

本目录包含项目的调试和故障排除工具。

## 📁 文件说明

| 文件 | 说明 | 用途 |
|------|------|------|
| [debug.html](debug.html) | Web界面API测试工具 | 在浏览器中测试所有API接口 |
| [debug_database.py](debug_database.py) | 数据库调试脚本 | 检查数据库保存和读取 |
| [CLEAR_CACHE.md](CLEAR_CACHE.md) | 浏览器缓存清除指南 | 解决前端更新不生效的问题 |

## 🔧 使用方法

### 1. Web界面API测试

```bash
# 确保应用正在运行
python app.py

# 在浏览器中打开
http://localhost:8000/debug.html
```

功能:
- ✅ 检查服务器状态
- ✅ 获取小说列表
- ✅ 测试生成漫画
- ✅ 获取任务列表
- ✅ 查看详细的请求和响应

### 2. 数据库调试

```bash
python debug_database.py
```

输出信息:
- 📊 数据库统计 (小说数量、任务数量)
- 📁 最新文件列表
- 🧪 测试数据库操作 (保存、读取、删除)
- ✅ 验证数据完整性

### 3. 清除浏览器缓存

参考 [CLEAR_CACHE.md](CLEAR_CACHE.md),包含:
- Chrome缓存清除方法
- Firefox缓存清除方法
- Safari缓存清除方法
- Edge缓存清除方法

## 🐛 常见问题

### 问题1: 前端修改不生效

**原因**: 浏览器缓存了旧的JavaScript文件

**解决**: 
1. 硬刷新: `Ctrl + Shift + R` (Windows/Linux) 或 `Cmd + Shift + R` (Mac)
2. 清除缓存: 参考 [CLEAR_CACHE.md](CLEAR_CACHE.md)
3. 使用无痕模式测试

### 问题2: 生成漫画返回404

**原因**: 数据库中没有小说数据

**解决**:
1. 运行 `python debug_database.py` 检查数据库
2. 使用 `debug.html` 测试API
3. 检查目录权限和磁盘空间

### 问题3: 上传小说失败

**原因**: 目录权限或磁盘空间问题

**解决**:
```bash
# 创建必要的目录
mkdir -p data/novels data/tasks data/results uploads outputs temp

# 设置权限
chmod -R 755 data/ uploads/ outputs/ temp/

# 检查磁盘空间
df -h
```

## 📊 调试流程

### 完整的故障排除流程

1. **检查服务器**
   ```bash
   # 确认应用正在运行
   ps aux | grep "python.*app.py"
   ```

2. **检查数据库**
   ```bash
   python debug_database.py
   ```

3. **测试API**
   - 打开 `http://localhost:8000/debug.html`
   - 依次测试各个接口

4. **检查浏览器**
   - 打开开发者工具 (F12)
   - 查看Console和Network标签
   - 清除缓存并硬刷新

5. **查看日志**
   - 检查终端输出
   - 查找ERROR或WARNING信息

## 🔗 相关文档

- [故障排除指南](../fixes/README_FIXES.md)
- [API文档](../api/README_QINIU_API.md)
- [快速开始](../setup/QUICKSTART.md)

## 💡 调试技巧

### 使用curl测试API

```bash
# 获取小说列表
curl http://localhost:8000/api/novels

# 测试生成漫画
curl -X POST http://localhost:8000/api/generate-manga \
  -H "Content-Type: application/json" \
  -d '{"novel_id":"xxx","manga_style":"anime","panels_count":6}'
```

### Python交互式调试

```python
python3
>>> from database import Database
>>> db = Database()
>>> novels = db.get_all_novels()
>>> print(f"小说数量: {len(novels)}")
```

### 实时查看日志

```bash
python app.py 2>&1 | tee app.log
```

---

**需要帮助?** 查看 [故障排除文档](../fixes/) 或在GitHub Issues提问。


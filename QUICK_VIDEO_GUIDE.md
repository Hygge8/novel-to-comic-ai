# 快速视频录制指南

## 最简单的方法 (5分钟搞定)

### 使用Loom (推荐)

**优点**: 
- ✅ 完全免费
- ✅ 无需安装软件
- ✅ 自动上传到云端
- ✅ 可直接分享链接

**步骤**:

1. **注册Loom**
   - 访问: https://www.loom.com/
   - 使用Google账号快速注册
   - 安装Chrome扩展

2. **开始录制**
   - 点击Chrome工具栏的Loom图标
   - 选择"Screen Only" (仅录屏)
   - 选择"Current Tab" (当前标签页)
   - 点击"Start Recording"

3. **执行演示**
   - 上传小说
   - 生成漫画
   - 查看结果
   - 下载PDF

4. **完成录制**
   - 点击"Stop Recording"
   - 自动上传和处理
   - 获得分享链接

5. **下载视频**
   - 打开录制页面
   - 点击"Download"
   - 选择"Download Video"
   - 保存为 `demo_video.mp4`

---

## 使用Mac QuickTime (Mac用户)

**优点**:
- ✅ 系统自带,无需安装
- ✅ 操作简单
- ✅ 质量高

**步骤**:

1. **打开QuickTime Player**
   - 应用程序 → QuickTime Player

2. **新建屏幕录制**
   - 文件 → 新建屏幕录制
   - 或按 `Ctrl + Cmd + N`

3. **设置选项**
   - 点击录制按钮旁的下拉箭头
   - 选择麦克风 (如需旁白)
   - 勾选"在录制中显示鼠标点按"

4. **开始录制**
   - 点击红色录制按钮
   - 点击屏幕任意位置开始全屏录制
   - 或拖拽选择录制区域

5. **执行演示**
   - 打开浏览器
   - 访问 http://localhost:8000
   - 演示所有功能

6. **停止录制**
   - 点击菜单栏的停止按钮
   - 或按 `Ctrl + Cmd + Esc`

7. **导出视频**
   - 文件 → 导出为 → 1080p
   - 保存为 `demo_video.mp4`

---

## 使用OBS Studio (所有平台)

**优点**:
- ✅ 完全免费开源
- ✅ 功能强大
- ✅ 跨平台

**快速设置**:

1. **下载安装**
   - 访问: https://obsproject.com/
   - 下载对应平台版本
   - 安装

2. **首次配置**
   - 运行OBS
   - 跳过自动配置向导
   - 使用默认设置

3. **添加源**
   - 在"来源"区域点击"+"
   - 选择"显示器采集" (Windows) 或 "屏幕捕获" (Mac)
   - 点击"确定"

4. **开始录制**
   - 点击右下角"开始录制"按钮
   - 执行演示
   - 点击"停止录制"

5. **查找视频**
   - 文件 → 显示录像
   - 视频保存在默认位置

---

## 使用Windows Game Bar (Windows 10/11)

**优点**:
- ✅ 系统自带
- ✅ 快捷键操作
- ✅ 轻量级

**步骤**:

1. **打开Game Bar**
   - 按 `Win + G`
   - 首次使用需要确认

2. **开始录制**
   - 点击录制按钮
   - 或按 `Win + Alt + R`

3. **执行演示**
   - 演示所有功能

4. **停止录制**
   - 再次按 `Win + Alt + R`
   - 或点击停止按钮

5. **查找视频**
   - 视频保存在: `C:\Users\你的用户名\Videos\Captures\`

---

## 演示内容清单

### 必须包含的内容

- [ ] 打开应用首页
- [ ] 上传小说文件
- [ ] 填写标题和作者
- [ ] 选择小说
- [ ] 选择漫画风格
- [ ] 设置分镜数量
- [ ] 点击"开始生成"
- [ ] 显示任务进度
- [ ] 查看生成结果
- [ ] 下载PDF文件

### 可选内容

- [ ] 删除小说
- [ ] 删除任务
- [ ] 多个风格对比
- [ ] 打开PDF查看

---

## 录制技巧

### 1. 准备工作

```bash
# 1. 确保应用运行
python app.py

# 2. 准备测试文件
# 创建一个简短的测试小说 (500-1000字)

# 3. 清除浏览器缓存
# 使用新的无痕窗口
```

### 2. 浏览器设置

- 隐藏书签栏: `Ctrl + Shift + B`
- 缩放100%: `Ctrl + 0`
- 全屏模式: `F11` (可选)

### 3. 操作要点

- **慢一点**: 不要操作太快
- **停顿**: 每个操作后停顿2秒
- **流畅**: 避免重复和失误
- **完整**: 确保所有步骤都录制到

### 4. 常见问题

**Q: 视频文件太大怎么办?**

A: 使用在线压缩工具:
- https://www.freeconvert.com/video-compressor
- https://www.videosmaller.com/

目标: <50MB (GitHub建议) 或 <100MB (最大)

**Q: 如何添加字幕?**

A: 使用免费工具:
- **剪映** (中文): https://www.capcut.cn/
- **DaVinci Resolve** (专业): https://www.blackmagicdesign.com/products/davinciresolve

**Q: 需要配音吗?**

A: 不是必须的,但建议:
- 简短的文字说明
- 或背景音乐
- 或完整的旁白

---

## 上传到GitHub

### 方法1: 直接提交 (小于50MB)

```bash
cd /path/to/sd_test

# 添加视频文件
git add docs/assets/demo_video.mp4

# 提交
git commit -m "docs: 添加演示视频"

# 推送
git push origin main
```

### 方法2: Git LFS (50MB-100MB)

```bash
# 安装Git LFS
git lfs install

# 追踪视频文件
git lfs track "*.mp4"

# 添加.gitattributes
git add .gitattributes

# 添加视频
git add docs/assets/demo_video.mp4

# 提交和推送
git commit -m "docs: 添加演示视频 (使用Git LFS)"
git push origin main
```

### 方法3: GitHub Release (>100MB)

1. 访问: https://github.com/Hygge8/sd_test/releases
2. 点击 "Create a new release"
3. 标签: `v1.0.1`
4. 标题: `v1.0.1 - 演示视频`
5. 上传视频文件
6. 点击 "Publish release"

### 方法4: 外部链接 (推荐)

上传到视频平台,在README中添加链接:

**YouTube**:
```markdown
[![演示视频](https://img.youtube.com/vi/VIDEO_ID/maxresdefault.jpg)](https://www.youtube.com/watch?v=VIDEO_ID)
```

**Bilibili**:
```markdown
[观看演示视频](https://www.bilibili.com/video/BVXXXXXXXX)
```

**Loom**:
```markdown
[观看演示视频](https://www.loom.com/share/VIDEO_ID)
```

---

## 更新README

在README.md中添加视频部分:

```markdown
## 📹 演示视频

### 完整功能演示

观看5分钟视频,了解如何使用小说转漫画生成器:

[![演示视频](docs/assets/thumbnail.jpg)](https://www.youtube.com/watch?v=VIDEO_ID)

或 [直接下载视频](https://github.com/Hygge8/sd_test/releases/download/v1.0.1/demo_video.mp4)

### 功能预览

![功能演示](docs/assets/screenshot_preview.png)

*生成的漫画分镜效果展示*
```

---

## 时间估算

| 任务 | 时间 |
|------|------|
| 准备工作 | 5-10分钟 |
| 录制视频 | 5-10分钟 |
| 简单剪辑 | 5-10分钟 |
| 上传处理 | 5-10分钟 |
| **总计** | **20-40分钟** |

---

## 最终检查

录制完成后,检查:

- [ ] 视频清晰,无模糊
- [ ] 操作流畅,无卡顿
- [ ] 所有功能都演示到
- [ ] 没有敏感信息 (API密钥等)
- [ ] 文件大小合理
- [ ] 格式为MP4
- [ ] 文件命名正确

---

## 需要帮助?

如果遇到问题:

1. 查看 [DEMO_VIDEO_SCRIPT.md](DEMO_VIDEO_SCRIPT.md) 详细脚本
2. 参考 [troubleshooting_404.md](troubleshooting_404.md) 故障排除
3. 在GitHub Issues提问

---

**预计完成时间**: 30分钟内

**难度**: ⭐⭐☆☆☆ (简单)

祝录制顺利! 🎬


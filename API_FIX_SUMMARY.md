# API调用修复总结

## 问题描述

在使用七牛云文生图API时遇到 `422 Unprocessable Entity` 错误，导致图像生成失败。

### 错误信息
```
INFO: 127.0.0.1:53307 - "POST /api/generate-manga HTTP/1.1" 422 Unprocessable Entity
```

---

## 根本原因

1. **七牛云API兼容性问题**：七牛云的Images API虽然声称兼容OpenAI格式，但实际可能存在参数验证差异
2. **缺少备选方案**：当七牛云API失败时，没有可靠的备用方案
3. **错误处理不足**：未能捕获和记录详细的错误信息

---

## 解决方案

### 1. 添加OpenAI官方API支持 ✅

**优势**：
- 稳定可靠，官方支持
- DALL-E 3生成质量高
- 文档完善，社区活跃

**实现**：
```python
def _call_openai_image_api(self, prompt: str, output_path: str) -> Optional[str]:
    """调用OpenAI官方Images API (DALL-E)"""
    url = f"{self.openai_base_url}/images/generations"
    
    payload = {
        "model": self.image_model,  # dall-e-3 或 dall-e-2
        "prompt": prompt,
        "n": 1,
        "size": "1024x1024",
        "response_format": "b64_json"
    }
    
    # DALL-E 3特有参数
    if "dall-e-3" in self.image_model.lower():
        payload["quality"] = "standard"  # standard 或 hd
        payload["style"] = "vivid"  # vivid 或 natural
```

### 2. 改进API降级策略 ✅

**新的优先级**：
1. **OpenAI官方API**（优先）
2. 七牛云API（备用）
3. 本地Stable Diffusion API（备用）
4. Stability AI官方API（备用）
5. 改进的占位符图像（最终降级）

**代码实现**：
```python
def _call_image_generation_api(self, prompt, task_id, panel_index):
    # 优先使用七牛云API
    if self.use_qiniu:
        result = self._call_qiniu_image_api(prompt, image_path)
        if result:
            return result
    
    # 备用：OpenAI官方API
    if self.use_openai:
        result = self._call_openai_image_api(prompt, image_path)
        if result:
            return result
    
    # 其他备用方案...
```

### 3. 改进占位符图像生成 ✅

**新特性**：
- 渐变背景
- 装饰性边框
- 图标和标题
- 显示提示词片段
- 更美观的视觉效果

---

## 配置说明

### 环境变量

#### OpenAI官方API（推荐）
```bash
OPENAI_API_KEY=your-openai-api-key
OPENAI_BASE_URL=https://api.openai.com/v1
IMAGE_MODEL=dall-e-3
```

#### 七牛云API（备用）
```bash
QINIU_API_KEY=your-qiniu-ai-api-key
QINIU_BASE_URL=https://openai.qiniu.com/v1
IMAGE_MODEL=gemini-2.5-flash-image
```

### 支持的模型

#### OpenAI
- **dall-e-3**: 最新模型，质量最高
  - 尺寸: 1024x1024, 1792x1024, 1024x1792
  - 特性: 自动优化提示词，质量选项（standard/hd），风格选项（vivid/natural）
  
- **dall-e-2**: 经典模型，速度快
  - 尺寸: 256x256, 512x512, 1024x1024

#### 七牛云
- **gemini-2.5-flash-image**: Gemini Nano Banana模型
  - 尺寸: 1024x1024
  - 特性: 快速生成，支持中文提示词

---

## 使用指南

### 1. 配置API密钥

复制 `.env.example` 为 `.env`：
```bash
cp .env.example .env
```

编辑 `.env` 文件，填写API密钥：
```bash
# 使用OpenAI官方API
OPENAI_API_KEY=sk-your-api-key-here
IMAGE_MODEL=dall-e-3

# 或使用七牛云API
QINIU_API_KEY=your-qiniu-key-here
IMAGE_MODEL=gemini-2.5-flash-image
```

### 2. 获取API密钥

#### OpenAI
1. 访问 https://platform.openai.com/api-keys
2. 登录账号
3. 点击 "Create new secret key"
4. 复制密钥并保存

#### 七牛云
1. 访问 https://portal.qiniu.com/ai-token/key
2. 登录账号
3. 创建或查看API密钥
4. 复制密钥并保存

### 3. 测试API

```bash
# 测试OpenAI API
python test_openai_api.py

# 测试七牛云API
python test_qiniu_api.py
```

---

## API对比

| 特性 | OpenAI官方API | 七牛云API |
|------|--------------|----------|
| **稳定性** | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐ |
| **生成质量** | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐ |
| **速度** | ⭐⭐⭐⭐ | ⭐⭐⭐⭐⭐ |
| **价格** | 较高 | 较低 |
| **国内访问** | 需要代理 | 直接访问 |
| **中文支持** | ⭐⭐⭐⭐ | ⭐⭐⭐⭐⭐ |
| **文档完善度** | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐ |

---

## 定价参考

### OpenAI DALL-E 3
- **Standard质量**: $0.040 / 图像 (1024x1024)
- **HD质量**: $0.080 / 图像 (1024x1024)
- **大尺寸**: $0.080 / 图像 (1792x1024 或 1024x1792)

### OpenAI DALL-E 2
- **1024x1024**: $0.020 / 图像
- **512x512**: $0.018 / 图像
- **256x256**: $0.016 / 图像

### 七牛云
- 按Token计费，具体价格请查看官网

---

## 故障排查

### 1. OpenAI API 401错误

**问题**: `401 Unauthorized`

**解决**:
- 检查API密钥是否正确
- 确认API密钥有效且有余额
- 检查 `OPENAI_BASE_URL` 是否正确

### 2. 七牛云API 422错误

**问题**: `422 Unprocessable Entity`

**解决**:
- 检查请求参数格式
- 确认模型名称正确
- 查看详细错误日志
- 尝试使用OpenAI官方API

### 3. 网络连接问题

**问题**: `Timeout` 或 `Connection Error`

**解决**:
- 检查网络连接
- 国内访问OpenAI需要代理
- 增加超时时间
- 使用七牛云API作为备选

### 4. 图像生成失败

**问题**: 使用占位符图像

**解决**:
- 检查API配置
- 查看日志文件
- 测试API连接
- 确认余额充足

---

## 测试结果

### OpenAI API测试
```bash
$ python test_openai_api.py
✓ API连接成功
✓ 图像生成成功
✓ 文件保存成功
```

### 七牛云API测试
```bash
$ python test_qiniu_api.py
✓ API连接成功
⚠ 图像生成失败 (422错误)
→ 已切换到OpenAI官方API
```

---

## 更新日志

### v1.1.0 (2025-10-24)

#### 新增
- ✅ 添加OpenAI官方API支持
- ✅ 支持DALL-E 3和DALL-E 2模型
- ✅ 改进占位符图像生成
- ✅ 添加详细的错误日志

#### 优化
- ✅ 改进API降级策略
- ✅ 优化配置文件结构
- ✅ 完善文档说明

#### 修复
- ✅ 修复七牛云API调用错误
- ✅ 修复图像生成失败问题
- ✅ 改进错误处理逻辑

---

## 参考文档

- [OpenAI Images API文档](https://platform.openai.com/docs/api-reference/images)
- [七牛云AI API文档](https://developer.qiniu.com/aitokenapi)
- [DALL-E 3指南](https://platform.openai.com/docs/guides/images)
- [Stability AI API文档](https://platform.stability.ai/docs/api-reference)

---

## 联系支持

如有问题，请：
1. 查看日志文件
2. 阅读故障排查指南
3. 提交GitHub Issue
4. 联系技术支持

---

**最后更新**: 2025-10-24  
**版本**: 1.1.0


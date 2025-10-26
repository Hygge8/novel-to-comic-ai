# 七牛云文生图API集成说明

## 更新内容

本次更新集成了**七牛云AI大模型推理API**的文生图功能，使用 `gemini-2.5-flash-image` 模型生成高质量的漫画分镜图像。

---

## 主要改进

### 1. **集成七牛云文生图API** ✨

- 使用七牛云官方的 `/images/generations` 接口
- 支持 `gemini-2.5-flash-image` (Nano Banana) 模型
- 兼容OpenAI Images API格式
- 返回Base64编码的PNG图像

### 2. **多级降级策略** 🔄

API调用优先级：
1. **七牛云文生图API** (优先)
2. 本地Stable Diffusion API (备用)
3. Stability AI官方API (备用)
4. 模拟生成/占位符 (最终降级)

### 3. **完善的错误处理** 🛡️

- 详细的日志记录
- Token使用统计
- 超时处理（120秒）
- 网络异常捕获
- 完整的错误堆栈跟踪

### 4. **智能图像处理** 🖼️

- 自动解码Base64图像数据
- 调整图像尺寸（1024x1024 → 512x512）
- 使用高质量的LANCZOS重采样算法
- 保存为PNG格式

---

## 配置方法

### 1. 获取七牛云API密钥

访问 [七牛云开发者中心](https://portal.qiniu.com/ai-token/key) 获取API KEY。

### 2. 配置环境变量

在 `.env` 文件中添加：

```bash
# 七牛云API配置
OPENAI_API_KEY=your-qiniu-ai-api-key
OPENAI_BASE_URL=https://openai.qiniu.com/v1

# 模型配置
LLM_MODEL=gpt-4o-mini
IMAGE_MODEL=gemini-2.5-flash-image
```

### 3. 启动应用

```bash
python app.py
```

---

## API调用示例

### 请求示例

```bash
curl "https://openai.qiniu.com/v1/images/generations" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_API_KEY" \
  -d '{
    "model": "gemini-2.5-flash-image",
    "prompt": "一只可爱的橘猫坐在窗台上看着夕阳，照片风格，高清画质",
    "n": 1,
    "size": "1024x1024"
  }'
```

### 响应示例

```json
{
  "created": 1234567890,
  "data": [
    {
      "b64_json": "iVBORw0KGgoAAAANSUhEUgA..."
    }
  ],
  "size": "1024x1024",
  "output_format": "png",
  "usage": {
    "total_tokens": 5234,
    "input_tokens": 234,
    "output_tokens": 5000
  }
}
```

---

## 代码变更

### `manga_generator.py`

#### 新增方法

```python
def _call_qiniu_image_api(self, prompt: str, output_path: str) -> Optional[str]:
    """
    调用七牛云文生图API
    
    - 构建请求头和请求体
    - 调用 /images/generations 接口
    - 解码Base64图像数据
    - 调整图像尺寸并保存
    - 记录Token使用情况
    """
```

#### 修改方法

```python
def __init__(self):
    """
    新增七牛云API配置：
    - qiniu_base_url
    - qiniu_api_key
    - image_model
    """

def _call_image_generation_api(self, prompt: str, task_id: str, panel_index: int):
    """
    修改API调用优先级：
    1. 七牛云API (优先)
    2. 本地SD API (备用)
    3. Stability API (备用)
    4. 模拟生成 (降级)
    """
```

### `.env.example`

新增配置项：

```bash
IMAGE_MODEL=gemini-2.5-flash-image
```

---

## 使用效果

### 优化前

- ❌ 使用不兼容的API端点
- ❌ SSL连接错误
- ❌ 所有图像生成失败
- ❌ 只能使用简单的占位符

### 优化后

- ✅ 使用官方文生图API
- ✅ 正确的请求格式
- ✅ 成功生成高质量图像
- ✅ 完善的降级策略

---

## 支持的图像尺寸

| 类型 | 尺寸列表 |
|------|---------|
| **正方形** | `1024x1024` |
| **横向** | `1536x1024`, `1792x1024`, `1344x768`, `1248x832`, `1184x864`, `1152x896`, `1536x672` |
| **纵向** | `1024x1536`, `1024x1792`, `768x1344`, `832x1248`, `864x1184`, `896x1152` |

---

## 提示词优化建议

### 好的提示词应包含

1. **主体描述**: 人物、物体、场景
2. **风格描述**: 照片、插画、动漫、写实等
3. **质量描述**: 高清、4K、专业、详细等
4. **细节描述**: 光线、色彩、构图、氛围等

### 示例

```
"一只橘色的猫，坐在窗台上，温暖的阳光，柔和的阴影，专业摄影，高清画质，4K分辨率，anime style, vibrant colors"
```

---

## 费用说明

七牛云文生图API按Token计费：

- **输入Token**: 提示词文本
- **输出Token**: 生成的图像

具体费用请参考：[七牛云AI大模型推理定价](https://www.qiniu.com/products/ai-token)

---

## 故障排查

### 1. API调用失败

**检查项：**
- API KEY是否正确
- 网络连接是否正常
- API端点是否正确

**日志示例：**
```
ERROR:manga_generator:七牛云API返回错误: 401 - Unauthorized
```

**解决方法：**
- 检查 `OPENAI_API_KEY` 配置
- 确认API KEY有效且有足够余额

### 2. 图像生成超时

**日志示例：**
```
ERROR:manga_generator:七牛云API请求超时
```

**解决方法：**
- 增加超时时间（当前为120秒）
- 检查网络连接速度
- 尝试使用备用API端点

### 3. 响应格式错误

**日志示例：**
```
ERROR:manga_generator:响应中没有b64_json字段
```

**解决方法：**
- 检查API响应日志
- 确认模型是否支持
- 联系七牛云技术支持

---

## 参考文档

- [七牛云文生图API文档](https://developer.qiniu.com/aitokenapi/13166/text-to-image-api)
- [七牛云AI大模型推理](https://developer.qiniu.com/aitokenapi)
- [获取API KEY](https://portal.qiniu.com/ai-token/key)
- [模型用量查询](https://portal.qiniu.com/ai-token/usage)

---

## 下一步计划

- [ ] 支持更多图像尺寸选项
- [ ] 添加图像质量参数（standard/hd）
- [ ] 支持批量生成（n > 1）
- [ ] 集成可灵系列模型（kling-*）
- [ ] 添加图像缓存机制
- [ ] 优化Token使用统计

---

## 贡献者

- 集成开发: Manus AI Agent
- API文档: 七牛云开发者中心
- 测试反馈: 项目用户

---

**更新时间**: 2025-10-24  
**分支**: `feature/qiniu-text-to-image-api`


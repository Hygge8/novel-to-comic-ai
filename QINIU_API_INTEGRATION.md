# 七牛云文生图API集成说明

## API概述

七牛云AI大模型推理API支持文生图（Text-to-Image）功能，兼容OpenAI Images API接口格式。

### API端点

- **主接入点**: `https://openai.qiniu.com/v1`
- **备接入点**: `https://api.qnaigc.com/v1`
- **接口路径**: `/images/generations`

### 支持的模型

| 模型ID | 模型名称 | 说明 | 状态 |
|--------|---------|------|------|
| `gemini-2.5-flash-image` | Gemini 2.5 Flash Image (Nano Banana) | 谷歌最新的快速文生图模型 | ✅ 已推出 |
| `kling-*` | 可灵系列 | 快手可灵文生图模型系列 | 🚀 即将推出 |

---

## 请求格式

### Header参数

```json
{
  "Content-Type": "application/json",
  "Authorization": "Bearer YOUR_API_KEY"
}
```

### Body参数

| 参数名 | 类型 | 必填 | 默认值 | 说明 |
|--------|------|------|--------|------|
| `model` | string | 是 | - | 图像生成模型名称 |
| `prompt` | string | 是 | - | 图像生成的文本描述提示词 |
| `n` | integer | 否 | 1 | 生成图像数量（1-10） |
| `size` | string | 否 | - | 图像尺寸，格式：`宽x高` |
| `temperature` | float | 否 | - | 生成温度（0.0-2.0） |
| `top_p` | float | 否 | - | 核采样参数（0.0-1.0） |
| `top_k` | integer | 否 | - | Top-K采样参数 |

### 支持的图像尺寸

- **正方形**: `1024x1024`
- **横向**: `1536x1024`, `1792x1024`, `1344x768`, `1248x832`, `1184x864`, `1152x896`, `1536x672`
- **纵向**: `1024x1536`, `1024x1792`, `768x1344`, `832x1248`, `864x1184`, `896x1152`

---

## 响应格式

### 成功响应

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

### 响应字段说明

| 字段名 | 类型 | 说明 |
|--------|------|------|
| `created` | integer | 响应创建时间戳（Unix时间戳） |
| `data` | array | 生成的图像数据数组 |
| `data[].b64_json` | string | Base64编码的图像数据（PNG格式） |
| `size` | string | 图像尺寸 |
| `output_format` | string | 输出格式（默认为png） |
| `usage` | object | Token使用统计信息 |

---

## 集成实现

### 1. 环境变量配置

在 `.env` 文件中添加：

```bash
# 七牛云AI API配置
OPENAI_BASE_URL=https://openai.qiniu.com/v1
OPENAI_API_KEY=your-qiniu-ai-api-key

# 文生图模型配置
IMAGE_MODEL=gemini-2.5-flash-image
```

### 2. Python实现示例

```python
import os
import base64
import requests
from typing import Optional

class QiniuImageGenerator:
    """七牛云文生图API客户端"""
    
    def __init__(self):
        self.base_url = os.getenv("OPENAI_BASE_URL", "https://openai.qiniu.com/v1")
        self.api_key = os.getenv("OPENAI_API_KEY")
        self.model = os.getenv("IMAGE_MODEL", "gemini-2.5-flash-image")
    
    def generate_image(
        self,
        prompt: str,
        size: str = "1024x1024",
        n: int = 1,
        temperature: Optional[float] = None,
        top_p: Optional[float] = None
    ) -> dict:
        """
        生成图像
        
        Args:
            prompt: 提示词
            size: 图像尺寸
            n: 生成数量
            temperature: 生成温度
            top_p: 核采样参数
        
        Returns:
            API响应
        """
        url = f"{self.base_url}/images/generations"
        
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.api_key}"
        }
        
        payload = {
            "model": self.model,
            "prompt": prompt,
            "n": n,
            "size": size
        }
        
        if temperature is not None:
            payload["temperature"] = temperature
        if top_p is not None:
            payload["top_p"] = top_p
        
        response = requests.post(url, headers=headers, json=payload)
        response.raise_for_status()
        
        return response.json()
    
    def save_image(self, b64_json: str, output_path: str):
        """
        保存Base64编码的图像
        
        Args:
            b64_json: Base64编码的图像数据
            output_path: 输出路径
        """
        image_data = base64.b64decode(b64_json)
        with open(output_path, 'wb') as f:
            f.write(image_data)
```

### 3. 使用示例

```python
# 初始化生成器
generator = QiniuImageGenerator()

# 生成图像
result = generator.generate_image(
    prompt="一只可爱的橘猫坐在窗台上看着夕阳，照片风格，高清画质",
    size="1024x1024",
    n=1
)

# 保存图像
if result["data"]:
    generator.save_image(
        result["data"][0]["b64_json"],
        "output.png"
    )
```

---

## 最佳实践

### 1. 提示词优化

**好的提示词应该包含：**
- 主体描述（人物、物体、场景）
- 风格描述（照片、插画、动漫等）
- 质量描述（高清、4K、专业等）
- 细节描述（光线、色彩、构图等）

**示例：**
```
"一只橘色的猫，坐在窗台上，温暖的阳光，柔和的阴影，专业摄影，高清画质，4K分辨率"
```

### 2. 参数调优

- **temperature**: 
  - 低值（0.2-0.5）：更确定、一致的结果
  - 高值（0.8-1.5）：更随机、创意的结果

- **top_p**:
  - 低值（0.5-0.7）：更集中的生成
  - 高值（0.9-1.0）：更多样的生成

### 3. 错误处理

```python
try:
    result = generator.generate_image(prompt)
except requests.exceptions.HTTPError as e:
    if e.response.status_code == 400:
        print("请求参数错误")
    elif e.response.status_code == 401:
        print("API密钥无效")
    elif e.response.status_code == 429:
        print("请求频率超限")
    else:
        print(f"API错误: {e}")
```

---

## 集成到漫画生成器

### 修改 `manga_generator.py`

```python
def _call_qiniu_image_api(self, prompt: str, size: str = "1024x1024") -> Optional[str]:
    """
    调用七牛云文生图API
    
    Args:
        prompt: 提示词
        size: 图像尺寸
    
    Returns:
        图像的Base64编码数据，失败返回None
    """
    try:
        url = f"{self.base_url}/images/generations"
        
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.api_key}"
        }
        
        payload = {
            "model": "gemini-2.5-flash-image",
            "prompt": prompt,
            "n": 1,
            "size": size
        }
        
        response = requests.post(url, headers=headers, json=payload, timeout=60)
        response.raise_for_status()
        
        result = response.json()
        
        if result.get("data") and len(result["data"]) > 0:
            return result["data"][0]["b64_json"]
        
        return None
        
    except Exception as e:
        logger.error(f"调用七牛云文生图API失败: {e}")
        return None
```

---

## 费用说明

根据七牛云Token计费，具体费用请参考：
- [AI大模型推理产品介绍](https://developer.qiniu.com/aitokenapi)
- [模型用量](https://portal.qiniu.com/ai-token/usage)

---

## 参考资料

- [七牛云文生图API文档](https://developer.qiniu.com/aitokenapi/13166/text-to-image-api)
- [七牛云AI大模型推理](https://developer.qiniu.com/aitokenapi)
- [获取API KEY](https://developer.qiniu.com/aitokenapi/13165/api-key)


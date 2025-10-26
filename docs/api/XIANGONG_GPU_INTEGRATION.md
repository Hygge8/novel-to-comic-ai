# 仙宫云GPU资源集成指南

## 概述

本文档说明如何集成仙宫云提供的GPU资源，用于Stable Diffusion图像生成。

---

## 仙宫云GPU资源信息

### 访问地址
```
https://rll0zk855dqvihlw-80.container.x-gpu.com/
```

### 端口映射
- **80端口**: Stable Diffusion WebUI主界面
- **可能的API端口**: 7860, 7861

---

## 集成步骤

### 1. 确认API端点

仙宫云GPU资源通常运行Stable Diffusion WebUI (Automatic1111)，API端点格式：

```
https://rll0zk855dqvihlw-80.container.x-gpu.com/sdapi/v1/txt2img
```

### 2. 配置环境变量

编辑 `.env` 文件：

```bash
# 仙宫云GPU资源配置
STABLE_DIFFUSION_API=https://rll0zk855dqvihlw-80.container.x-gpu.com
USE_LOCAL_SD_API=true

# 如果需要认证
# SD_API_USERNAME=your-username
# SD_API_PASSWORD=your-password
```

### 3. 测试连接

```bash
# 测试API连接
curl https://rll0zk855dqvihlw-80.container.x-gpu.com/sdapi/v1/sd-models

# 测试图像生成
curl -X POST https://rll0zk855dqvihlw-80.container.x-gpu.com/sdapi/v1/txt2img \
  -H "Content-Type: application/json" \
  -d '{
    "prompt": "a beautiful landscape",
    "steps": 20,
    "width": 512,
    "height": 512
  }'
```

---

## API调用示例

### Python代码

```python
import requests
import base64
from PIL import Image
import io

def generate_image_xiangong(prompt: str, output_path: str):
    """使用仙宫云GPU生成图像"""
    
    url = "https://rll0zk855dqvihlw-80.container.x-gpu.com/sdapi/v1/txt2img"
    
    payload = {
        "prompt": prompt,
        "negative_prompt": "blurry, low quality, distorted",
        "steps": 30,
        "cfg_scale": 7,
        "width": 512,
        "height": 512,
        "sampler_name": "DPM++ 2M Karras",
        "batch_size": 1
    }
    
    response = requests.post(url, json=payload, timeout=120)
    
    if response.status_code == 200:
        result = response.json()
        
        if "images" in result and len(result["images"]) > 0:
            # 解码Base64图像
            image_data = base64.b64decode(result["images"][0])
            image = Image.open(io.BytesIO(image_data))
            image.save(output_path)
            
            return output_path
    
    return None
```

---

## 优势

### 1. 性能优势
- ✅ GPU加速，生成速度快
- ✅ 支持大批量生成
- ✅ 高质量模型

### 2. 成本优势
- ✅ 按需使用
- ✅ 无需本地GPU
- ✅ 灵活扩展

### 3. 功能优势
- ✅ 完整的Stable Diffusion功能
- ✅ 支持多种模型
- ✅ 丰富的参数配置

---

## API参数说明

### 基础参数

| 参数 | 类型 | 说明 | 默认值 |
|------|------|------|--------|
| `prompt` | string | 正面提示词 | 必填 |
| `negative_prompt` | string | 负面提示词 | "" |
| `steps` | int | 采样步数 | 20 |
| `cfg_scale` | float | CFG权重 | 7.0 |
| `width` | int | 图像宽度 | 512 |
| `height` | int | 图像高度 | 512 |
| `sampler_name` | string | 采样器名称 | "Euler a" |
| `batch_size` | int | 批次大小 | 1 |

### 高级参数

| 参数 | 类型 | 说明 |
|------|------|------|
| `seed` | int | 随机种子 |
| `restore_faces` | bool | 面部修复 |
| `tiling` | bool | 平铺模式 |
| `denoising_strength` | float | 去噪强度 |

---

## 采样器选项

推荐的采样器：

1. **DPM++ 2M Karras** - 质量好，速度快（推荐）
2. **Euler a** - 经典采样器
3. **DDIM** - 稳定可靠
4. **LMS** - 适合风景
5. **PLMS** - 快速生成

---

## 模型选择

### 通用模型
- **Stable Diffusion 1.5**
- **Stable Diffusion 2.1**
- **SDXL 1.0**

### 动漫风格
- **Anything V5**
- **CounterfeitV3**
- **AbyssOrangeMix**

### 写实风格
- **Realistic Vision**
- **Deliberate**
- **ChilloutMix**

---

## 性能优化

### 1. 批量生成
```python
payload = {
    "prompt": prompt,
    "batch_size": 4,  # 一次生成4张
    "n_iter": 1
}
```

### 2. 降低步数
```python
payload = {
    "steps": 20,  # 从30降到20，速度提升50%
}
```

### 3. 缓存提示词
```python
# 相似提示词可以复用部分计算
```

---

## 错误处理

### 常见错误

#### 1. 连接超时
```python
try:
    response = requests.post(url, json=payload, timeout=120)
except requests.exceptions.Timeout:
    # 重试或使用备用API
    pass
```

#### 2. 模型未加载
```
Error: Model not loaded
```
**解决**: 等待模型加载完成，或指定其他模型

#### 3. 内存不足
```
Error: CUDA out of memory
```
**解决**: 降低分辨率或批次大小

---

## 集成到项目

### 修改 `manga_generator.py`

```python
def _call_xiangong_gpu_api(self, prompt: str, output_path: str) -> Optional[str]:
    """调用仙宫云GPU API"""
    try:
        url = f"{self.api_endpoint}/sdapi/v1/txt2img"
        
        payload = {
            "prompt": prompt,
            "negative_prompt": "blurry, low quality, distorted, ugly, bad anatomy",
            "steps": 30,
            "cfg_scale": 7,
            "width": 512,
            "height": 512,
            "sampler_name": "DPM++ 2M Karras"
        }
        
        logger.info(f"调用仙宫云GPU API: {url}")
        
        response = requests.post(url, json=payload, timeout=120)
        
        if response.status_code == 200:
            result = response.json()
            
            if "images" in result and len(result["images"]) > 0:
                import base64
                from PIL import Image
                import io
                
                image_data = base64.b64decode(result["images"][0])
                image = Image.open(io.BytesIO(image_data))
                image.save(output_path)
                
                logger.info(f"仙宫云GPU生成图像成功: {output_path}")
                return output_path
        else:
            logger.error(f"仙宫云GPU API返回错误: {response.status_code}")
        
        return None
    
    except Exception as e:
        logger.error(f"调用仙宫云GPU API失败: {e}")
        return None
```

### 更新API优先级

```python
def _call_image_generation_api(self, prompt, task_id, panel_index):
    # 1. 优先使用仙宫云GPU（如果配置）
    if self.use_local_api and "x-gpu.com" in self.api_endpoint:
        result = self._call_xiangong_gpu_api(prompt, image_path)
        if result:
            return result
    
    # 2. OpenAI官方API
    if self.use_openai:
        result = self._call_openai_image_api(prompt, image_path)
        if result:
            return result
    
    # 3. 七牛云API
    if self.use_qiniu:
        result = self._call_qiniu_image_api(prompt, image_path)
        if result:
            return result
    
    # 4. 其他备用方案...
```

---

## 监控和日志

### 记录生成时间

```python
import time

start_time = time.time()
result = self._call_xiangong_gpu_api(prompt, output_path)
elapsed = time.time() - start_time

logger.info(f"图像生成耗时: {elapsed:.2f}秒")
```

### 统计成功率

```python
total_requests = 0
successful_requests = 0
failed_requests = 0

# 在每次调用后更新统计
```

---

## 安全建议

### 1. 使用HTTPS
确保所有API调用使用HTTPS加密传输

### 2. 认证配置
如果API需要认证，使用环境变量存储凭据：

```bash
SD_API_KEY=your-api-key
```

### 3. 速率限制
避免过于频繁的API调用：

```python
import time

# 每次调用间隔
time.sleep(0.5)
```

---

## 故障排查

### 检查清单

- [ ] 确认GPU资源URL可访问
- [ ] 测试API端点是否响应
- [ ] 检查网络连接
- [ ] 验证请求参数格式
- [ ] 查看详细错误日志
- [ ] 确认GPU资源状态

### 调试命令

```bash
# 检查API健康状态
curl https://rll0zk855dqvihlw-80.container.x-gpu.com/sdapi/v1/sd-models

# 查看可用采样器
curl https://rll0zk855dqvihlw-80.container.x-gpu.com/sdapi/v1/samplers

# 测试简单生成
curl -X POST https://rll0zk855dqvihlw-80.container.x-gpu.com/sdapi/v1/txt2img \
  -H "Content-Type: application/json" \
  -d '{"prompt":"test","steps":10,"width":256,"height":256}'
```

---

## 参考资源

- [Stable Diffusion WebUI API文档](https://github.com/AUTOMATIC1111/stable-diffusion-webui/wiki/API)
- [仙宫云官方文档](https://www.xiangongyun.com/docs)
- [Stable Diffusion参数指南](https://github.com/AUTOMATIC1111/stable-diffusion-webui/wiki)

---

**最后更新**: 2025-10-24  
**版本**: 1.0.0


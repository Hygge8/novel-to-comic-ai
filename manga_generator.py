"""
漫画生成模块
负责调用图像生成模型生成漫画分镜
"""

import os
import logging
import requests
import json
from typing import Dict, Optional
from pathlib import Path
import time

# 加载环境变量
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

logger = logging.getLogger(__name__)


class MangaGenerator:
    """漫画生成器"""
    
    def __init__(self):
        """初始化生成器"""
        # 七牛云API配置
        self.qiniu_base_url = os.getenv("OPENAI_BASE_URL", "https://openai.qiniu.com/v1")
        self.qiniu_api_key = os.getenv("OPENAI_API_KEY", "")
        self.image_model = os.getenv("IMAGE_MODEL", "gemini-2.5-flash-image")
        
        # 备用API配置
        self.api_endpoint = os.getenv("STABLE_DIFFUSION_API", "http://localhost:7860")
        self.use_local_api = os.getenv("USE_LOCAL_SD_API", "false").lower() == "true"
        self.api_key = os.getenv("STABILITY_API_KEY", "")
        
        logger.info(f"漫画生成器初始化: 七牛云API={self.qiniu_base_url}, 模型={self.image_model}")
    
    def generate_panel(
        self,
        prompt_data: Dict,
        task_id: str,
        panel_index: int,
        manga_style: str = "default"
    ) -> str:
        """
        生成单个漫画分镜
        
        Args:
            prompt_data: 分镜提示词数据
            task_id: 任务ID
            panel_index: 分镜索引
            manga_style: 漫画风格
        
        Returns:
            生成的图像路径
        """
        try:
            # 构建完整的提示词
            image_prompt = self._build_image_prompt(prompt_data, manga_style)
            
            logger.info(f"[{task_id}] 生成分镜 {panel_index}: {image_prompt[:100]}...")
            
            # 调用图像生成API
            image_path = self._call_image_generation_api(
                image_prompt,
                task_id,
                panel_index
            )
            
            if image_path and os.path.exists(image_path):
                logger.info(f"[{task_id}] 分镜 {panel_index} 生成成功")
                return image_path
            else:
                # 如果API调用失败，生成占位符图像
                logger.warning(f"[{task_id}] 分镜 {panel_index} 生成失败，使用占位符")
                return self._generate_placeholder(task_id, panel_index, image_prompt)
        
        except Exception as e:
            logger.error(f"[{task_id}] 分镜生成异常: {e}")
            return self._generate_placeholder(task_id, panel_index, "Error generating image")
    
    def _build_image_prompt(self, prompt_data: Dict, manga_style: str) -> str:
        """
        构建完整的图像生成提示词
        
        Args:
            prompt_data: 分镜提示词数据
            manga_style: 漫画风格
        
        Returns:
            完整的提示词
        """
        base_prompt = prompt_data.get("image_prompt", "manga scene")
        
        # 添加风格信息
        style_prompts = {
            "anime": "anime style, vibrant colors, expressive eyes, dynamic pose",
            "realistic": "realistic style, detailed, photorealistic, high quality",
            "sketch": "sketch style, black and white, pen drawing, artistic",
            "default": "manga style, clean lines, professional manga art"
        }
        
        style_suffix = style_prompts.get(manga_style, style_prompts["default"])
        
        # 添加构图信息
        composition = prompt_data.get("composition", "medium shot")
        
        # 组合提示词
        full_prompt = f"{base_prompt}, {composition}, {style_suffix}, high quality, detailed, professional"
        
        # 添加负面提示词
        negative_prompt = "blurry, low quality, distorted, ugly, bad anatomy, watermark"
        
        return full_prompt
    
    def _call_image_generation_api(
        self,
        prompt: str,
        task_id: str,
        panel_index: int
    ) -> Optional[str]:
        """
        调用图像生成API
        
        Args:
            prompt: 提示词
            task_id: 任务ID
            panel_index: 分镜索引
        
        Returns:
            生成的图像路径
        """
        try:
            # 创建输出目录
            output_dir = f"outputs/{task_id}"
            os.makedirs(output_dir, exist_ok=True)
            
            image_path = f"{output_dir}/panel_{panel_index:03d}.png"
            
            # 优先使用七牛云API
            if self.qiniu_api_key:
                result = self._call_qiniu_image_api(prompt, image_path)
                if result:
                    return result
                logger.warning("七牛云API调用失败，尝试备用API")
            
            # 备用：本地API
            if self.use_local_api:
                result = self._call_local_sd_api(prompt, image_path)
                if result:
                    return result
            
            # 备用：Stability AI官方API
            if self.api_key:
                result = self._call_stability_api(prompt, image_path)
                if result:
                    return result
            
            # 所有API都失败，使用模拟生成
            logger.warning("所有API都不可用，使用模拟生成")
            return self._generate_mock_image(image_path, prompt)
        
        except Exception as e:
            logger.error(f"API调用失败: {e}")
            return None
    
    def _call_qiniu_image_api(self, prompt: str, output_path: str) -> Optional[str]:
        """
        调用七牛云文生图API
        
        Args:
            prompt: 提示词
            output_path: 输出路径
        
        Returns:
            图像路径，失败返回None
        """
        try:
            import base64
            from PIL import Image
            import io
            
            url = f"{self.qiniu_base_url}/images/generations"
            
            headers = {
                "Content-Type": "application/json",
                "Authorization": f"Bearer {self.qiniu_api_key}"
            }
            
            # 构造请求体
            payload = {
                "model": self.image_model,
                "prompt": prompt,
                "n": 1,
                "size": "1024x1024"  # 使用标准尺寸
            }
            
            logger.info(f"调用七牛云文生图API: {url}")
            logger.debug(f"请求参数: model={self.image_model}, size=1024x1024")
            
            # 调用API
            response = requests.post(
                url,
                headers=headers,
                json=payload,
                timeout=120  # 图像生成可能需要较长时间
            )
            
            # 检查响应
            if response.status_code == 200:
                result = response.json()
                logger.debug(f"API响应: {json.dumps(result, ensure_ascii=False)[:200]}")
                
                # 提取Base64编码的图像数据
                if "data" in result and len(result["data"]) > 0:
                    b64_json = result["data"][0].get("b64_json")
                    
                    if b64_json:
                        # 解码Base64并保存图像
                        image_data = base64.b64decode(b64_json)
                        image = Image.open(io.BytesIO(image_data))
                        
                        # 调整到漫画需要的尺寸
                        image = image.resize((512, 512), Image.Resampling.LANCZOS)
                        image.save(output_path)
                        
                        logger.info(f"七牛云API生成图像成功: {output_path}")
                        
                        # 记录token使用情况
                        if "usage" in result:
                            usage = result["usage"]
                            logger.info(f"Token使用: 总计={usage.get('total_tokens')}, "
                                      f"输入={usage.get('input_tokens')}, "
                                      f"输出={usage.get('output_tokens')}")
                        
                        return output_path
                    else:
                        logger.error("响应中没有b64_json字段")
                else:
                    logger.error("响应中没有data字段")
            else:
                error_msg = response.text
                logger.error(f"七牛云API返回错误: {response.status_code} - {error_msg}")
            
            return None
        
        except requests.exceptions.Timeout:
            logger.error("七牛云API请求超时")
            return None
        except requests.exceptions.RequestException as e:
            logger.error(f"七牛云API网络请求失败: {e}")
            return None
        except Exception as e:
            logger.error(f"七牛云API调用异常: {e}")
            import traceback
            logger.error(traceback.format_exc())
            return None
    
    def _call_local_sd_api(self, prompt: str, output_path: str) -> Optional[str]:
        """
        调用本地Stable Diffusion API
        
        Args:
            prompt: 提示词
            output_path: 输出路径
        
        Returns:
            图像路径
        """
        try:
            # 检查本地API是否可用
            try:
                requests.get(f"{self.api_endpoint}/api/sd-models", timeout=2)
            except:
                logger.warning(f"本地API {self.api_endpoint} 不可用")
                return None
            
            # 构建请求
            payload = {
                "prompt": prompt,
                "negative_prompt": "blurry, low quality, distorted",
                "steps": 20,
                "cfg_scale": 7.5,
                "width": 512,
                "height": 512,
                "sampler_name": "DPM++ 2M Karras"
            }
            
            # 调用API
            response = requests.post(
                f"{self.api_endpoint}/sdapi/v1/txt2img",
                json=payload,
                timeout=120
            )
            
            if response.status_code == 200:
                result = response.json()
                
                # 保存图像
                if "images" in result and len(result["images"]) > 0:
                    import base64
                    from PIL import Image
                    import io
                    
                    image_data = base64.b64decode(result["images"][0])
                    image = Image.open(io.BytesIO(image_data))
                    image.save(output_path)
                    
                    logger.info(f"本地API生成图像: {output_path}")
                    return output_path
            
            logger.warning(f"本地API返回错误: {response.status_code}")
            return None
        
        except Exception as e:
            logger.error(f"本地API调用失败: {e}")
            return None
    
    def _call_stability_api(self, prompt: str, output_path: str) -> Optional[str]:
        """
        调用Stability AI兼容API生成图像
        
        Args:
            prompt: 提示词
            output_path: 输出路径
        
        Returns:
            图像路径
        """
        try:
            import base64
            
            # 使用配置的API端点
            url = self.api_endpoint
            
            headers = {
                "Content-Type": "application/json",
                "Authorization": f"Bearer {self.api_key}"
            }
            
            # 默认使用stable-diffusion-xl-1024-v1-0
            model = os.getenv("SD_MODEL", "stable-diffusion-xl-1024-v1-0")
            
            # 构造请求体
            payload = {
                "model": model,
                "prompt": prompt,
                "negative_prompt": "blurry, low quality, distorted, ugly, bad anatomy, watermark",
                "width": 512,
                "height": 512,
                "samples": 1,
                "steps": 30,
                "cfg_scale": 7.0
            }
            
            logger.info(f"调用Stability兼容API: {url}")
            response = requests.post(url, headers=headers, json=payload, timeout=120)
            response.raise_for_status()
            
            data = response.json()
            
            # 处理返回的图像数据
            # 支持多种返回格式
            base64_image = None
            
            # 格式1: data.result.images[0].base64
            if data.get("result") and data["result"].get("images"):
                base64_image = data["result"]["images"][0].get("base64")
            # 格式2: data.images[0]
            elif data.get("images") and len(data["images"]) > 0:
                base64_image = data["images"][0]
            # 格式3: data.artifacts[0].base64
            elif data.get("artifacts") and len(data["artifacts"]) > 0:
                base64_image = data["artifacts"][0].get("base64")
            
            if base64_image:
                # 将base64解码为图片并保存
                image_data = base64.b64decode(base64_image)
                with open(output_path, "wb") as f:
                    f.write(image_data)
                
                logger.info(f"Stability兼容API图像生成成功: {output_path}")
                return output_path
            else:
                logger.error(f"Stability兼容API返回数据结构异常: {data}")
                return None
            
        except requests.exceptions.RequestException as e:
            logger.error(f"调用Stability兼容API失败: {e}")
            return None
        except Exception as e:
            logger.error(f"Stability兼容API处理失败: {e}")
            return None
    
    def _generate_mock_image(self, output_path: str, prompt: str) -> str:
        """
        生成模拟图像（用于测试）
        
        Args:
            output_path: 输出路径
            prompt: 提示词
        
        Returns:
            图像路径
        """
        try:
            from PIL import Image, ImageDraw, ImageFont
            
            # 创建图像
            width, height = 512, 512
            image = Image.new('RGB', (width, height), color='white')
            draw = ImageDraw.Draw(image)
            
            # 绘制背景
            import random
            bg_color = (
                random.randint(200, 255),
                random.randint(200, 255),
                random.randint(200, 255)
            )
            draw.rectangle([0, 0, width, height], fill=bg_color)
            
            # 绘制简单的边框和文字
            draw.rectangle([10, 10, width-10, height-10], outline='black', width=2)
            
            # 添加提示词文本
            text = prompt[:50] + "..." if len(prompt) > 50 else prompt
            draw.text((20, 20), text, fill='black')
            
            # 保存图像
            image.save(output_path)
            logger.info(f"模拟图像生成: {output_path}")
            return output_path
        
        except Exception as e:
            logger.error(f"模拟图像生成失败: {e}")
            return None
    
    def _generate_placeholder(self, task_id: str, panel_index: int, prompt: str) -> str:
        """
        生成改进的占位符图像（带有简单的视觉元素）
        
        Args:
            task_id: 任务ID
            panel_index: 分镜索引
            prompt: 提示词
        
        Returns:
            图像路径
        """
        output_dir = f"outputs/{task_id}"
        os.makedirs(output_dir, exist_ok=True)
        
        image_path = f"{output_dir}/panel_{panel_index:03d}.png"
        
        try:
            from PIL import Image, ImageDraw, ImageFont
            import random
            
            # 创建图像
            width, height = 512, 512
            
            # 使用渐变背景而不是纯灰色
            image = Image.new('RGB', (width, height), color='white')
            draw = ImageDraw.Draw(image)
            
            # 绘制渐变背景
            for y in range(height):
                color_value = int(200 + (y / height) * 55)
                draw.line([(0, y), (width, y)], fill=(color_value, color_value, color_value))
            
            # 绘制边框
            draw.rectangle([10, 10, width-10, height-10], outline='black', width=3)
            
            # 绘制一些简单的装饰元素
            # 绘制一个简单的人物轮廓（圆形头部+身体）
            center_x = width // 2
            center_y = height // 2
            
            # 头部
            draw.ellipse([center_x-40, center_y-80, center_x+40, center_y], outline='darkgray', width=2)
            # 身体
            draw.line([center_x, center_y, center_x, center_y+80], fill='darkgray', width=3)
            # 手臂
            draw.line([center_x, center_y+20, center_x-40, center_y+60], fill='darkgray', width=2)
            draw.line([center_x, center_y+20, center_x+40, center_y+60], fill='darkgray', width=2)
            
            # 绘制文字
            draw.text((30, 30), f"Panel {panel_index}", fill='black')
            draw.text((30, 460), "(Image generation failed)", fill='gray')
            
            # 添加提示词的简短描述
            prompt_preview = prompt[:40] + "..." if len(prompt) > 40 else prompt
            draw.text((30, 480), prompt_preview, fill='darkgray')
            
            image.save(image_path)
            logger.info(f"改进的占位符图像已生成: {image_path}")
            return image_path
        
        except Exception as e:
            logger.error(f"占位符生成失败: {e}")
            # 如果连占位符都生成失败，创建一个简单的空白图像
            try:
                from PIL import Image
                Image.new('RGB', (512, 512), color='white').save(image_path)
            except:
                pass
            return image_path


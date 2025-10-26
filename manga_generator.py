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
        # OpenAI官方API配置
        self.openai_api_key = os.getenv("OPENAI_API_KEY", "")
        self.openai_base_url = os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1")
        
        # 七牛云API配置（兼容旧配置）
        self.qiniu_api_key = os.getenv("QINIU_API_KEY", "")
        self.qiniu_base_url = os.getenv("QINIU_BASE_URL", "https://openai.qiniu.com/v1")
        
        # 图像模型配置
        self.image_model = os.getenv("IMAGE_MODEL", "dall-e-3")
        
        # 备用API配置
        self.api_endpoint = os.getenv("STABLE_DIFFUSION_API", "http://localhost:7860")
        self.use_local_api = os.getenv("USE_LOCAL_SD_API", "false").lower() == "true"
        self.stability_api_key = os.getenv("STABILITY_API_KEY", "")
        
        # 判断使用哪个API
        self.use_qiniu = bool(self.qiniu_api_key)
        self.use_openai = bool(self.openai_api_key)
        
        if self.use_qiniu:
            logger.info(f"漫画生成器初始化: 使用七牛云API, 模型={self.image_model}")
        elif self.use_openai:
            logger.info(f"漫画生成器初始化: 使用OpenAI官方API, 模型={self.image_model}")
        else:
            logger.warning("未配置任何图像生成API密钥")
    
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
            "realistic": "realistic style, detailed textures, photorealistic",
            "sketch": "sketch style, black and white, hand-drawn lines",
            "default": "manga style, clean lines, professional comic art"
        }
        
        style_suffix = style_prompts.get(manga_style, style_prompts["default"])
        
        # 添加构图信息
        composition = "manga panel composition, clear focal point"
        
        # 组合提示词
        full_prompt = f"{base_prompt}, {composition}, {style_suffix}, high quality, detailed, professional"
        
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
            if self.use_qiniu:
                result = self._call_qiniu_image_api(prompt, image_path)
                if result:
                    return result
                logger.warning("七牛云API调用失败，尝试OpenAI官方API")
            
            # 备用：OpenAI官方API
            if self.use_openai:
                result = self._call_openai_image_api(prompt, image_path)
                if result:
                    return result
                logger.warning("OpenAI官方API调用失败，尝试其他备用API")
            
            # 备用：本地API
            if self.use_local_api:
                result = self._call_local_sd_api(prompt, image_path)
                if result:
                    return result
            
            # 备用：Stability AI官方API
            if self.stability_api_key:
                result = self._call_stability_api(prompt, image_path)
                if result:
                    return result
            
            # 所有API都失败，使用模拟生成
            logger.warning("所有API都不可用，使用模拟生成")
            return self._generate_mock_image(image_path, prompt)
        
        except Exception as e:
            logger.error(f"API调用失败: {e}")
            return None
    
    def _call_openai_image_api(self, prompt: str, output_path: str) -> Optional[str]:
        """
        调用OpenAI官方Images API (DALL-E)
        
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
            
            url = f"{self.openai_base_url}/images/generations"
            
            headers = {
                "Content-Type": "application/json",
                "Authorization": f"Bearer {self.openai_api_key}"
            }
            
            # 构造请求体
            # DALL-E 3 支持的尺寸: 1024x1024, 1792x1024, 1024x1792
            # DALL-E 2 支持的尺寸: 256x256, 512x512, 1024x1024
            payload = {
                "model": self.image_model,
                "prompt": prompt,
                "n": 1,
                "size": "1024x1024",
                "response_format": "b64_json"  # 返回Base64编码
            }
            
            # DALL-E 3 特有参数
            if "dall-e-3" in self.image_model.lower():
                payload["quality"] = "standard"  # standard 或 hd
                payload["style"] = "vivid"  # vivid 或 natural
            
            logger.info(f"调用OpenAI Images API: {url}")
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
                        
                        logger.info(f"OpenAI API生成图像成功: {output_path}")
                        
                        # 记录修订后的提示词（DALL-E 3会自动优化提示词）
                        if "revised_prompt" in result["data"][0]:
                            revised = result["data"][0]["revised_prompt"]
                            logger.debug(f"修订后的提示词: {revised[:100]}...")
                        
                        return output_path
                    else:
                        logger.error("响应中没有b64_json字段")
                else:
                    logger.error("响应中没有data字段")
            else:
                error_msg = response.text
                logger.error(f"OpenAI API返回错误: {response.status_code} - {error_msg}")
            
            return None
        
        except requests.exceptions.Timeout:
            logger.error("OpenAI API请求超时")
            return None
        except Exception as e:
            logger.error(f"调用OpenAI API失败: {e}")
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
                "size": "1024x1024",
                "response_format": "b64_json"
            }
            
            logger.info(f"调用七牛云文生图API: {url}")
            logger.debug(f"请求参数: model={self.image_model}, size=1024x1024")
            
            # 调用API
            response = requests.post(
                url,
                headers=headers,
                json=payload,
                timeout=120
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
        except Exception as e:
            logger.error(f"调用七牛云API失败: {e}")
            return None
    
    def _call_local_sd_api(self, prompt: str, output_path: str) -> Optional[str]:
        """
        调用本地Stable Diffusion API
        
        Args:
            prompt: 提示词
            output_path: 输出路径
        
        Returns:
            图像路径，失败返回None
        """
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
            
            logger.info(f"调用本地SD API: {url}")
            
            response = requests.post(url, json=payload, timeout=60)
            
            if response.status_code == 200:
                result = response.json()
                
                if "images" in result and len(result["images"]) > 0:
                    import base64
                    from PIL import Image
                    import io
                    
                    image_data = base64.b64decode(result["images"][0])
                    image = Image.open(io.BytesIO(image_data))
                    image.save(output_path)
                    
                    logger.info(f"本地SD API生成图像成功: {output_path}")
                    return output_path
            else:
                logger.error(f"本地SD API返回错误: {response.status_code}")
            
            return None
        
        except Exception as e:
            logger.error(f"调用本地SD API失败: {e}")
            return None
    
    def _call_stability_api(self, prompt: str, output_path: str) -> Optional[str]:
        """
        调用Stability AI官方API
        
        Args:
            prompt: 提示词
            output_path: 输出路径
        
        Returns:
            图像路径，失败返回None
        """
        try:
            url = "https://api.stability.ai/v1/generation/stable-diffusion-xl-1024-v1-0/text-to-image"
            
            headers = {
                "Content-Type": "application/json",
                "Authorization": f"Bearer {self.stability_api_key}"
            }
            
            payload = {
                "text_prompts": [
                    {
                        "text": prompt,
                        "weight": 1
                    },
                    {
                        "text": "blurry, low quality, distorted",
                        "weight": -1
                    }
                ],
                "cfg_scale": 7,
                "height": 512,
                "width": 512,
                "samples": 1,
                "steps": 30
            }
            
            logger.info(f"调用Stability AI API: {url}")
            
            response = requests.post(url, headers=headers, json=payload, timeout=60)
            
            if response.status_code == 200:
                result = response.json()
                
                if "artifacts" in result and len(result["artifacts"]) > 0:
                    import base64
                    from PIL import Image
                    import io
                    
                    image_data = base64.b64decode(result["artifacts"][0]["base64"])
                    image = Image.open(io.BytesIO(image_data))
                    image.save(output_path)
                    
                    logger.info(f"Stability AI API生成图像成功: {output_path}")
                    return output_path
            else:
                logger.error(f"Stability AI API返回错误: {response.status_code}")
            
            return None
        
        except Exception as e:
            logger.error(f"调用Stability AI API失败: {e}")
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
            
            # 创建一个简单的占位符图像
            image = Image.new('RGB', (512, 512), color=(240, 240, 240))
            draw = ImageDraw.Draw(image)
            
            # 绘制边框
            draw.rectangle([10, 10, 502, 502], outline=(200, 200, 200), width=2)
            
            # 添加文字
            try:
                font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 20)
            except:
                font = ImageFont.load_default()
            
            text = "Mock Image\n(API not available)"
            bbox = draw.textbbox((0, 0), text, font=font)
            text_width = bbox[2] - bbox[0]
            text_height = bbox[3] - bbox[1]
            
            position = ((512 - text_width) // 2, (512 - text_height) // 2)
            draw.text(position, text, fill=(100, 100, 100), font=font)
            
            # 保存图像
            image.save(output_path)
            logger.info(f"生成模拟图像: {output_path}")
            
            return output_path
        
        except Exception as e:
            logger.error(f"生成模拟图像失败: {e}")
            return output_path
    
    def _generate_placeholder(self, task_id: str, panel_index: int, prompt: str) -> str:
        """
        生成占位符图像
        
        Args:
            task_id: 任务ID
            panel_index: 分镜索引
            prompt: 提示词
        
        Returns:
            占位符图像路径
        """
        try:
            from PIL import Image, ImageDraw, ImageFont
            import textwrap
            
            output_dir = f"outputs/{task_id}"
            os.makedirs(output_dir, exist_ok=True)
            output_path = f"{output_dir}/panel_{panel_index:03d}.png"
            
            # 创建占位符图像
            image = Image.new('RGB', (512, 512), color=(245, 245, 250))
            draw = ImageDraw.Draw(image)
            
            # 绘制渐变背景
            for y in range(512):
                color_value = int(245 - (y / 512) * 30)
                draw.line([(0, y), (512, y)], fill=(color_value, color_value, color_value + 5))
            
            # 绘制装饰性边框
            draw.rectangle([20, 20, 492, 492], outline=(150, 150, 200), width=3)
            draw.rectangle([25, 25, 487, 487], outline=(180, 180, 220), width=1)
            
            # 添加图标
            icon_center = (256, 180)
            icon_radius = 40
            draw.ellipse([icon_center[0] - icon_radius, icon_center[1] - icon_radius,
                         icon_center[0] + icon_radius, icon_center[1] + icon_radius],
                        fill=(200, 200, 230), outline=(150, 150, 200), width=2)
            
            # 绘制图像图标
            draw.line([icon_center[0] - 20, icon_center[1] + 10,
                      icon_center[0] - 10, icon_center[1],
                      icon_center[0], icon_center[1] + 10,
                      icon_center[0] + 10, icon_center[1] - 10,
                      icon_center[0] + 20, icon_center[1] + 10],
                     fill=(100, 100, 150), width=3)
            
            # 添加文字
            try:
                title_font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 24)
                text_font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 14)
            except:
                title_font = ImageFont.load_default()
                text_font = ImageFont.load_default()
            
            # 标题
            title = f"Panel #{panel_index + 1}"
            bbox = draw.textbbox((0, 0), title, font=title_font)
            title_width = bbox[2] - bbox[0]
            draw.text(((512 - title_width) // 2, 250), title, fill=(80, 80, 120), font=title_font)
            
            # 提示词（换行显示）
            wrapped_prompt = textwrap.fill(prompt[:100], width=40)
            draw.text((50, 300), wrapped_prompt, fill=(120, 120, 150), font=text_font)
            
            # 底部说明
            note = "Image generation unavailable"
            bbox = draw.textbbox((0, 0), note, font=text_font)
            note_width = bbox[2] - bbox[0]
            draw.text(((512 - note_width) // 2, 450), note, fill=(150, 150, 180), font=text_font)
            
            # 保存图像
            image.save(output_path)
            logger.info(f"生成占位符图像: {output_path}")
            
            return output_path
        
        except Exception as e:
            logger.error(f"生成占位符图像失败: {e}")
            # 如果占位符生成也失败，返回一个简单的图像
            return self._generate_mock_image(output_path, prompt)


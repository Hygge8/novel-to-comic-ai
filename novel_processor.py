"""
小说处理模块
负责文本提取、情节分析、分镜描述生成等
"""

import os
import json
import logging
from typing import List, Dict, Optional
import re
from pathlib import Path

# 加载环境变量
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

try:
    from openai import OpenAI
except ImportError:
    OpenAI = None

try:
    import PyPDF2
except ImportError:
    PyPDF2 = None

try:
    from docx import Document
except ImportError:
    Document = None

logger = logging.getLogger(__name__)


class NovelProcessor:
    """小说处理器"""
    
    def __init__(self):
        """初始化处理器"""
        self.client = None
        # 支持的模型列表（按优先级）
        self.supported_models = [
            "gpt-4o-mini",
            "gpt-3.5-turbo",
            "gpt-4o",
            "gpt-4-turbo",
            "claude-3-haiku-20240307"
        ]
        # 从环境变量获取模型，或使用默认模型
        self.model = os.getenv("LLM_MODEL", "gpt-4o-mini")
        
        # 尝试初始化OpenAI客户端
        try:
            if OpenAI:
                # OpenAI客户端会自动从环境变量读取OPENAI_API_KEY和OPENAI_BASE_URL
                self.client = OpenAI()
                logger.info("OpenAI客户端初始化成功")
            else:
                logger.warning("OpenAI库未安装")
        except Exception as e:
            logger.warning(f"OpenAI客户端初始化失败: {e}")
    
    def extract_text(self, file_path: str) -> str:
        """
        从文件中提取文本
        
        Args:
            file_path: 文件路径
        
        Returns:
            提取的文本内容
        """
        file_ext = Path(file_path).suffix.lower()
        
        try:
            if file_ext == ".txt":
                with open(file_path, "r", encoding="utf-8") as f:
                    return f.read()
            
            elif file_ext == ".pdf" and PyPDF2:
                text = ""
                with open(file_path, "rb") as f:
                    pdf_reader = PyPDF2.PdfReader(f)
                    for page in pdf_reader.pages:
                        text += page.extract_text()
                return text
            
            elif file_ext == ".docx" and Document:
                doc = Document(file_path)
                text = "\n".join([para.text for para in doc.paragraphs])
                return text
            
            else:
                # 默认作为文本文件处理
                with open(file_path, "r", encoding="utf-8") as f:
                    return f.read()
        
        except Exception as e:
            logger.error(f"文本提取失败: {e}")
            raise
    
    def extract_plot(self, novel_text: str, num_panels: Optional[int] = None) -> Dict:
        """
        从小说文本中提取情节信息
        
        Args:
            novel_text: 小说文本
            num_panels: 目标分镜数量
        
        Returns:
            情节数据字典
        """
        if not self.client:
            logger.warning("OpenAI客户端未初始化，使用默认情节数据")
            return self._get_default_plot_data(novel_text, num_panels)
        
        try:
            # 确定分镜数量
            if num_panels is None:
                # 根据文本长度自动判断
                num_panels = max(5, min(20, len(novel_text) // 1000))
            
            # 调用LLM提取情节
            prompt = f"""请分析以下小说文本，并提取{num_panels}个关键情节点。
            
小说文本：
{novel_text[:3000]}...

请以JSON格式返回，包含以下字段：
{{
    "title": "故事标题",
    "characters": ["主要人物列表"],
    "settings": ["主要场景列表"],
    "key_events": [
        {{
            "index": 1,
            "title": "事件标题",
            "description": "详细描述",
            "characters_involved": ["人物"],
            "setting": "场景",
            "emotion": "情感基调",
            "action": "主要动作"
        }}
    ]
}}"""
            
            response = self.client.chat.completions.create(
                model=self.model,
                max_tokens=2000,
                messages=[
                    {
                        "role": "user",
                        "content": prompt
                    }
                ]
            )
            
            # 解析响应
            response_text = response.choices[0].message.content
            
            # 尝试提取JSON
            json_match = re.search(r'\{.*\}', response_text, re.DOTALL)
            if json_match:
                plot_data = json.loads(json_match.group())
                logger.info(f"成功提取{len(plot_data.get('key_events', []))}个关键情节")
                return plot_data
            else:
                logger.warning("无法从LLM响应中提取JSON，使用默认数据")
                return self._get_default_plot_data(novel_text, num_panels)
        
        except Exception as e:
            logger.error(f"情节提取失败: {e}")
            return self._get_default_plot_data(novel_text, num_panels)
    
    def generate_panel_prompts(self, plot_data: Dict, manga_style: str = "default") -> List[Dict]:
        """
        根据情节数据生成分镜提示词
        
        Args:
            plot_data: 情节数据
            manga_style: 漫画风格
        
        Returns:
            分镜提示词列表
        """
        if not self.client:
            logger.warning("OpenAI客户端未初始化，使用默认提示词")
            return self._get_default_prompts(plot_data, manga_style)
        
        try:
            panel_prompts = []
            
            for event in plot_data.get("key_events", []):
                prompt = self._generate_single_panel_prompt(event, manga_style)
                panel_prompts.append(prompt)
            
            logger.info(f"生成{len(panel_prompts)}个分镜提示词")
            return panel_prompts
        
        except Exception as e:
            logger.error(f"分镜提示词生成失败: {e}")
            return self._get_default_prompts(plot_data, manga_style)
    
    def _generate_single_panel_prompt(self, event: Dict, manga_style: str) -> Dict:
        """
        生成单个分镜的提示词
        
        Args:
            event: 事件数据
            manga_style: 漫画风格
        
        Returns:
            分镜提示词字典
        """
        if not self.client:
            return self._get_default_single_prompt(event, manga_style)
        
        try:
            prompt_text = f"""根据以下事件，生成一个漫画分镜的详细描述。

事件：{event.get('title')}
描述：{event.get('description')}
人物：{', '.join(event.get('characters_involved', []))}
场景：{event.get('setting')}
情感基调：{event.get('emotion')}
主要动作：{event.get('action')}

漫画风格：{manga_style}

请以JSON格式返回，包含以下字段：
{{
    "image_prompt": "用于图像生成的详细提示词",
    "composition": "构图描述（如：特写、远景、俯视等）",
    "characters": ["人物及其状态描述"],
    "background": "背景描述",
    "mood": "画面氛围",
    "dialogue": "对话文本（如果有）",
    "narration": "旁白文本（如果有）"
}}"""
            
            response = self.client.chat.completions.create(
                model=self.model,
                max_tokens=1000,
                messages=[
                    {
                        "role": "user",
                        "content": prompt_text
                    }
                ]
            )
            
            response_text = response.choices[0].message.content
            json_match = re.search(r'\{.*\}', response_text, re.DOTALL)
            
            if json_match:
                return json.loads(json_match.group())
            else:
                return self._get_default_single_prompt(event, manga_style)
        
        except Exception as e:
            logger.error(f"单个分镜提示词生成失败: {e}")
            return self._get_default_single_prompt(event, manga_style)
    
    def _get_default_plot_data(self, novel_text: str, num_panels: Optional[int]) -> Dict:
        """
        获取默认的情节数据（当LLM不可用时）
        """
        if num_panels is None:
            num_panels = max(5, min(10, len(novel_text) // 1000))
        
        # 简单的文本分段
        sentences = novel_text.split('。')
        events_per_panel = max(1, len(sentences) // num_panels)
        
        key_events = []
        for i in range(num_panels):
            start_idx = i * events_per_panel
            end_idx = min((i + 1) * events_per_panel, len(sentences))
            event_text = '。'.join(sentences[start_idx:end_idx])
            
            key_events.append({
                "index": i + 1,
                "title": f"场景 {i + 1}",
                "description": event_text[:200],
                "characters_involved": ["主人公"],
                "setting": "场景",
                "emotion": "中立",
                "action": "进行中"
            })
        
        return {
            "title": "小说改编漫画",
            "characters": ["主人公"],
            "settings": ["场景"],
            "key_events": key_events
        }
    
    def _get_default_prompts(self, plot_data: Dict, manga_style: str) -> List[Dict]:
        """
        获取默认的分镜提示词（当LLM不可用时）
        """
        prompts = []
        
        for event in plot_data.get("key_events", []):
            prompts.append(self._get_default_single_prompt(event, manga_style))
        
        return prompts
    
    def _get_default_single_prompt(self, event: Dict, manga_style: str) -> Dict:
        """
        获取默认的单个分镜提示词（改进版）
        """
        style_mapping = {
            "anime": "anime style, vibrant colors, expressive characters, dynamic composition",
            "realistic": "realistic style, detailed, photorealistic, cinematic lighting",
            "sketch": "sketch style, black and white, pen drawing, artistic linework",
            "default": "manga style, clean lines, professional comic art, dramatic scene"
        }
        
        style_desc = style_mapping.get(manga_style, style_mapping["default"])
        
        # 提取描述文本
        description = event.get('description', '')
        
        # 尝试提取关键信息
        characters = event.get('characters_involved', [])
        setting = event.get('setting', '')
        action = event.get('action', '')
        emotion = event.get('emotion', 'neutral')
        
        # 构建更好的提示词
        prompt_parts = []
        
        # 添加人物
        if characters:
            char_desc = ", ".join(characters)
            prompt_parts.append(f"{char_desc}")
        
        # 添加动作
        if action and action != '进行中':
            prompt_parts.append(action)
        
        # 添加场景
        if setting and setting != '场景':
            prompt_parts.append(f"in {setting}")
        
        # 添加情绪
        if emotion and emotion != '中立':
            prompt_parts.append(f"{emotion} atmosphere")
        
        # 组合提示词
        if prompt_parts:
            base_prompt = ", ".join(prompt_parts)
        else:
            # 如果没有提取到信息，使用描述的前50个字
            base_prompt = description[:50] if description else "manga scene"
        
        image_prompt = f"{base_prompt}, {style_desc}, high quality, detailed"
        
        # 分离对话和叙述
        dialogue = ""
        narration = description[:100] if description else ""
        
        # 尝试从描述中提取对话（引号内的内容）
        import re
        dialogue_matches = re.findall(r'[“”"‘’\'](.*?)[“”"‘’\']', description)
        if dialogue_matches:
            dialogue = dialogue_matches[0][:60]  # 取第一句对话
            # 从叙述中移除对话
            narration = re.sub(r'[“”"‘’\'](.*?)[“”"‘’\']', '', description)[:100]
        
        return {
            "image_prompt": image_prompt,
            "composition": "medium shot",
            "characters": characters if characters else ["character"],
            "background": setting if setting else "background",
            "mood": emotion if emotion else "neutral",
            "dialogue": dialogue,
            "narration": narration.strip()
        }


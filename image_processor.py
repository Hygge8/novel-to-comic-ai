"""
图像处理模块
负责图像后处理、文字排版、PDF生成等
"""

import os
import logging
from typing import List, Dict, Optional
from pathlib import Path

# 加载环境变量
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

try:
    from PIL import Image, ImageDraw, ImageFont, ImageFilter
except ImportError:
    Image = None

try:
    from reportlab.lib.pagesizes import A4, letter
    from reportlab.lib.units import inch
    from reportlab.platypus import SimpleDocTemplate, Image as RLImage, Spacer, PageBreak
    from reportlab.lib.styles import getSampleStyleSheet
except ImportError:
    SimpleDocTemplate = None

logger = logging.getLogger(__name__)


class ImageProcessor:
    """图像处理器"""
    
    def __init__(self):
        """初始化处理器"""
        self.font_path = self._find_font()
        logger.info(f"图像处理器初始化: 字体路径={self.font_path}")
    
    def _find_font(self) -> Optional[str]:
        """
        查找系统中可用的字体（优先查找中文字体）
        
        Returns:
            字体路径
        """
        # Linux系统中文字体路径（优先级高）
        linux_cjk_fonts = [
            "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
            "/usr/share/fonts/truetype/noto/NotoSansCJK-Regular.ttf",
            "/usr/share/fonts/truetype/noto/NotoSansSC-Regular.otf",
            "/usr/share/fonts/truetype/wqy/wqy-microhei.ttc",
            "/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc",
            "/usr/share/fonts/truetype/arphic/uming.ttc",
            "/usr/share/fonts/truetype/droid/DroidSansFallbackFull.ttf",
        ]
        
        # macOS系统中文字体路径（优先级高）
        macos_cjk_fonts = [
            "/System/Library/Fonts/PingFang.ttc",
            "/System/Library/Fonts/STHeiti Medium.ttc",
            "/System/Library/Fonts/STHeiti Light.ttc",
            "/Library/Fonts/SimHei.ttf",
            "/Library/Fonts/Arial Unicode.ttf",
            "/System/Library/Fonts/Hiragino Sans GB.ttc",
        ]
        
        # Windows系统中文字体路径（优先级高）
        windows_cjk_fonts = [
            "C:\\Windows\\Fonts\\simhei.ttf",
            "C:\\Windows\\Fonts\\msyh.ttc",
            "C:\\Windows\\Fonts\\simsun.ttc",
            "C:\\Windows\\Fonts\\simkai.ttf",
        ]
        
        # 英文字体作为备选（优先级低）
        fallback_fonts = [
            "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
            "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
            "/usr/share/fonts/truetype/liberation2/LiberationSans-Regular.ttf",
            "/System/Library/Fonts/Helvetica.ttc",
            "C:\\Windows\\Fonts\\arial.ttf",
        ]
        
        # 按优先级查找
        all_font_paths = linux_cjk_fonts + macos_cjk_fonts + windows_cjk_fonts + fallback_fonts
        
        for path in all_font_paths:
            if os.path.exists(path):
                logger.info(f"找到字体: {path}")
                return path
        
        logger.warning("未找到合适的字体，将使用PIL默认字体")
        return None
    
    def add_text_to_panel(
        self,
        image_path: str,
        dialogue: str = "",
        narration: str = ""
    ) -> str:
        """
        向漫画分镜添加文字
        
        Args:
            image_path: 原始图像路径
            dialogue: 对话文本
            narration: 旁白文本
        
        Returns:
            处理后的图像路径
        """
        if not Image:
            logger.warning("PIL未安装，跳过文字处理")
            return image_path
        
        try:
            # 打开原始图像
            image = Image.open(image_path)
            
            # 如果没有文字，直接返回
            if not dialogue and not narration:
                return image_path
            
            # 创建副本用于绘制
            image_with_text = image.copy()
            draw = ImageDraw.Draw(image_with_text)
            
            # 获取字体
            font = self._get_font(size=20)
            
            # 添加旁白框
            if narration:
                self._draw_narration_box(draw, image_with_text, narration, font)
            
            # 添加对话框
            if dialogue:
                self._draw_dialogue_box(draw, image_with_text, dialogue, font)
            
            # 保存处理后的图像
            output_path = image_path.replace(".png", "_with_text.png")
            image_with_text.save(output_path)
            
            logger.info(f"文字处理完成: {output_path}")
            return output_path
        
        except Exception as e:
            logger.error(f"文字处理失败: {e}")
            return image_path
    
    def _get_font(self, size: int = 20):
        """
        获取指定大小的字体
        
        Args:
            size: 字体大小
        
        Returns:
            字体对象
        """
        if not Image:
            return None
        
        try:
            if self.font_path:
                return ImageFont.truetype(self.font_path, size)
        except Exception as e:
            logger.warning(f"加载字体失败: {e}")
        
        # 使用默认字体（PIL 10.0.0+支持size参数）
        try:
            # 尝试使用新的load_default方法
            return ImageFont.load_default(size=size)
        except TypeError:
            # 旧版本不支持size参数
            try:
                return ImageFont.load_default()
            except:
                logger.warning("无法加载默认字体")
                return None
    
    def _draw_narration_box(
        self,
        draw: ImageDraw.ImageDraw,
        image: Image.Image,
        text: str,
        font
    ):
        """
        绘制旁白框
        
        Args:
            draw: 绘图对象
            image: 图像对象
            text: 文本内容
            font: 字体对象
        """
        try:
            width, height = image.size
            
            # 旁白框位置（顶部）
            box_height = 60
            box_y = 10
            
            # 绘制背景框
            draw.rectangle(
                [10, box_y, width - 10, box_y + box_height],
                fill=(0, 0, 0, 200),
                outline=(255, 255, 255),
                width=2
            )
            
            # 绘制文本
            text_y = box_y + 10
            draw.text((20, text_y), text[:50], fill=(255, 255, 255), font=font)
        
        except Exception as e:
            logger.error(f"旁白框绘制失败: {e}")
    
    def _draw_dialogue_box(
        self,
        draw: ImageDraw.ImageDraw,
        image: Image.Image,
        text: str,
        font
    ):
        """
        绘制对话框
        
        Args:
            draw: 绘图对象
            image: 图像对象
            text: 文本内容
            font: 字体对象
        """
        try:
            width, height = image.size
            
            # 对话框位置（底部）
            box_height = 80
            box_y = height - box_height - 10
            
            # 绘制背景框
            draw.rectangle(
                [10, box_y, width - 10, height - 10],
                fill=(255, 255, 255),
                outline=(0, 0, 0),
                width=2
            )
            
            # 绘制文本
            text_y = box_y + 10
            draw.text((20, text_y), text[:60], fill=(0, 0, 0), font=font)
        
        except Exception as e:
            logger.error(f"对话框绘制失败: {e}")
    
    def create_manga_pdf(
        self,
        panels: List[Dict],
        output_dir: str
    ) -> str:
        """
        将漫画分镜组合成PDF
        
        Args:
            panels: 分镜列表，每个包含processed_image路径
            output_dir: 输出目录
        
        Returns:
            PDF文件路径
        """
        if not SimpleDocTemplate:
            logger.warning("reportlab未安装，使用图像拼接方式")
            return self._create_manga_image_grid(panels, output_dir)
        
        try:
            pdf_path = os.path.join(output_dir, "manga.pdf")
            
            # 创建PDF文档
            doc = SimpleDocTemplate(pdf_path, pagesize=A4)
            story = []
            
            # 添加每个分镜
            for panel in panels:
                image_path = panel.get("processed_image") or panel.get("image_path")
                
                if os.path.exists(image_path):
                    # 根据图像实际尺寸计算缩放比例，保持宽高比
                    try:
                        from PIL import Image as PILImage
                        pil_img = PILImage.open(image_path)
                        img_width, img_height = pil_img.size
                        aspect_ratio = img_width / img_height
                        
                        # 设置最大宽度
                        max_width = 6*inch
                        max_height = 6*inch
                        
                        if aspect_ratio > 1:
                            # 横图
                            width = max_width
                            height = width / aspect_ratio
                        else:
                            # 竖图或方图
                            height = max_height
                            width = height * aspect_ratio
                        
                        img = RLImage(image_path, width=width, height=height)
                    except:
                        # 如果无法获取尺寸，使用默认值
                        img = RLImage(image_path, width=6*inch, height=6*inch)
                    
                    story.append(img)
                    story.append(Spacer(1, 0.3*inch))
            
            # 构建PDF
            doc.build(story)
            logger.info(f"PDF生成成功: {pdf_path}")
            return pdf_path
        
        except Exception as e:
            logger.error(f"PDF生成失败: {e}")
            return self._create_manga_image_grid(panels, output_dir)
    
    def _create_manga_image_grid(
        self,
        panels: List[Dict],
        output_dir: str
    ) -> str:
        """
        使用图像拼接创建漫画网格
        
        Args:
            panels: 分镜列表
            output_dir: 输出目录
        
        Returns:
            输出图像路径
        """
        if not Image:
            logger.error("PIL未安装，无法创建图像网格")
            return ""
        
        try:
            # 每行显示2个分镜
            cols = 2
            rows = (len(panels) + cols - 1) // cols
            
            # 计算总大小
            panel_width, panel_height = 512, 512
            total_width = panel_width * cols + 20  # 留边距
            total_height = panel_height * rows + 20
            
            # 创建新图像
            manga_image = Image.new('RGB', (total_width, total_height), color='white')
            
            # 粘贴每个分镜
            for idx, panel in enumerate(panels):
                image_path = panel.get("processed_image") or panel.get("image_path")
                
                if os.path.exists(image_path):
                    panel_img = Image.open(image_path)
                    
                    # 计算位置
                    row = idx // cols
                    col = idx % cols
                    x = col * panel_width + 10
                    y = row * panel_height + 10
                    
                    # 调整大小
                    panel_img = panel_img.resize((panel_width, panel_height))
                    
                    # 粘贴
                    manga_image.paste(panel_img, (x, y))
            
            # 保存
            output_path = os.path.join(output_dir, "manga_grid.png")
            manga_image.save(output_path)
            
            logger.info(f"漫画网格生成成功: {output_path}")
            return output_path
        
        except Exception as e:
            logger.error(f"漫画网格生成失败: {e}")
            return ""
    
    def resize_image(
        self,
        image_path: str,
        width: int = 512,
        height: int = 512
    ) -> str:
        """
        调整图像大小
        
        Args:
            image_path: 原始图像路径
            width: 目标宽度
            height: 目标高度
        
        Returns:
            调整后的图像路径
        """
        if not Image:
            logger.warning("PIL未安装，跳过图像调整")
            return image_path
        
        try:
            image = Image.open(image_path)
            resized = image.resize((width, height), Image.Resampling.LANCZOS)
            
            output_path = image_path.replace(".png", "_resized.png")
            resized.save(output_path)
            
            return output_path
        
        except Exception as e:
            logger.error(f"图像调整失败: {e}")
            return image_path
    
    def apply_manga_filter(self, image_path: str) -> str:
        """
        应用漫画风格滤镜
        
        Args:
            image_path: 原始图像路径
        
        Returns:
            处理后的图像路径
        """
        if not Image:
            logger.warning("PIL未安装，跳过滤镜处理")
            return image_path
        
        try:
            image = Image.open(image_path)
            
            # 应用一些基础滤镜
            # 增强对比度
            from PIL import ImageEnhance
            
            enhancer = ImageEnhance.Contrast(image)
            image = enhancer.enhance(1.5)
            
            # 增强饱和度
            enhancer = ImageEnhance.Color(image)
            image = enhancer.enhance(1.2)
            
            output_path = image_path.replace(".png", "_filtered.png")
            image.save(output_path)
            
            return output_path
        
        except Exception as e:
            logger.error(f"滤镜处理失败: {e}")
            return image_path


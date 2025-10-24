#!/usr/bin/env python3
"""
七牛云文生图API测试脚本
"""

import os
import sys
import logging
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

logger = logging.getLogger(__name__)

def test_manga_generator():
    """测试漫画生成器的七牛云API集成"""
    
    logger.info("=" * 60)
    logger.info("七牛云文生图API集成测试")
    logger.info("=" * 60)
    
    # 检查环境变量
    api_key = os.getenv("OPENAI_API_KEY")
    base_url = os.getenv("OPENAI_BASE_URL", "https://openai.qiniu.com/v1")
    image_model = os.getenv("IMAGE_MODEL", "gemini-2.5-flash-image")
    
    logger.info(f"API端点: {base_url}")
    logger.info(f"图像模型: {image_model}")
    logger.info(f"API密钥: {'已配置' if api_key else '未配置'}")
    
    if not api_key:
        logger.error("❌ 未配置OPENAI_API_KEY，请在.env文件中配置")
        logger.info("提示: 复制.env.example为.env并填写API密钥")
        return False
    
    # 导入漫画生成器
    try:
        from manga_generator import MangaGenerator
        logger.info("✓ 成功导入MangaGenerator")
    except Exception as e:
        logger.error(f"❌ 导入MangaGenerator失败: {e}")
        return False
    
    # 初始化生成器
    try:
        generator = MangaGenerator()
        logger.info("✓ 成功初始化MangaGenerator")
    except Exception as e:
        logger.error(f"❌ 初始化MangaGenerator失败: {e}")
        return False
    
    # 测试提示词
    test_prompt = "一只可爱的橘猫坐在窗台上看着夕阳，动漫风格，高清画质"
    logger.info(f"\n测试提示词: {test_prompt}")
    
    # 创建测试输出目录
    test_output_dir = "outputs/test_qiniu_api"
    os.makedirs(test_output_dir, exist_ok=True)
    test_output_path = f"{test_output_dir}/test_image.png"
    
    # 调用API
    logger.info("\n开始调用七牛云API...")
    try:
        result = generator._call_qiniu_image_api(test_prompt, test_output_path)
        
        if result and os.path.exists(result):
            logger.info(f"✅ API调用成功！")
            logger.info(f"图像已保存到: {result}")
            
            # 检查图像文件
            file_size = os.path.getsize(result)
            logger.info(f"图像文件大小: {file_size / 1024:.2f} KB")
            
            return True
        else:
            logger.error("❌ API调用失败，未生成图像")
            return False
            
    except Exception as e:
        logger.error(f"❌ API调用异常: {e}")
        import traceback
        logger.error(traceback.format_exc())
        return False

def test_complete_workflow():
    """测试完整的漫画生成流程"""
    
    logger.info("\n" + "=" * 60)
    logger.info("完整流程测试")
    logger.info("=" * 60)
    
    try:
        from manga_generator import MangaGenerator
        
        generator = MangaGenerator()
        
        # 模拟分镜提示词数据
        prompt_data = {
            "image_prompt": "一个年轻人站在高中校门口，回忆往事，温暖的阳光，怀旧氛围",
            "composition": "medium shot",
            "characters": ["年轻人"],
            "background": "高中校门",
            "mood": "怀旧",
            "dialogue": "",
            "narration": "这就是我高中三年的回忆啊"
        }
        
        logger.info("测试分镜提示词:")
        for key, value in prompt_data.items():
            logger.info(f"  {key}: {value}")
        
        # 生成分镜
        logger.info("\n开始生成分镜...")
        result = generator.generate_panel(
            prompt_data=prompt_data,
            task_id="test_workflow",
            panel_index=0,
            manga_style="anime"
        )
        
        if result and os.path.exists(result):
            logger.info(f"✅ 分镜生成成功！")
            logger.info(f"图像路径: {result}")
            return True
        else:
            logger.error("❌ 分镜生成失败")
            return False
            
    except Exception as e:
        logger.error(f"❌ 流程测试失败: {e}")
        import traceback
        logger.error(traceback.format_exc())
        return False

def main():
    """主函数"""
    
    print("\n" + "=" * 60)
    print("七牛云文生图API集成测试")
    print("=" * 60 + "\n")
    
    # 测试1: API基础调用
    logger.info("【测试1】API基础调用测试")
    test1_result = test_manga_generator()
    
    # 测试2: 完整流程
    logger.info("\n【测试2】完整流程测试")
    test2_result = test_complete_workflow()
    
    # 总结
    print("\n" + "=" * 60)
    print("测试结果总结")
    print("=" * 60)
    print(f"API基础调用: {'✅ 通过' if test1_result else '❌ 失败'}")
    print(f"完整流程测试: {'✅ 通过' if test2_result else '❌ 失败'}")
    print("=" * 60 + "\n")
    
    if test1_result and test2_result:
        print("🎉 所有测试通过！七牛云API集成成功！")
        return 0
    else:
        print("⚠️  部分测试失败，请检查配置和日志")
        return 1

if __name__ == "__main__":
    sys.exit(main())


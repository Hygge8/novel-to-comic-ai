#!/usr/bin/env python3
"""
仙宫云GPU API测试脚本
测试Stable Diffusion图像生成功能
"""

import requests
import base64
import json
from PIL import Image
import io
import time

# 仙宫云API配置
API_BASE_URL = "https://wcltk9i3ffxjsijo-80.container.x-gpu.com"
OUTPUT_PATH = "test_xiangong_output.png"


def test_api_connection():
    """测试API连接"""
    print("=" * 60)
    print("测试1: API连接")
    print("=" * 60)
    
    try:
        url = f"{API_BASE_URL}/sdapi/v1/sd-models"
        response = requests.get(url, timeout=10)
        
        if response.status_code == 200:
            models = response.json()
            print(f"✓ API连接成功")
            print(f"✓ 可用模型数量: {len(models)}")
            
            if models:
                print(f"✓ 当前模型: {models[0].get('title', 'Unknown')}")
            
            return True
        else:
            print(f"✗ API返回错误: {response.status_code}")
            return False
    
    except Exception as e:
        print(f"✗ 连接失败: {e}")
        return False


def test_samplers():
    """测试可用采样器"""
    print("\n" + "=" * 60)
    print("测试2: 可用采样器")
    print("=" * 60)
    
    try:
        url = f"{API_BASE_URL}/sdapi/v1/samplers"
        response = requests.get(url, timeout=10)
        
        if response.status_code == 200:
            samplers = response.json()
            print(f"✓ 可用采样器数量: {len(samplers)}")
            
            print("\n推荐采样器:")
            recommended = ["DPM++ 2M Karras", "Euler a", "DDIM", "LMS"]
            for sampler in samplers:
                name = sampler.get('name', '')
                if name in recommended:
                    print(f"  - {name}")
            
            return True
        else:
            print(f"✗ 获取采样器失败: {response.status_code}")
            return False
    
    except Exception as e:
        print(f"✗ 获取采样器失败: {e}")
        return False


def test_image_generation():
    """测试图像生成"""
    print("\n" + "=" * 60)
    print("测试3: 图像生成")
    print("=" * 60)
    
    try:
        url = f"{API_BASE_URL}/sdapi/v1/txt2img"
        
        # 构造请求
        payload = {
            "prompt": "a beautiful anime girl with long hair, standing in a garden, manga style, high quality, detailed",
            "negative_prompt": "blurry, low quality, distorted, ugly, bad anatomy, watermark",
            "steps": 20,
            "cfg_scale": 7,
            "width": 512,
            "height": 512,
            "sampler_name": "DPM++ 2M Karras",
            "batch_size": 1
        }
        
        print(f"提示词: {payload['prompt'][:50]}...")
        print(f"参数: {payload['steps']}步, {payload['width']}x{payload['height']}")
        print(f"采样器: {payload['sampler_name']}")
        print("\n正在生成图像，请稍候...")
        
        start_time = time.time()
        
        response = requests.post(
            url,
            json=payload,
            timeout=120
        )
        
        elapsed = time.time() - start_time
        
        if response.status_code == 200:
            result = response.json()
            
            print(f"✓ 图像生成成功")
            print(f"✓ 耗时: {elapsed:.2f}秒")
            
            # 解码并保存图像
            if "images" in result and len(result["images"]) > 0:
                image_data = base64.b64decode(result["images"][0])
                image = Image.open(io.BytesIO(image_data))
                image.save(OUTPUT_PATH)
                
                print(f"✓ 图像已保存: {OUTPUT_PATH}")
                print(f"✓ 图像尺寸: {image.size}")
                
                # 显示生成信息
                if "info" in result:
                    try:
                        info = json.loads(result["info"])
                        if "seed" in info:
                            print(f"✓ 随机种子: {info['seed']}")
                    except:
                        pass
                
                return True
            else:
                print("✗ 响应中没有图像数据")
                return False
        else:
            print(f"✗ 图像生成失败: {response.status_code}")
            print(f"错误信息: {response.text[:200]}")
            return False
    
    except requests.exceptions.Timeout:
        print("✗ 请求超时（120秒）")
        return False
    except Exception as e:
        print(f"✗ 图像生成失败: {e}")
        return False


def test_manga_style_generation():
    """测试漫画风格生成"""
    print("\n" + "=" * 60)
    print("测试4: 漫画风格生成")
    print("=" * 60)
    
    try:
        url = f"{API_BASE_URL}/sdapi/v1/txt2img"
        
        # 漫画风格提示词
        payload = {
            "prompt": "manga panel, a hero standing on a cliff overlooking a vast landscape, dramatic lighting, manga style, black and white, clean lines, professional comic art",
            "negative_prompt": "blurry, low quality, distorted, ugly, bad anatomy, watermark, color",
            "steps": 25,
            "cfg_scale": 7.5,
            "width": 512,
            "height": 512,
            "sampler_name": "DPM++ 2M Karras",
            "batch_size": 1
        }
        
        print(f"提示词: {payload['prompt'][:60]}...")
        print("正在生成漫画风格图像...")
        
        start_time = time.time()
        
        response = requests.post(
            url,
            json=payload,
            timeout=120
        )
        
        elapsed = time.time() - start_time
        
        if response.status_code == 200:
            result = response.json()
            
            print(f"✓ 漫画风格图像生成成功")
            print(f"✓ 耗时: {elapsed:.2f}秒")
            
            # 保存图像
            if "images" in result and len(result["images"]) > 0:
                image_data = base64.b64decode(result["images"][0])
                image = Image.open(io.BytesIO(image_data))
                
                manga_output = "test_manga_style.png"
                image.save(manga_output)
                
                print(f"✓ 图像已保存: {manga_output}")
                
                return True
            else:
                print("✗ 响应中没有图像数据")
                return False
        else:
            print(f"✗ 生成失败: {response.status_code}")
            return False
    
    except Exception as e:
        print(f"✗ 生成失败: {e}")
        return False


def main():
    """主测试函数"""
    print("\n" + "=" * 60)
    print("仙宫云GPU API测试")
    print("=" * 60)
    print(f"API地址: {API_BASE_URL}")
    print("=" * 60)
    
    results = []
    
    # 测试1: API连接
    results.append(("API连接", test_api_connection()))
    
    # 测试2: 采样器
    results.append(("采样器查询", test_samplers()))
    
    # 测试3: 图像生成
    results.append(("图像生成", test_image_generation()))
    
    # 测试4: 漫画风格
    results.append(("漫画风格", test_manga_style_generation()))
    
    # 总结
    print("\n" + "=" * 60)
    print("测试总结")
    print("=" * 60)
    
    for name, success in results:
        status = "✓ 通过" if success else "✗ 失败"
        print(f"{name:20s} {status}")
    
    total = len(results)
    passed = sum(1 for _, success in results if success)
    
    print("=" * 60)
    print(f"总计: {passed}/{total} 测试通过")
    print("=" * 60)
    
    if passed == total:
        print("\n🎉 所有测试通过！仙宫云GPU API工作正常。")
        print(f"\n生成的图像:")
        print(f"  - {OUTPUT_PATH}")
        print(f"  - test_manga_style.png")
    else:
        print("\n⚠️ 部分测试失败，请检查配置和网络连接。")
    
    return passed == total


if __name__ == "__main__":
    try:
        success = main()
        exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n\n测试已取消")
        exit(1)
    except Exception as e:
        print(f"\n\n测试异常: {e}")
        exit(1)


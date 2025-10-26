#!/usr/bin/env python3
"""
数据库调试脚本
用于检查数据库中的数据是否正确保存和读取
"""

import json
import os
from database import Database

def main():
    print("=" * 60)
    print("数据库调试脚本")
    print("=" * 60)
    print()
    
    # 初始化数据库
    db = Database()
    
    # 1. 检查数据目录
    print("[1] 检查数据目录")
    print("-" * 60)
    dirs = {
        "data": "data",
        "novels": "data/novels",
        "tasks": "data/tasks",
        "results": "data/results"
    }
    
    for name, path in dirs.items():
        exists = os.path.exists(path)
        status = "✓" if exists else "✗"
        print(f"{status} {name}: {path}")
        if exists:
            files = os.listdir(path)
            print(f"  文件数量: {len(files)}")
            if files:
                print(f"  文件列表: {', '.join(files[:5])}")
    print()
    
    # 2. 获取所有小说
    print("[2] 获取所有小说")
    print("-" * 60)
    novels = db.get_all_novels()
    print(f"小说数量: {len(novels)}")
    
    if novels:
        for i, novel in enumerate(novels, 1):
            print(f"\n小说 {i}:")
            print(f"  ID: {novel.get('novel_id', 'N/A')}")
            print(f"  标题: {novel.get('title', 'N/A')}")
            print(f"  作者: {novel.get('author', 'N/A')}")
            print(f"  文件: {novel.get('file_path', 'N/A')}")
            print(f"  字数: {novel.get('text_length', 'N/A')}")
            print(f"  状态: {novel.get('status', 'N/A')}")
            print(f"  上传时间: {novel.get('upload_time', 'N/A')}")
    else:
        print("没有找到任何小说")
    print()
    
    # 3. 获取所有任务
    print("[3] 获取所有任务")
    print("-" * 60)
    tasks = db.get_all_tasks()
    print(f"任务数量: {len(tasks)}")
    
    if tasks:
        for i, task in enumerate(tasks, 1):
            print(f"\n任务 {i}:")
            print(f"  ID: {task.get('task_id', 'N/A')}")
            print(f"  小说ID: {task.get('novel_id', 'N/A')}")
            print(f"  小说标题: {task.get('novel_title', 'N/A')}")
            print(f"  风格: {task.get('manga_style', 'N/A')}")
            print(f"  分镜数: {task.get('panels_count', 'N/A')}")
            print(f"  状态: {task.get('status', 'N/A')}")
            print(f"  进度: {task.get('progress', 0)}%")
    else:
        print("没有找到任何任务")
    print()
    
    # 4. 检查最近的小说文件
    print("[4] 检查最近的小说文件")
    print("-" * 60)
    novels_dir = "data/novels"
    if os.path.exists(novels_dir):
        files = sorted(
            [f for f in os.listdir(novels_dir) if f.endswith('.json')],
            key=lambda x: os.path.getmtime(os.path.join(novels_dir, x)),
            reverse=True
        )
        
        if files:
            latest_file = files[0]
            file_path = os.path.join(novels_dir, latest_file)
            print(f"最新文件: {latest_file}")
            print(f"修改时间: {os.path.getmtime(file_path)}")
            
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                print(f"内容:")
                print(json.dumps(data, indent=2, ensure_ascii=False))
            except Exception as e:
                print(f"读取失败: {e}")
        else:
            print("没有找到JSON文件")
    else:
        print(f"目录不存在: {novels_dir}")
    print()
    
    # 5. 测试数据库操作
    print("[5] 测试数据库操作")
    print("-" * 60)
    
    # 测试保存
    test_novel_id = "test-novel-123"
    test_novel = {
        "novel_id": test_novel_id,
        "title": "测试小说",
        "author": "测试作者",
        "file_path": "test.txt",
        "text_length": 1000,
        "upload_time": "2025-10-26T00:00:00",
        "status": "uploaded"
    }
    
    print("测试保存小说...")
    save_result = db.save_novel(test_novel)
    print(f"保存结果: {'成功' if save_result else '失败'}")
    
    # 测试读取
    print("测试读取小说...")
    read_result = db.get_novel(test_novel_id)
    if read_result:
        print(f"读取成功: {read_result.get('title')}")
    else:
        print("读取失败")
    
    # 测试删除
    print("测试删除小说...")
    delete_result = db.delete_novel(test_novel_id)
    print(f"删除结果: {'成功' if delete_result else '失败'}")
    
    # 验证删除
    verify_result = db.get_novel(test_novel_id)
    print(f"验证删除: {'成功(已删除)' if not verify_result else '失败(仍存在)'}")
    print()
    
    # 6. 检查uploads目录
    print("[6] 检查uploads目录")
    print("-" * 60)
    uploads_dir = "uploads"
    if os.path.exists(uploads_dir):
        files = os.listdir(uploads_dir)
        print(f"上传文件数量: {len(files)}")
        if files:
            for f in files[:5]:
                file_path = os.path.join(uploads_dir, f)
                size = os.path.getsize(file_path)
                print(f"  {f} ({size} bytes)")
    else:
        print(f"目录不存在: {uploads_dir}")
    print()
    
    print("=" * 60)
    print("调试完成")
    print("=" * 60)

if __name__ == "__main__":
    main()


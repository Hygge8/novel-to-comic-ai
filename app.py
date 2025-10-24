"""
小说漫画生成应用 - 后端API服务
主要功能：文本处理、分镜生成、图像处理、用户管理
"""

from fastapi import FastAPI, UploadFile, File, HTTPException, BackgroundTasks
from fastapi.responses import FileResponse, JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
import os
import json
import uuid
from datetime import datetime
from typing import List, Optional
import asyncio
import logging
from pathlib import Path

# 加载环境变量
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

# AI相关导入
from novel_processor import NovelProcessor
from manga_generator import MangaGenerator
from image_processor import ImageProcessor
from database import Database

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# 初始化FastAPI应用
app = FastAPI(
    title="小说漫画生成应用",
    description="将小说文本自动转化为漫画的AI应用",
    version="1.0.0"
)

# CORS配置
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 初始化核心服务
novel_processor = NovelProcessor()
manga_generator = MangaGenerator()
image_processor = ImageProcessor()
db = Database()

# 创建必要的目录
os.makedirs("uploads", exist_ok=True)
os.makedirs("outputs", exist_ok=True)
os.makedirs("temp", exist_ok=True)

# 挂载静态文件
# 尝试多个可能的前端目录位置
frontend_paths = [
    "frontend/dist",
    "frontend",
    "public",
    "."
]

for frontend_path in frontend_paths:
    if os.path.exists(frontend_path):
        # 检查是否存在index.html
        index_path = os.path.join(frontend_path, "index.html")
        if os.path.exists(index_path):
            app.mount("/", StaticFiles(directory=frontend_path, html=True), name="static")
            logger.info(f"前端文件已挂载: {frontend_path}")
            break
        elif frontend_path == ".":
            # 如果在根目录找到index.html，直接挂载
            app.mount("/", StaticFiles(directory=".", html=True), name="static")
            logger.info("前端文件已挂载: 当前目录")
            break


@app.on_event("startup")
async def startup_event():
    """应用启动时初始化数据库"""
    db.init_db()
    logger.info("应用启动完成")


@app.get("/api/health")
async def health_check():
    """健康检查端点"""
    return {
        "status": "ok",
        "timestamp": datetime.now().isoformat(),
        "services": {
            "database": db.check_connection(),
            "novel_processor": True,
            "manga_generator": True,
            "image_processor": True
        }
    }


@app.post("/api/upload-novel")
async def upload_novel(
    file: UploadFile = File(...),
    title: str = "未命名作品",
    author: str = "未知作者"
):
    """
    上传小说文件
    
    Args:
        file: 小说文件 (TXT, DOCX, PDF)
        title: 小说标题
        author: 作者名称
    
    Returns:
        novel_id: 小说唯一标识
        status: 上传状态
    """
    try:
        # 生成唯一ID
        novel_id = str(uuid.uuid4())
        
        # 保存文件
        file_path = f"uploads/{novel_id}_{file.filename}"
        with open(file_path, "wb") as f:
            content = await file.read()
            f.write(content)
        
        # 提取文本内容
        text_content = novel_processor.extract_text(file_path)
        
        # 保存到数据库
        novel_data = {
            "novel_id": novel_id,
            "title": title,
            "author": author,
            "file_path": file_path,
            "text_length": len(text_content),
            "upload_time": datetime.now().isoformat(),
            "status": "uploaded"
        }
        db.save_novel(novel_data)
        
        logger.info(f"小说上传成功: {novel_id}")
        
        return {
            "success": True,
            "novel_id": novel_id,
            "title": title,
            "author": author,
            "text_length": len(text_content),
            "message": "小说上传成功"
        }
    
    except Exception as e:
        logger.error(f"上传失败: {str(e)}")
        raise HTTPException(status_code=400, detail=str(e))


@app.post("/api/generate-manga")
async def generate_manga(
    novel_id: str,
    manga_style: str = "default",
    num_panels: Optional[int] = None,
    background_tasks: BackgroundTasks = None
):
    """
    生成漫画
    
    Args:
        novel_id: 小说ID
        manga_style: 漫画风格 (default, anime, realistic, sketch)
        num_panels: 生成的分镜数量 (如果为None则自动判断)
    
    Returns:
        task_id: 生成任务ID
        status: 任务状态
    """
    try:
        # 验证小说是否存在
        novel_data = db.get_novel(novel_id)
        if not novel_data:
            raise HTTPException(status_code=404, detail="小说不存在")
        
        # 生成任务ID
        task_id = str(uuid.uuid4())
        
        # 创建任务记录
        task_data = {
            "task_id": task_id,
            "novel_id": novel_id,
            "manga_style": manga_style,
            "status": "processing",
            "progress": 0,
            "start_time": datetime.now().isoformat(),
            "panels": []
        }
        db.save_task(task_data)
        
        # 后台处理漫画生成
        if background_tasks:
            background_tasks.add_task(
                process_manga_generation,
                task_id,
                novel_id,
                manga_style,
                num_panels
            )
        else:
            # 同步处理（用于测试）
            await process_manga_generation(task_id, novel_id, manga_style, num_panels)
        
        logger.info(f"漫画生成任务创建: {task_id}")
        
        return {
            "success": True,
            "task_id": task_id,
            "novel_id": novel_id,
            "status": "processing",
            "message": "漫画生成任务已创建，正在处理中..."
        }
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"生成失败: {str(e)}")
        raise HTTPException(status_code=400, detail=str(e))


async def process_manga_generation(
    task_id: str,
    novel_id: str,
    manga_style: str,
    num_panels: Optional[int]
):
    """
    后台处理漫画生成
    """
    try:
        # 获取小说数据
        novel_data = db.get_novel(novel_id)
        with open(novel_data["file_path"], "r", encoding="utf-8") as f:
            novel_text = f.read()
        
        # 更新任务状态
        db.update_task_status(task_id, "extracting", 10)
        
        # 第一步：提取情节和生成分镜描述
        logger.info(f"[{task_id}] 开始提取情节...")
        plot_data = novel_processor.extract_plot(novel_text, num_panels)
        
        db.update_task_status(task_id, "generating_prompts", 30)
        
        # 第二步：生成分镜提示词
        logger.info(f"[{task_id}] 开始生成分镜提示词...")
        panel_prompts = novel_processor.generate_panel_prompts(plot_data, manga_style)
        
        db.update_task_status(task_id, "generating_images", 50)
        
        # 第三步：生成漫画图像
        logger.info(f"[{task_id}] 开始生成漫画图像...")
        panels = []
        for i, prompt_data in enumerate(panel_prompts):
            progress = 50 + int((i / len(panel_prompts)) * 30)
            db.update_task_status(task_id, "generating_images", progress)
            
            # 生成图像
            image_path = manga_generator.generate_panel(
                prompt_data,
                task_id,
                i,
                manga_style
            )
            
            panels.append({
                "index": i,
                "image_path": image_path,
                "dialogue": prompt_data.get("dialogue", ""),
                "narration": prompt_data.get("narration", "")
            })
        
        db.update_task_status(task_id, "processing_images", 80)
        
        # 第四步：图像后处理和排版
        logger.info(f"[{task_id}] 开始图像后处理...")
        processed_panels = []
        for panel in panels:
            processed_image = image_processor.add_text_to_panel(
                panel["image_path"],
                panel["dialogue"],
                panel["narration"]
            )
            processed_panels.append({
                **panel,
                "processed_image": processed_image
            })
        
        # 第五步：生成最终漫画文件
        logger.info(f"[{task_id}] 生成最终漫画文件...")
        output_dir = f"outputs/{task_id}"
        os.makedirs(output_dir, exist_ok=True)
        
        # 生成PDF
        pdf_path = image_processor.create_manga_pdf(processed_panels, output_dir)
        
        # 保存任务结果
        task_result = {
            "task_id": task_id,
            "novel_id": novel_id,
            "status": "completed",
            "panels": processed_panels,
            "output_pdf": pdf_path,
            "completion_time": datetime.now().isoformat(),
            "total_panels": len(processed_panels)
        }
        db.save_task_result(task_result)
        db.update_task_status(task_id, "completed", 100)
        
        logger.info(f"[{task_id}] 漫画生成完成")
    
    except Exception as e:
        logger.error(f"[{task_id}] 生成失败: {str(e)}")
        db.update_task_status(task_id, "failed", 0, error=str(e))


@app.get("/api/task-status/{task_id}")
async def get_task_status(task_id: str):
    """
    获取任务状态
    
    Args:
        task_id: 任务ID
    
    Returns:
        任务详细信息
    """
    try:
        task_data = db.get_task(task_id)
        if not task_data:
            raise HTTPException(status_code=404, detail="任务不存在")
        
        return {
            "success": True,
            "task_id": task_id,
            "status": task_data.get("status"),
            "progress": task_data.get("progress", 0),
            "error": task_data.get("error"),
            "panels_count": len(task_data.get("panels", []))
        }
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"获取任务状态失败: {str(e)}")
        raise HTTPException(status_code=400, detail=str(e))


@app.get("/api/novels")
async def get_novels():
    """
    获取已上传的小说列表
    """
    try:
        novels = db.get_all_novels()
        return {
            "success": True,
            "novels": novels
        }
    except Exception as e:
        logger.error(f"获取小说列表失败: {str(e)}")
        raise HTTPException(status_code=500, detail="获取小说列表失败")


@app.get("/api/tasks")
async def get_tasks():
    """
    获取所有任务列表
    """
    try:
        tasks = db.get_all_tasks()
        return {
            "success": True,
            "tasks": tasks
        }
    except Exception as e:
        logger.error(f"获取任务列表失败: {str(e)}")
        raise HTTPException(status_code=500, detail="获取任务列表失败")


@app.get("/api/download-manga/{task_id}")
async def download_manga(task_id: str):
    """
    下载生成的漫画PDF
    
    Args:
        task_id: 任务ID
    
    Returns:
        PDF文件
    """
    try:
        task_result = db.get_task_result(task_id)
        if not task_result:
            raise HTTPException(status_code=404, detail="漫画不存在")
        
        pdf_path = task_result.get("output_pdf")
        if not os.path.exists(pdf_path):
            raise HTTPException(status_code=404, detail="PDF文件不存在")
        
        return FileResponse(
            pdf_path,
            media_type="application/pdf",
            filename=f"manga_{task_id}.pdf"
        )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"下载失败: {str(e)}")
        raise HTTPException(status_code=400, detail=str(e))


@app.get("/api/novels")
async def list_novels():
    """
    获取用户上传的所有小说
    
    Returns:
        小说列表
    """
    try:
        novels = db.get_all_novels()
        return {
            "success": True,
            "novels": novels,
            "count": len(novels)
        }
    
    except Exception as e:
        logger.error(f"获取小说列表失败: {str(e)}")
        raise HTTPException(status_code=400, detail=str(e))


@app.get("/api/tasks")
async def list_tasks():
    """
    获取所有生成任务
    
    Returns:
        任务列表
    """
    try:
        tasks = db.get_all_tasks()
        return {
            "success": True,
            "tasks": tasks,
            "count": len(tasks)
        }
    
    except Exception as e:
        logger.error(f"获取任务列表失败: {str(e)}")
        raise HTTPException(status_code=400, detail=str(e))


@app.delete("/api/novel/{novel_id}")
async def delete_novel(novel_id: str):
    """
    删除小说
    
    Args:
        novel_id: 小说ID
    
    Returns:
        删除结果
    """
    try:
        novel_data = db.get_novel(novel_id)
        if not novel_data:
            raise HTTPException(status_code=404, detail="小说不存在")
        
        # 删除文件
        if os.path.exists(novel_data["file_path"]):
            os.remove(novel_data["file_path"])
        
        # 删除数据库记录
        db.delete_novel(novel_id)
        
        logger.info(f"小说已删除: {novel_id}")
        
        return {
            "success": True,
            "message": "小说已删除"
        }
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"删除失败: {str(e)}")
        raise HTTPException(status_code=400, detail=str(e))


@app.get("/api/config")
async def get_config():
    """
    获取应用配置
    
    Returns:
        配置信息
    """
    return {
        "manga_styles": [
            {"id": "default", "name": "默认风格"},
            {"id": "anime", "name": "动漫风格"},
            {"id": "realistic", "name": "写实风格"},
            {"id": "sketch", "name": "素描风格"}
        ],
        "max_file_size": 50 * 1024 * 1024,  # 50MB
        "supported_formats": ["txt", "docx", "pdf"]
    }


if __name__ == "__main__":
    import uvicorn
    # 从环境变量获取主机和端口
    host = os.getenv("APP_HOST", "0.0.0.0")
    port = int(os.getenv("APP_PORT", 8000))
    debug = os.getenv("DEBUG", "false").lower() == "true"
    
    uvicorn.run(app, host=host, port=port, reload=debug)


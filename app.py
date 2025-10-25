"""
小说漫画生成应用 - 后端API服务
主要功能：文本处理、分镜生成、图像处理、用户管理
"""

from fastapi import FastAPI, UploadFile, File, HTTPException, BackgroundTasks, Form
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
            "novel_processor": True,
            "manga_generator": True,
            "image_processor": True
        }
    }


@app.post("/api/upload-novel")
async def upload_novel(
    file: UploadFile = File(...),
    title: str = Form("未命名作品"),
    author: str = Form("未知作者")
):
    """
    上传小说文件
    
    Args:
        file: 小说文件 (TXT, DOCX, PDF)
        title: 小说标题
        author: 作者名称
    
    Returns:
        上传结果和小说ID
    """
    try:
        # 验证文件类型
        allowed_extensions = [".txt", ".docx", ".pdf"]
        file_ext = os.path.splitext(file.filename)[1].lower()
        
        if file_ext not in allowed_extensions:
            raise HTTPException(
                status_code=400,
                detail=f"不支持的文件格式。支持的格式: {', '.join(allowed_extensions)}"
            )
        
        # 生成唯一ID
        novel_id = str(uuid.uuid4())
        
        # 保存文件
        upload_dir = "uploads"
        os.makedirs(upload_dir, exist_ok=True)
        file_path = os.path.join(upload_dir, f"{novel_id}{file_ext}")
        
        with open(file_path, "wb") as f:
            content = await file.read()
            f.write(content)
        
        # 提取文本内容
        text_content = novel_processor.extract_text(file_path)
        
        if not text_content or len(text_content.strip()) < 10:
            os.remove(file_path)
            raise HTTPException(status_code=400, detail="文件内容为空或过短")
        
        # 保存到数据库
        novel_data = {
            "id": novel_id,
            "title": title,
            "author": author,
            "filename": file.filename,
            "file_path": file_path,
            "content": text_content[:1000],  # 只保存前1000字符作为预览
            "word_count": len(text_content),
            "upload_time": datetime.now().isoformat(),
            "status": "uploaded"
        }
        
        db.save_novel(novel_data)
        
        logger.info(f"小说上传成功: {novel_id} - {title}")
        
        return {
            "success": True,
            "novel_id": novel_id,
            "title": title,
            "author": author,
            "word_count": len(text_content),
            "message": "小说上传成功"
        }
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"上传失败: {str(e)}")
        raise HTTPException(status_code=400, detail=f"上传失败: {str(e)}")


@app.post("/api/generate-manga")
async def generate_manga(
    background_tasks: BackgroundTasks,
    novel_id: str = Form(...),
    style: str = Form("anime"),
    panels_per_page: int = Form(4)
):
    """
    生成漫画
    
    Args:
        novel_id: 小说ID
        style: 漫画风格
        panels_per_page: 每页分镜数
    
    Returns:
        任务ID和状态
    """
    try:
        # 验证小说是否存在
        novel = db.get_novel(novel_id)
        if not novel:
            raise HTTPException(status_code=404, detail="小说不存在")
        
        # 创建任务
        task_id = str(uuid.uuid4())
        task_data = {
            "id": task_id,
            "novel_id": novel_id,
            "novel_title": novel.get("title", "未命名"),
            "style": style,
            "panels_per_page": panels_per_page,
            "status": "pending",
            "progress": 0,
            "created_time": datetime.now().isoformat(),
            "updated_time": datetime.now().isoformat()
        }
        
        db.save_task(task_data)
        
        # 后台任务生成漫画
        background_tasks.add_task(
            process_manga_generation,
            task_id=task_id,
            novel_id=novel_id,
            style=style,
            panels_per_page=panels_per_page
        )
        
        logger.info(f"漫画生成任务创建: {task_id}")
        
        return {
            "success": True,
            "task_id": task_id,
            "message": "漫画生成任务已创建"
        }
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"创建任务失败: {str(e)}")
        raise HTTPException(status_code=400, detail=str(e))


async def process_manga_generation(
    task_id: str,
    novel_id: str,
    style: str,
    panels_per_page: int
):
    """
    后台处理漫画生成
    """
    try:
        # 更新任务状态
        db.update_task_status(task_id, "processing", 10)
        
        # 获取小说内容
        novel = db.get_novel(novel_id)
        novel_text = novel_processor.extract_text(novel["file_path"])
        
        # 分析小说结构
        db.update_task_status(task_id, "processing", 20)
        scenes = novel_processor.analyze_novel(novel_text)
        
        # 生成分镜
        db.update_task_status(task_id, "processing", 40)
        panels = []
        for i, scene in enumerate(scenes[:10]):  # 限制为前10个场景
            panel = manga_generator.generate_scene(scene, style)
            if panel:
                panels.append(panel)
            progress = 40 + int((i + 1) / min(len(scenes), 10) * 40)
            db.update_task_status(task_id, "processing", progress)
        
        # 合成漫画
        db.update_task_status(task_id, "processing", 90)
        output_path = f"outputs/manga_{task_id}.pdf"
        image_processor.create_manga_pdf(panels, output_path)
        
        # 完成任务
        db.update_task_status(task_id, "completed", 100)
        db.update_task_output(task_id, output_path)
        
        logger.info(f"漫画生成完成: {task_id}")
        
    except Exception as e:
        logger.error(f"漫画生成失败: {task_id} - {str(e)}")
        db.update_task_status(task_id, "failed", 0)
        db.update_task_error(task_id, str(e))


@app.get("/api/task-status/{task_id}")
async def get_task_status(task_id: str):
    """
    获取任务状态
    
    Args:
        task_id: 任务ID
    
    Returns:
        任务状态信息
    """
    try:
        task = db.get_task(task_id)
        if not task:
            raise HTTPException(status_code=404, detail="任务不存在")
        
        return {
            "success": True,
            "task": task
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
    下载生成的漫画
    
    Args:
        task_id: 任务ID
    
    Returns:
        漫画文件
    """
    try:
        task = db.get_task(task_id)
        if not task:
            raise HTTPException(status_code=404, detail="任务不存在")
        
        if task["status"] != "completed":
            raise HTTPException(status_code=400, detail="漫画尚未生成完成")
        
        output_path = task.get("output_path")
        if not output_path or not os.path.exists(output_path):
            raise HTTPException(status_code=404, detail="漫画文件不存在")
        
        return FileResponse(
            output_path,
            media_type="application/pdf",
            filename=f"manga_{task_id}.pdf"
        )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"下载失败: {str(e)}")
        raise HTTPException(status_code=400, detail=str(e))


@app.delete("/api/novel/{novel_id}")
async def delete_novel(novel_id: str):
    """
    删除小说
    """
    try:
        novel = db.get_novel(novel_id)
        if not novel:
            raise HTTPException(status_code=404, detail="小说不存在")
        
        # 删除文件
        if os.path.exists(novel["file_path"]):
            os.remove(novel["file_path"])
        
        # 从数据库删除
        db.delete_novel(novel_id)
        
        return {"success": True, "message": "小说已删除"}
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"删除小说失败: {str(e)}")
        raise HTTPException(status_code=400, detail=str(e))


@app.delete("/api/task/{task_id}")
async def delete_task(task_id: str):
    """
    删除任务
    """
    try:
        task = db.get_task(task_id)
        if not task:
            raise HTTPException(status_code=404, detail="任务不存在")
        
        # 删除输出文件
        output_path = task.get("output_path")
        if output_path and os.path.exists(output_path):
            os.remove(output_path)
        
        # 从数据库删除
        db.delete_task(task_id)
        
        return {"success": True, "message": "任务已删除"}
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"删除任务失败: {str(e)}")
        raise HTTPException(status_code=400, detail=str(e))


@app.get("/api/config")
async def get_config():
    """
    获取应用配置信息
    """
    return {
        "styles": [
            {"id": "default", "name": "默认风格"},
            {"id": "anime", "name": "动漫风格"},
            {"id": "realistic", "name": "写实风格"},
            {"id": "sketch", "name": "素描风格"}
        ],
        "max_file_size": 50 * 1024 * 1024,  # 50MB
        "supported_formats": ["txt", "docx", "pdf"]
    }


# 挂载静态文件 - 必须在所有API路由之后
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


if __name__ == "__main__":
    import uvicorn
    # 从环境变量获取主机和端口
    host = os.getenv("APP_HOST", "0.0.0.0")
    port = int(os.getenv("APP_PORT", 8000))
    debug = os.getenv("DEBUG", "false").lower() == "true"
    
    uvicorn.run(app, host=host, port=port, reload=debug)


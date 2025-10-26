"""
小说漫画生成应用 - 后端API服务
主要功能：文本处理、分镜生成、图像处理、用户管理
"""

from fastapi import FastAPI, UploadFile, File, HTTPException, BackgroundTasks
from pydantic import BaseModel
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

# 静态文件挂载将在所有API路由注册后进行
# 这样可以确保API路由优先级高于静态文件
frontend_path_to_mount = None
frontend_paths = [
    "frontend/dist",
    "frontend",
    "public"
]

for frontend_path in frontend_paths:
    if os.path.exists(frontend_path):
        # 检查是否存在index.html
        index_path = os.path.join(frontend_path, "index.html")
        if os.path.exists(index_path):
            frontend_path_to_mount = frontend_path
            logger.info(f"找到前端文件目录: {frontend_path}")
            break


@app.on_event("startup")
async def startup_event():
    """应用启动时初始化数据库"""
    db.init_db()
    logger.info("应用启动完成")


@app.get("/api")
async def api_info():
    """
    根路径 - API信息和文档
    """
    return {
        "name": "小说漫画生成应用",
        "version": "1.0.0",
        "description": "将小说文本自动转化为漫画的AI应用",
        "status": "running",
        "api_docs": "/docs",
        "frontend": "/",
        "api_endpoints": {
            "health": "/api/health",
            "upload_novel": "POST /api/upload-novel",
            "generate_manga": "POST /api/generate-manga",
            "get_task_status": "GET /api/task-status/{task_id}",
            "download_manga": "GET /api/download-manga/{task_id}",
            "get_novels": "GET /api/novels",
            "get_tasks": "GET /api/tasks",
            "delete_novel": "DELETE /api/novel/{novel_id}",
            "config": "GET /api/config"
        },
        "features": [
            "支持TXT、DOCX、PDF格式小说上传",
            "智能提取小说情节和分镜",
            "使用AI生成漫画分镜图像",
            "支持多种漫画风格（动漫、写实、素描）",
            "自动生成PDF漫画文件"
        ],
        "powered_by": [
            "FastAPI",
            "OpenAI API (七牛云)",
            "Gemini 2.5 Flash Image",
            "PIL/Pillow"
        ]
    }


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


class GenerateMangaRequest(BaseModel):
    """生成漫画请求模型"""
    novel_id: str
    manga_style: str = "default"
    panels_count: Optional[int] = None


@app.post("/api/generate-manga")
async def generate_manga(
    request: GenerateMangaRequest,
    background_tasks: BackgroundTasks
):
    """
    生成漫画
    
    Args:
        request: 生成请求对象
    
    Returns:
        task_id: 生成任务ID
        status: 任务状态
    """
    try:
        # 验证小说是否存在
        novel_data = db.get_novel(request.novel_id)
        if not novel_data:
            raise HTTPException(status_code=404, detail="小说不存在")
        
        # 生成任务ID
        task_id = str(uuid.uuid4())
        
        # 创建任务记录
        task_data = {
            "task_id": task_id,
            "novel_id": request.novel_id,
            "novel_title": novel_data.get("title", ""),
            "manga_style": request.manga_style,
            "panels_count": request.panels_count or 6,
            "status": "processing",
            "progress": 0,
            "start_time": datetime.now().isoformat(),
            "panels": []
        }
        db.save_task(task_data)
        
        # 后台处理漫画生成
        background_tasks.add_task(
            process_manga_generation,
            task_id,
            request.novel_id,
            request.manga_style,
            request.panels_count
        )
        
        logger.info(f"漫画生成任务创建: {task_id}")
        
        return {
            "success": True,
            "task_id": task_id,
            "novel_id": request.novel_id,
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
        # 使用novel_processor的extract_text方法，支持多种文件格式
        novel_text = novel_processor.extract_text(novel_data["file_path"])
        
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
        
        # 获取任务结果（如果已完成）
        task_result = db.get_task_result(task_id) if task_data.get("status") == "completed" else None
        
        # 构建响应数据
        response_data = {
            "success": True,
            "task_id": task_id,
            "status": task_data.get("status"),
            "progress": task_data.get("progress", 0),
            "error": task_data.get("error"),
            "panels_count": len(task_data.get("panels", [])),
            "novel_title": task_data.get("novel_title", ""),
            "manga_style": task_data.get("manga_style", "default")
        }
        
        # 如果任务已完成，返回分镜图像路径
        if task_result and task_result.get("panels"):
            # 转换图像路径为URL
            panels_urls = []
            for panel in task_result["panels"]:
                image_path = panel.get("processed_image") or panel.get("image_path")
                if image_path:
                    # 转换为相对URL
                    relative_path = image_path.replace("outputs/", "/outputs/")
                    panels_urls.append(relative_path)
            
            response_data["panels"] = panels_urls
            response_data["output_pdf"] = task_result.get("output_pdf", "").replace("outputs/", "/outputs/")
        
        return response_data
    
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


@app.delete("/api/task/{task_id}")
async def delete_task(task_id: str):
    """
    删除任务
    
    Args:
        task_id: 任务ID
    
    Returns:
        删除结果
    """
    try:
        task_data = db.get_task(task_id)
        if not task_data:
            raise HTTPException(status_code=404, detail="任务不存在")
        
        # 删除任务相关文件
        task_result = db.get_task_result(task_id)
        if task_result:
            # 删除输出目录
            output_dir = f"outputs/{task_id}"
            if os.path.exists(output_dir):
                import shutil
                shutil.rmtree(output_dir)
        
        # 删除数据库记录
        db.delete_task(task_id)
        
        logger.info(f"任务已删除: {task_id}")
        
        return {
            "success": True,
            "message": "任务已删除"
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


# 在所有API路由注册完成后，挂载静态文件

# 挂载outputs目录，用于访问生成的图像
if os.path.exists("outputs"):
    app.mount("/outputs", StaticFiles(directory="outputs"), name="outputs")
    logger.info("输出目录已挂载: /outputs")

if frontend_path_to_mount:
    app.mount("/", StaticFiles(directory=frontend_path_to_mount, html=True), name="static")
    logger.info(f"静态文件已挂载: {frontend_path_to_mount}")


if __name__ == "__main__":
    import uvicorn
    # 从环境变量获取主机和端口
    host = os.getenv("APP_HOST", "0.0.0.0")
    port = int(os.getenv("APP_PORT", 8000))
    debug = os.getenv("DEBUG", "false").lower() == "true"
    
    logger.info(f"启动服务器: {host}:{port}")
    uvicorn.run(app, host=host, port=port, reload=debug)


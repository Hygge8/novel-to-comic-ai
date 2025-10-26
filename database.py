"""
数据库模块
负责用户数据、小说元数据、任务状态等的存储和查询
"""

import os
import json
import logging
from typing import List, Dict, Optional
from datetime import datetime
from pathlib import Path

# 加载环境变量
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

logger = logging.getLogger(__name__)


class Database:
    """简单的文件系统数据库实现"""
    
    def __init__(self):
        """初始化数据库"""
        self.data_dir = "data"
        self.novels_dir = os.path.join(self.data_dir, "novels")
        self.tasks_dir = os.path.join(self.data_dir, "tasks")
        self.results_dir = os.path.join(self.data_dir, "results")
        
        # 创建必要的目录
        for dir_path in [self.data_dir, self.novels_dir, self.tasks_dir, self.results_dir]:
            os.makedirs(dir_path, exist_ok=True)
        
        logger.info("数据库初始化完成")
    
    def init_db(self):
        """初始化数据库（创建必要的目录和文件）"""
        try:
            # 创建索引文件
            self._ensure_index_file("novels_index.json")
            self._ensure_index_file("tasks_index.json")
            logger.info("数据库初始化成功")
        except Exception as e:
            logger.error(f"数据库初始化失败: {e}")
    
    def check_connection(self) -> bool:
        """
        检查数据库连接
        
        Returns:
            连接状态
        """
        try:
            # 尝试读写测试文件
            test_file = os.path.join(self.data_dir, ".test")
            with open(test_file, "w") as f:
                f.write("test")
            os.remove(test_file)
            return True
        except Exception as e:
            logger.error(f"数据库连接检查失败: {e}")
            return False
    
    def save_novel(self, novel_data: Dict) -> bool:
        """
        保存小说元数据
        
        Args:
            novel_data: 小说数据
        
        Returns:
            保存状态
        """
        try:
            novel_id = novel_data.get("novel_id")
            
            # 保存小说数据
            novel_file = os.path.join(self.novels_dir, f"{novel_id}.json")
            with open(novel_file, "w", encoding="utf-8") as f:
                json.dump(novel_data, f, ensure_ascii=False, indent=2)
            
            logger.info(f"小说已保存: {novel_id}")
            return True
        
        except Exception as e:
            logger.error(f"小说保存失败: {e}")
            return False
    
    def get_novel(self, novel_id: str) -> Optional[Dict]:
        """
        获取小说元数据
        
        Args:
            novel_id: 小说ID
        
        Returns:
            小说数据
        """
        try:
            novel_file = os.path.join(self.novels_dir, f"{novel_id}.json")
            
            if os.path.exists(novel_file):
                with open(novel_file, "r", encoding="utf-8") as f:
                    return json.load(f)
            
            return None
        
        except Exception as e:
            logger.error(f"获取小说失败: {e}")
            return None
    
    def get_all_novels(self) -> List[Dict]:
        """
        获取所有小说
        
        Returns:
            小说列表
        """
        try:
            novels = []
            
            for file in os.listdir(self.novels_dir):
                if file.endswith(".json"):
                    file_path = os.path.join(self.novels_dir, file)
                    with open(file_path, "r", encoding="utf-8") as f:
                        novels.append(json.load(f))
            
            return novels
        
        except Exception as e:
            logger.error(f"获取小说列表失败: {e}")
            return []
    
    def delete_novel(self, novel_id: str) -> bool:
        """
        删除小说
        
        Args:
            novel_id: 小说ID
        
        Returns:
            删除状态
        """
        try:
            novel_file = os.path.join(self.novels_dir, f"{novel_id}.json")
            
            if os.path.exists(novel_file):
                os.remove(novel_file)
            
            # 从索引中删除
            self._remove_from_index("novels_index.json", novel_id)
            
            logger.info(f"小说已删除: {novel_id}")
            return True
        
        except Exception as e:
            logger.error(f"小说删除失败: {e}")
            return False
    
    def save_task(self, task_data: Dict) -> bool:
        """
        保存任务数据
        
        Args:
            task_data: 任务数据
        
        Returns:
            保存状态
        """
        try:
            task_id = task_data.get("task_id")
            
            # 保存任务数据
            task_file = os.path.join(self.tasks_dir, f"{task_id}.json")
            with open(task_file, "w", encoding="utf-8") as f:
                json.dump(task_data, f, ensure_ascii=False, indent=2)
            
            logger.info(f"任务已保存: {task_id}")
            return True
        
        except Exception as e:
            logger.error(f"任务保存失败: {e}")
            return False
    
    def get_task(self, task_id: str) -> Optional[Dict]:
        """
        获取任务数据
        
        Args:
            task_id: 任务ID
        
        Returns:
            任务数据
        """
        try:
            task_file = os.path.join(self.tasks_dir, f"{task_id}.json")
            
            if os.path.exists(task_file):
                with open(task_file, "r", encoding="utf-8") as f:
                    return json.load(f)
            
            return None
        
        except Exception as e:
            logger.error(f"获取任务失败: {e}")
            return None
    
    def get_all_tasks(self) -> List[Dict]:
        """
        获取所有任务
        
        Returns:
            任务列表
        """
        try:
            tasks = []
            
            for file in os.listdir(self.tasks_dir):
                if file.endswith(".json"):
                    file_path = os.path.join(self.tasks_dir, file)
                    with open(file_path, "r", encoding="utf-8") as f:
                        tasks.append(json.load(f))
            
            return tasks
        
        except Exception as e:
            logger.error(f"获取任务列表失败: {e}")
            return []
    
    def update_task_status(
        self,
        task_id: str,
        status: str,
        progress: int,
        error: Optional[str] = None
    ) -> bool:
        """
        更新任务状态
        
        Args:
            task_id: 任务ID
            status: 任务状态
            progress: 进度百分比
            error: 错误信息
        
        Returns:
            更新状态
        """
        try:
            task_data = self.get_task(task_id)
            
            if task_data:
                task_data["status"] = status
                task_data["progress"] = progress
                if error:
                    task_data["error"] = error
                task_data["last_update"] = datetime.now().isoformat()
                
                return self.save_task(task_data)
            
            return False
        
        except Exception as e:
            logger.error(f"任务状态更新失败: {e}")
            return False
    
    def save_task_result(self, result_data: Dict) -> bool:
        """
        保存任务结果
        
        Args:
            result_data: 结果数据
        
        Returns:
            保存状态
        """
        try:
            task_id = result_data.get("task_id")
            
            # 保存结果数据
            result_file = os.path.join(self.results_dir, f"{task_id}.json")
            with open(result_file, "w", encoding="utf-8") as f:
                json.dump(result_data, f, ensure_ascii=False, indent=2)
            
            logger.info(f"任务结果已保存: {task_id}")
            return True
        
        except Exception as e:
            logger.error(f"任务结果保存失败: {e}")
            return False
    
    def get_task_result(self, task_id: str) -> Optional[Dict]:
        """
        获取任务结果
        
        Args:
            task_id: 任务ID
        
        Returns:
            结果数据
        """
        try:
            result_file = os.path.join(self.results_dir, f"{task_id}.json")
            
            if os.path.exists(result_file):
                with open(result_file, "r", encoding="utf-8") as f:
                    return json.load(f)
            
            return None
        
        except Exception as e:
            logger.error(f"获取任务结果失败: {e}")
            return None
    
    def _ensure_index_file(self, index_name: str):
        """
        确保索引文件存在
        
        Args:
            index_name: 索引文件名
        """
        index_file = os.path.join(self.data_dir, index_name)
        
        if not os.path.exists(index_file):
            with open(index_file, "w", encoding="utf-8") as f:
                json.dump({}, f)
    
    def _add_to_index(self, index_name: str, key: str, value: Dict):
        """
        添加到索引
        
        Args:
            index_name: 索引文件名
            key: 键
            value: 值
        """
        try:
            index_file = os.path.join(self.data_dir, index_name)
            
            # 读取现有索引
            if os.path.exists(index_file):
                with open(index_file, "r", encoding="utf-8") as f:
                    index = json.load(f)
            else:
                index = {}
            
            # 添加新项
            index[key] = {
                "id": key,
                "title": value.get("title", ""),
                "created_at": value.get("upload_time") or value.get("start_time"),
                "status": value.get("status", "")
            }
            
            # 保存索引
            with open(index_file, "w", encoding="utf-8") as f:
                json.dump(index, f, ensure_ascii=False, indent=2)
        
        except Exception as e:
            logger.error(f"索引添加失败: {e}")
    
    def delete_task(self, task_id: str) -> bool:
        """
        删除任务
        
        Args:
            task_id: 任务ID
        
        Returns:
            删除状态
        """
        try:
            # 删除任务文件
            task_file = os.path.join(self.tasks_dir, f"{task_id}.json")
            if os.path.exists(task_file):
                os.remove(task_file)
            
            # 删除结果文件
            result_file = os.path.join(self.results_dir, f"{task_id}.json")
            if os.path.exists(result_file):
                os.remove(result_file)
            
            # 从索引中删除
            self._remove_from_index("tasks_index.json", task_id)
            
            logger.info(f"任务已删除: {task_id}")
            return True
        
        except Exception as e:
            logger.error(f"任务删除失败: {e}")
            return False
    
    def _remove_from_index(self, index_name: str, key: str):
        """
        从索引中删除
        
        Args:
            index_name: 索引文件名
            key: 键
        """
        try:
            index_file = os.path.join(self.data_dir, index_name)
            
            if os.path.exists(index_file):
                with open(index_file, "r", encoding="utf-8") as f:
                    index = json.load(f)
                
                if key in index:
                    del index[key]
                
                with open(index_file, "w", encoding="utf-8") as f:
                    json.dump(index, f, ensure_ascii=False, indent=2)
        
        except Exception as e:
            logger.error(f"索引删除失败: {e}")


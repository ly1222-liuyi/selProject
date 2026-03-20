"""
进度追踪器 - 使用 Redis 存储索引任务状态
参考 Dify 的实现方式，提供详细的多阶段进度反馈
"""
import json
import logging
from typing import Optional, Dict, Any
from datetime import datetime, timedelta
import uuid

from app.schemas.indexing import (
    IndexingStage, 
    ProgressStatus, 
    ProgressTiming
)

logger = logging.getLogger(__name__)

# 状态缓存 TTL (24小时)
STATUS_TTL_SECONDS = 86400


class ProgressTracker:
    """
    进度追踪器
    使用 Redis 存储状态，支持 TTL 过期
    如果 Redis 不可用，回退到内存存储
    """
    
    def __init__(self, task_id: str, knowledge_base_id: str, redis_client=None):
        """
        初始化进度追踪器
        
        Args:
            task_id: 任务ID
            knowledge_base_id: 知识库ID
            redis_client: Redis客户端（可选）
        """
        self.task_id = task_id
        self.knowledge_base_id = knowledge_base_id
        self.redis = redis_client
        self.key = f"indexing:progress:{task_id}"
        
        # 内存备份存储
        self._memory_store: Dict[str, Any] = {}
    
    def _get_redis(self):
        """获取 Redis 客户端"""
        if self.redis:
            return self.redis
        
        # 尝试从全局获取
        try:
            from app.redis_client import get_redis_client
            return get_redis_client()
        except Exception:
            return None
    
    def _serialize(self, status: ProgressStatus) -> str:
        """序列化状态"""
        data = status.dict()
        # 处理 datetime 序列化
        if data.get('timing'):
            for key, value in data['timing'].items():
                if isinstance(value, datetime):
                    data['timing'][key] = value.isoformat()
        return json.dumps(data, ensure_ascii=False, default=str)
    
    def _deserialize(self, data: str) -> ProgressStatus:
        """反序列化状态"""
        parsed = json.loads(data)
        # 处理 datetime 反序列化
        if parsed.get('timing'):
            for key, value in parsed['timing'].items():
                if value and isinstance(value, str) and key != 'estimated_remaining_seconds':
                    try:
                        parsed['timing'][key] = datetime.fromisoformat(value)
                    except (ValueError, TypeError):
                        pass
        return ProgressStatus(**parsed)
    
    def initialize(self) -> ProgressStatus:
        """初始化任务状态"""
        status = ProgressStatus(
            task_id=self.task_id,
            knowledge_base_id=self.knowledge_base_id,
            status=IndexingStage.WAITING,
            stage_message="等待处理...",
            timing=ProgressTiming(started_at=datetime.now())
        )
        self._save(status)
        return status
    
    def _save(self, status: ProgressStatus) -> None:
        """保存状态"""
        redis = self._get_redis()
        data = self._serialize(status)
        
        if redis:
            try:
                redis.setex(self.key, STATUS_TTL_SECONDS, data)
                return
            except Exception as e:
                logger.warning(f"Redis 保存失败，使用内存存储: {e}")
        
        # 回退到内存存储
        self._memory_store[self.key] = data
        _global_memory_store[self.key] = data
    
    def update_stage(
        self, 
        stage: IndexingStage, 
        message: str = "",
        update_timing: bool = True
    ) -> None:
        """
        更新当前阶段
        
        Args:
            stage: 新阶段
            message: 阶段描述
            update_timing: 是否更新时间戳
        """
        status = self.get_status()
        status.status = stage
        status.stage_message = message or self._get_stage_message(stage)
        
        if update_timing:
            now = datetime.now()
            if stage == IndexingStage.PARSING:
                pass  # 开始解析
            elif stage == IndexingStage.CLEANING:
                status.timing.parsing_completed_at = now
            elif stage == IndexingStage.SPLITTING:
                status.timing.cleaning_completed_at = now
            elif stage == IndexingStage.INDEXING:
                status.timing.splitting_completed_at = now
            elif stage == IndexingStage.COMPLETED:
                status.timing.completed_at = now
            elif stage == IndexingStage.FAILED:
                status.timing.completed_at = now
        
        self._save(status)
        logger.info(f"任务 {self.task_id} 进入阶段: {stage.value} - {message}")
    
    def _get_stage_message(self, stage: IndexingStage) -> str:
        """获取阶段默认消息"""
        messages = {
            IndexingStage.WAITING: "等待处理...",
            IndexingStage.PARSING: "正在解析文档...",
            IndexingStage.CLEANING: "正在清洗文本...",
            IndexingStage.SPLITTING: "正在分段...",
            IndexingStage.INDEXING: "正在向量化...",
            IndexingStage.COMPLETED: "处理完成",
            IndexingStage.FAILED: "处理失败"
        }
        return messages.get(stage, "")
    
    def update_progress(
        self,
        processed_chunks: int,
        total_chunks: int,
        processed_documents: int = None,
        total_documents: int = None,
        current_item: str = ""
    ) -> None:
        """
        更新处理进度
        
        Args:
            processed_chunks: 已处理分段数
            total_chunks: 总分段数
            processed_documents: 已处理文档数
            total_documents: 总文档数
            current_item: 当前处理项描述
        """
        status = self.get_status()
        status.processed_chunks = processed_chunks
        status.total_chunks = total_chunks
        
        if processed_documents is not None:
            status.processed_documents = processed_documents
        if total_documents is not None:
            status.total_documents = total_documents
        
        # 计算百分比
        if total_chunks > 0:
            status.percentage = round((processed_chunks / total_chunks) * 100, 1)
        else:
            status.percentage = 0
        
        # 更新消息
        if current_item:
            status.stage_message = current_item
        else:
            status.stage_message = f"正在处理... ({processed_chunks}/{total_chunks})"
        
        # 估算剩余时间
        self._estimate_remaining_time(status)
        
        self._save(status)
    
    def _estimate_remaining_time(self, status: ProgressStatus) -> None:
        """估算剩余时间"""
        if not status.timing.started_at or status.processed_chunks == 0:
            return
        
        elapsed = (datetime.now() - status.timing.started_at).total_seconds()
        if elapsed > 0 and status.processed_chunks > 0:
            rate = status.processed_chunks / elapsed
            remaining = status.total_chunks - status.processed_chunks
            if rate > 0:
                status.timing.estimated_remaining_seconds = int(remaining / rate)
    
    def set_totals(self, total_documents: int, total_chunks: int = 0) -> None:
        """设置总数"""
        status = self.get_status()
        status.total_documents = total_documents
        status.total_chunks = total_chunks
        self._save(status)
    
    def set_error(self, error: str, stage: str = None) -> None:
        """
        记录错误
        
        Args:
            error: 错误信息
            stage: 失败阶段
        """
        status = self.get_status()
        status.status = IndexingStage.FAILED
        status.error = error
        status.error_stage = stage or status.status.value if isinstance(status.status, IndexingStage) else str(status.status)
        status.stage_message = f"处理失败: {error}"
        status.timing.completed_at = datetime.now()
        self._save(status)
        logger.error(f"任务 {self.task_id} 失败: {error}")
    
    def increment_failed(self, count: int = 1) -> None:
        """增加失败计数"""
        status = self.get_status()
        status.failed_chunks += count
        self._save(status)
    
    def get_status(self) -> ProgressStatus:
        """获取当前状态"""
        redis = self._get_redis()
        data = None
        
        if redis:
            try:
                data = redis.get(self.key)
            except Exception as e:
                logger.warning(f"Redis 读取失败: {e}")
        
        if not data:
            # 尝试从内存获取
            data = self._memory_store.get(self.key) or _global_memory_store.get(self.key)
        
        if data:
            if isinstance(data, bytes):
                data = data.decode('utf-8')
            return self._deserialize(data)
        
        # 返回默认状态
        return ProgressStatus(
            task_id=self.task_id,
            knowledge_base_id=self.knowledge_base_id,
            status=IndexingStage.WAITING,
            stage_message="等待处理..."
        )
    
    def complete(self, message: str = "处理完成") -> None:
        """标记任务完成"""
        status = self.get_status()
        status.status = IndexingStage.COMPLETED
        status.stage_message = message
        status.percentage = 100.0
        status.timing.completed_at = datetime.now()
        status.timing.estimated_remaining_seconds = 0
        # 注意：不要覆盖 processed_documents 和 failed_chunks，保留之前的值
        self._save(status)
        logger.info(f"任务 {self.task_id} 完成: {message}, processed_documents={status.processed_documents}, failed_chunks={status.failed_chunks}")


# 全局内存存储（作为 Redis 的备份）
_global_memory_store: Dict[str, str] = {}


def get_progress_tracker(task_id: str, knowledge_base_id: str) -> ProgressTracker:
    """获取进度追踪器实例"""
    return ProgressTracker(task_id, knowledge_base_id)


def generate_task_id() -> str:
    """生成任务ID"""
    return str(uuid.uuid4())


def get_task_status(task_id: str, knowledge_base_id: str = "") -> Optional[ProgressStatus]:
    """
    获取任务状态
    
    Args:
        task_id: 任务ID
        knowledge_base_id: 知识库ID（可选）
    
    Returns:
        ProgressStatus 或 None
    """
    tracker = ProgressTracker(task_id, knowledge_base_id)
    return tracker.get_status()

"""
索引任务相关的数据模型
参考 Dify 和 RAGFlow 的实现方式
"""
from enum import Enum
from typing import Optional, Dict, Any, List
from datetime import datetime
from pydantic import BaseModel, Field


class IndexingStage(str, Enum):
    """索引处理阶段"""
    WAITING = "waiting"      # 等待处理
    PARSING = "parsing"      # 解析文档
    CLEANING = "cleaning"    # 清洗文本
    SPLITTING = "splitting"  # 分段
    INDEXING = "indexing"    # 向量化
    COMPLETED = "completed"  # 完成
    FAILED = "failed"        # 失败


class IndexingConfig(BaseModel):
    """索引配置"""
    # 分段配置
    max_tokens: int = Field(default=500, description="每个分段的最大token数")
    overlap_tokens: int = Field(default=50, description="分段重叠的token数")
    
    # 清洗配置
    remove_extra_spaces: bool = Field(default=True, description="移除多余空格")
    remove_urls: bool = Field(default=False, description="移除URL")
    
    # 向量化配置
    batch_size: int = Field(default=32, description="批量处理大小")
    embedding_model: str = Field(default="bge-large-zh-v1.5", description="Embedding模型")
    xinference_url: str = Field(default="", description="Xinference服务地址")
    
    # 重试配置
    max_retries: int = Field(default=3, description="最大重试次数")
    retry_delay: int = Field(default=5, description="重试延迟(秒)")


class Chunk(BaseModel):
    """文档分段"""
    id: str = Field(description="分段ID")
    document_id: str = Field(description="所属文档ID")
    content: str = Field(description="分段内容")
    token_count: int = Field(description="Token数量")
    chunk_index: int = Field(description="分段索引")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="元数据")


class ProgressTiming(BaseModel):
    """处理时间信息"""
    started_at: Optional[datetime] = Field(default=None, description="开始时间")
    parsing_completed_at: Optional[datetime] = Field(default=None, description="解析完成时间")
    cleaning_completed_at: Optional[datetime] = Field(default=None, description="清洗完成时间")
    splitting_completed_at: Optional[datetime] = Field(default=None, description="分段完成时间")
    completed_at: Optional[datetime] = Field(default=None, description="完成时间")
    estimated_remaining_seconds: Optional[int] = Field(default=None, description="预估剩余时间(秒)")


class ProgressStatus(BaseModel):
    """进度状态"""
    task_id: str = Field(description="任务ID")
    knowledge_base_id: str = Field(description="知识库ID")
    status: IndexingStage = Field(default=IndexingStage.WAITING, description="当前状态")
    stage_message: str = Field(default="", description="阶段描述信息")
    
    # 进度信息
    total_documents: int = Field(default=0, description="总文档数")
    processed_documents: int = Field(default=0, description="已处理文档数")
    total_chunks: int = Field(default=0, description="总分段数")
    processed_chunks: int = Field(default=0, description="已处理分段数")
    failed_chunks: int = Field(default=0, description="失败分段数")
    percentage: float = Field(default=0.0, description="进度百分比")
    
    # 时间信息
    timing: ProgressTiming = Field(default_factory=ProgressTiming, description="时间信息")
    
    # 错误信息
    error: Optional[str] = Field(default=None, description="错误信息")
    error_stage: Optional[str] = Field(default=None, description="失败阶段")
    
    class Config:
        use_enum_values = True


class StartIndexingRequest(BaseModel):
    """启动索引请求"""
    document_ids: Optional[List[str]] = Field(default=None, description="指定文档ID列表，不传则处理全部")
    config: Optional[IndexingConfig] = Field(default=None, description="索引配置")


class StartIndexingResponse(BaseModel):
    """启动索引响应"""
    success: bool = Field(description="是否成功")
    task_id: str = Field(default="", description="任务ID")
    status: str = Field(default="", description="状态")
    total: int = Field(default=0, description="待处理文档数")
    message: str = Field(default="", description="消息")


class IndexingStatusResponse(BaseModel):
    """索引状态响应"""
    task_id: str
    status: str
    stage_message: str = ""
    progress: Dict[str, Any] = Field(default_factory=dict)
    timing: Dict[str, Any] = Field(default_factory=dict)
    error: Optional[str] = None
    error_stage: Optional[str] = None

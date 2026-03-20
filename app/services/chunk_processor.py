"""
文档分段处理器 - 参考 Dify 的分段实现
提供通用分段和父子分段两种模式
"""
import re
import logging
from typing import List, Optional, Dict, Any
from dataclasses import dataclass, field
import uuid

logger = logging.getLogger(__name__)


@dataclass
class Chunk:
    """文档分段"""
    id: str                           # 唯一标识符
    document_id: str                  # 所属文档ID
    content: str                      # 分段内容
    chunk_index: int                  # 分段索引
    total_chunks: int                 # 总分段数
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    # 父子模式专用
    parent_id: Optional[str] = None
    children_ids: List[str] = field(default_factory=list)
    is_parent: bool = False


@dataclass
class ChunkConfig:
    """通用分段配置"""
    segment_identifier: str = '\n\n'  # 分段标识符
    max_segment_length: int = 500     # 最大分段长度
    overlap_length: int = 50          # 重叠长度


@dataclass
class ParentChildConfig:
    """父子分段配置"""
    # 父分段设置
    parent_chunk_type: str = 'paragraph'  # paragraph, fulltext
    parent_segment_identifier: str = '\n\n'
    parent_max_length: int = 500
    
    # 子分段设置
    child_segment_identifier: str = '\n'
    child_max_length: int = 200
    child_overlap_length: int = 20


class ChunkProcessor:
    """
    文档分段处理器
    
    参考 Dify 的实现，支持两种分段模式：
    1. 通用模式 (General Mode): 将文档分割成独立的块
    2. 父子模式 (Parent-Child Mode): 使用两层结构，父块提供上下文，子块用于精确检索
    """
    
    def __init__(self):
        pass
    
    def chunk_general(
        self,
        text: str,
        document_id: str,
        config: Optional[ChunkConfig] = None,
        metadata: Optional[Dict[str, Any]] = None
    ) -> List[Chunk]:
        """
        通用分段模式
        
        流程：
        1. 按分段标识符分割文本
        2. 对超长分段进行二次分割
        3. 在相邻分段之间保留重叠内容
        
        Args:
            text: 要分段的文本
            document_id: 文档ID
            config: 分段配置
            metadata: 附加元数据
        
        Returns:
            分段列表
        """
        if not text or not text.strip():
            return []
        
        cfg = config or ChunkConfig()
        meta = metadata or {}
        
        # 转换分段标识符
        identifier = cfg.segment_identifier
        if identifier == '\\n\\n':
            identifier = '\n\n'
        elif identifier == '\\n':
            identifier = '\n'
        
        # 1. 按分段标识符分割
        segments = [s.strip() for s in text.split(identifier) if s.strip()]
        
        # 2. 按最大长度进一步分割
        text_chunks = []
        for seg in segments:
            if len(seg) <= cfg.max_segment_length:
                text_chunks.append(seg)
            else:
                # 需要进一步分割，使用滑动窗口
                text_chunks.extend(
                    self._split_by_length(seg, cfg.max_segment_length, cfg.overlap_length)
                )
        
        # 3. 过滤空分段
        text_chunks = [chunk for chunk in text_chunks if chunk.strip()]
        
        # 4. 创建 Chunk 对象
        total_chunks = len(text_chunks)
        chunks = []
        
        for i, chunk_text in enumerate(text_chunks):
            chunk_id = f"{document_id}_{i}"
            chunk = Chunk(
                id=chunk_id,
                document_id=document_id,
                content=chunk_text,
                chunk_index=i,
                total_chunks=total_chunks,
                metadata={
                    **meta,
                    'document_id': document_id,
                    'chunk_index': i,
                    'total_chunks': total_chunks
                }
            )
            chunks.append(chunk)
        
        logger.info(f"通用分段完成: 文档 {document_id} -> {total_chunks} 个分段")
        return chunks
    
    def chunk_parent_child(
        self,
        text: str,
        document_id: str,
        config: Optional[ParentChildConfig] = None,
        metadata: Optional[Dict[str, Any]] = None
    ) -> List[Chunk]:
        """
        父子分段模式
        
        创建两层结构：
        - 父分段: 较大的文本单元（段落或全文），提供上下文
        - 子分段: 较小的文本单元（句子），用于精确检索
        
        检索时先搜索子分段，再返回对应的父分段作为上下文
        
        Args:
            text: 要分段的文本
            document_id: 文档ID
            config: 父子分段配置
            metadata: 附加元数据
        
        Returns:
            分段列表（包含父分段和子分段）
        """
        if not text or not text.strip():
            return []
        
        cfg = config or ParentChildConfig()
        meta = metadata or {}
        
        chunks = []
        
        # 1. 创建父分段
        if cfg.parent_chunk_type == 'fulltext':
            # 全文作为一个父分段
            parent_texts = [text.strip()]
        else:
            # 按段落分割
            parent_identifier = cfg.parent_segment_identifier
            if parent_identifier == '\\n\\n':
                parent_identifier = '\n\n'
            elif parent_identifier == '\\n':
                parent_identifier = '\n'
            
            parent_texts = [s.strip() for s in text.split(parent_identifier) if s.strip()]
            
            # 对超长父分段进行分割
            split_parents = []
            for pt in parent_texts:
                if len(pt) <= cfg.parent_max_length:
                    split_parents.append(pt)
                else:
                    split_parents.extend(
                        self._split_by_length(pt, cfg.parent_max_length, 0)
                    )
            parent_texts = split_parents
        
        # 2. 为每个父分段创建子分段
        parent_index = 0
        child_global_index = 0
        
        for parent_text in parent_texts:
            if not parent_text.strip():
                continue
            
            parent_id = f"{document_id}_p{parent_index}"
            
            # 创建父分段
            parent_chunk = Chunk(
                id=parent_id,
                document_id=document_id,
                content=parent_text,
                chunk_index=parent_index,
                total_chunks=len(parent_texts),
                metadata={
                    **meta,
                    'document_id': document_id,
                    'chunk_index': parent_index,
                    'is_parent': True
                },
                is_parent=True,
                children_ids=[]
            )
            
            # 创建子分段
            child_identifier = cfg.child_segment_identifier
            if child_identifier == '\\n\\n':
                child_identifier = '\n\n'
            elif child_identifier == '\\n':
                child_identifier = '\n'
            
            child_texts = [s.strip() for s in parent_text.split(child_identifier) if s.strip()]
            
            # 对超长子分段进行分割
            split_children = []
            for ct in child_texts:
                if len(ct) <= cfg.child_max_length:
                    split_children.append(ct)
                else:
                    split_children.extend(
                        self._split_by_length(ct, cfg.child_max_length, cfg.child_overlap_length)
                    )
            child_texts = [c for c in split_children if c.strip()]
            
            # 创建子分段对象
            for child_index, child_text in enumerate(child_texts):
                child_id = f"{document_id}_p{parent_index}_c{child_index}"
                
                child_chunk = Chunk(
                    id=child_id,
                    document_id=document_id,
                    content=child_text,
                    chunk_index=child_global_index,
                    total_chunks=0,  # 稍后更新
                    metadata={
                        **meta,
                        'document_id': document_id,
                        'chunk_index': child_global_index,
                        'parent_id': parent_id,
                        'is_child': True
                    },
                    parent_id=parent_id,
                    is_parent=False
                )
                
                parent_chunk.children_ids.append(child_id)
                chunks.append(child_chunk)
                child_global_index += 1
            
            chunks.append(parent_chunk)
            parent_index += 1
        
        # 更新子分段的 total_chunks
        total_children = sum(1 for c in chunks if not c.is_parent)
        for chunk in chunks:
            if not chunk.is_parent:
                chunk.total_chunks = total_children
        
        logger.info(f"父子分段完成: 文档 {document_id} -> {parent_index} 个父分段, {total_children} 个子分段")
        return chunks
    
    def _split_by_length(
        self,
        text: str,
        max_length: int,
        overlap_length: int
    ) -> List[str]:
        """
        按最大长度分割文本，使用滑动窗口保留重叠
        
        Args:
            text: 要分割的文本
            max_length: 最大长度
            overlap_length: 重叠长度
        
        Returns:
            分割后的文本列表
        """
        if len(text) <= max_length:
            return [text]
        
        chunks = []
        start = 0
        
        while start < len(text):
            end = min(start + max_length, len(text))
            chunk = text[start:end].strip()
            
            if chunk:
                chunks.append(chunk)
            
            # 计算下一个起始位置
            if end >= len(text):
                break
            
            start = end - overlap_length
            if start >= len(text) - overlap_length:
                break
        
        return chunks


# 便捷函数
def chunk_text(
    text: str,
    document_id: str,
    segment_identifier: str = '\n\n',
    max_segment_length: int = 500,
    overlap_length: int = 50,
    metadata: Optional[Dict[str, Any]] = None
) -> List[Chunk]:
    """
    分段文本的便捷函数
    
    Args:
        text: 要分段的文本
        document_id: 文档ID
        segment_identifier: 分段标识符
        max_segment_length: 最大分段长度
        overlap_length: 重叠长度
        metadata: 附加元数据
    
    Returns:
        分段列表
    """
    config = ChunkConfig(
        segment_identifier=segment_identifier,
        max_segment_length=max_segment_length,
        overlap_length=overlap_length
    )
    processor = ChunkProcessor()
    return processor.chunk_general(text, document_id, config, metadata)

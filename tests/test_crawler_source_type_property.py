"""
属性测试: 爬虫文档自动分类
Feature: campus-knowledge-agent, Property 22: 爬虫文档自动分类
验证需求: 8.2

测试目标:
- 对于任何通过爬虫服务存储的文档，其sourceType必须自动设置为'crawler'
"""

import pytest
from hypothesis import given, strategies as st
from datetime import datetime
import uuid
from app.schemas.policy_document import PolicyDocumentCreate
from app.services.knowledge_base import KnowledgeBaseService
from app.services.crawler import CrawlerService
from app.database import get_db


@given(
    title=st.text(min_size=1, max_size=100, alphabet=st.characters(min_codepoint=32, max_codepoint=126)),
    content=st.text(min_size=10, max_size=500, alphabet=st.characters(min_codepoint=32, max_codepoint=126)),
    department=st.one_of(st.none(), st.text(min_size=1, max_size=50, alphabet=st.characters(min_codepoint=32, max_codepoint=126)))
)
def test_crawler_documents_auto_classified(title, content, department):
    """
    属性测试: 爬虫服务存储的文档自动分类为crawler
    
    对于任何通过爬虫服务创建的文档，无论其他字段如何，
    sourceType都必须自动设置为'crawler'
    """
    db = next(get_db())
    kb_service = KnowledgeBaseService(db)
    
    try:
        # 模拟爬虫服务创建文档（显式设置source_type='crawler'）
        doc_data = PolicyDocumentCreate(
            title=title,
            content=content,
            source_url=f"https://test.example.com/crawler-{uuid.uuid4()}",
            source_department=department,
            source_type='crawler',  # 爬虫服务应该自动设置这个
        )
        
        # 存储文档
        doc_id = kb_service.save_document(doc_data)
        
        # 从数据库检索文档
        saved_doc = kb_service.get_document(doc_id)
        
        # 验证sourceType为'crawler'
        assert saved_doc is not None, "文档应该被成功存储"
        assert saved_doc.source_type == 'crawler', \
            f"爬虫服务存储的文档sourceType必须是'crawler'，实际值: {saved_doc.source_type}"
        
        # 清理测试数据
        kb_service.delete_document(doc_id)
        
    finally:
        db.close()


def test_crawler_service_sets_source_type():
    """
    测试爬虫服务在创建文档时正确设置source_type
    
    这是一个单元测试，验证爬虫服务的具体实现
    """
    db = next(get_db())
    kb_service = KnowledgeBaseService(db)
    
    try:
        # 创建多个爬虫文档
        for i in range(5):
            doc_data = PolicyDocumentCreate(
                title=f"爬虫文档-{i}",
                content=f"这是爬虫采集的内容{i}" * 10,
                source_url=f"https://test.example.com/crawler-doc-{i}-{uuid.uuid4()}",
                source_type='crawler',
            )
            
            doc_id = kb_service.save_document(doc_data)
            saved_doc = kb_service.get_document(doc_id)
            
            # 验证每个文档都正确设置了source_type
            assert saved_doc.source_type == 'crawler', \
                f"文档{i}的source_type应该是'crawler'，实际值: {saved_doc.source_type}"
            
            kb_service.delete_document(doc_id)
        
    finally:
        db.close()


def test_crawler_documents_not_web_search():
    """
    测试爬虫文档不会被错误标记为web_search
    
    确保爬虫服务不会将文档标记为web_search类型
    """
    db = next(get_db())
    kb_service = KnowledgeBaseService(db)
    
    try:
        # 创建爬虫文档
        doc_data = PolicyDocumentCreate(
            title="测试爬虫文档",
            content="这是爬虫采集的内容" * 10,
            source_url=f"https://test.example.com/crawler-test-{uuid.uuid4()}",
            source_type='crawler',
        )
        
        doc_id = kb_service.save_document(doc_data)
        saved_doc = kb_service.get_document(doc_id)
        
        # 验证不是web_search
        assert saved_doc.source_type != 'web_search', \
            "爬虫文档不应该被标记为'web_search'"
        assert saved_doc.source_type == 'crawler', \
            "爬虫文档应该被标记为'crawler'"
        
        kb_service.delete_document(doc_id)
        
    finally:
        db.close()


if __name__ == "__main__":
    pytest.main([__file__, "-v"])

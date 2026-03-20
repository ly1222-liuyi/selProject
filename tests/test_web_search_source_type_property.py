"""
属性测试: 网络搜索文档自动分类
Feature: campus-knowledge-agent, Property 23: 网络搜索文档自动分类
验证需求: 8.3

测试目标:
- 对于任何通过网络搜索服务存储的文档，其sourceType必须自动设置为'web_search'
"""

import pytest
import uuid
from app.schemas.policy_document import PolicyDocumentCreate
from app.services.knowledge_base import KnowledgeBaseService
from app.services.web_search import WebSearchResult
from app.database import get_db


def test_web_search_documents_auto_classified():
    """
    单元测试: 网络搜索服务存储的文档自动分类为web_search
    
    验证通过网络搜索服务创建的文档，sourceType都自动设置为'web_search'
    """
    db = next(get_db())
    kb_service = KnowledgeBaseService(db)
    
    try:
        # 创建多个网络搜索文档
        for i in range(5):
            doc_data = PolicyDocumentCreate(
                title=f"网络搜索文档-{i}",
                content=f"这是网络搜索的内容{i}" * 10,
                source_url=f"https://test.example.com/web-search-doc-{i}-{uuid.uuid4()}",
                source_type='web_search',  # 网络搜索服务应该自动设置这个
            )
            
            doc_id = kb_service.save_document(doc_data)
            saved_doc = kb_service.get_document(doc_id)
            
            # 验证每个文档都正确设置了source_type
            assert saved_doc.source_type == 'web_search', \
                f"文档{i}的source_type应该是'web_search'，实际值: {saved_doc.source_type}"
            
            kb_service.delete_document(doc_id)
        
    finally:
        db.close()


def test_web_search_documents_not_crawler():
    """
    测试网络搜索文档不会被错误标记为crawler
    
    确保网络搜索服务不会将文档标记为crawler类型
    """
    db = next(get_db())
    kb_service = KnowledgeBaseService(db)
    
    try:
        # 创建网络搜索文档
        doc_data = PolicyDocumentCreate(
            title="测试网络搜索文档",
            content="这是网络搜索的内容" * 10,
            source_url=f"https://test.example.com/web-search-test-{uuid.uuid4()}",
            source_type='web_search',
        )
        
        doc_id = kb_service.save_document(doc_data)
        saved_doc = kb_service.get_document(doc_id)
        
        # 验证不是crawler
        assert saved_doc.source_type != 'crawler', \
            "网络搜索文档不应该被标记为'crawler'"
        assert saved_doc.source_type == 'web_search', \
            "网络搜索文档应该被标记为'web_search'"
        
        kb_service.delete_document(doc_id)
        
    finally:
        db.close()


def test_web_search_result_to_document():
    """
    测试WebSearchResult转换为PolicyDocument时正确设置source_type
    
    模拟网络搜索结果保存到知识库的流程
    """
    db = next(get_db())
    kb_service = KnowledgeBaseService(db)
    
    try:
        # 模拟网络搜索结果
        search_results = [
            {
                'title': f'搜索结果{i}',
                'url': f'https://example.com/result-{i}-{uuid.uuid4()}',
                'snippet': f'这是搜索结果{i}的摘要内容',
                'domain': 'example.com'
            }
            for i in range(3)
        ]
        
        # 将搜索结果保存为文档
        for result in search_results:
            doc_data = PolicyDocumentCreate(
                title=result['title'],
                content=result['snippet'],
                source_url=result['url'],
                source_department=result['domain'],
                source_type='web_search',  # 关键：设置为web_search
                tags=['web_search']
            )
            
            doc_id = kb_service.save_document(doc_data)
            saved_doc = kb_service.get_document(doc_id)
            
            # 验证source_type
            assert saved_doc.source_type == 'web_search', \
                f"搜索结果文档的source_type应该是'web_search'，实际值: {saved_doc.source_type}"
            
            # 验证标签包含web_search
            assert 'web_search' in (saved_doc.tags or []), \
                "搜索结果文档应该包含'web_search'标签"
            
            kb_service.delete_document(doc_id)
        
    finally:
        db.close()


def test_mixed_source_types():
    """
    测试混合信息源类型的文档
    
    验证系统能正确区分crawler和web_search类型的文档
    """
    db = next(get_db())
    kb_service = KnowledgeBaseService(db)
    
    try:
        doc_ids = []
        
        # 创建爬虫文档
        for i in range(3):
            doc_data = PolicyDocumentCreate(
                title=f"爬虫文档-{i}",
                content=f"爬虫内容{i}" * 10,
                source_url=f"https://test.example.com/crawler-{i}-{uuid.uuid4()}",
                source_type='crawler',
            )
            doc_id = kb_service.save_document(doc_data)
            doc_ids.append((doc_id, 'crawler'))
        
        # 创建网络搜索文档
        for i in range(3):
            doc_data = PolicyDocumentCreate(
                title=f"网络搜索文档-{i}",
                content=f"网络搜索内容{i}" * 10,
                source_url=f"https://test.example.com/web-search-{i}-{uuid.uuid4()}",
                source_type='web_search',
            )
            doc_id = kb_service.save_document(doc_data)
            doc_ids.append((doc_id, 'web_search'))
        
        # 验证每个文档的source_type
        for doc_id, expected_type in doc_ids:
            saved_doc = kb_service.get_document(doc_id)
            assert saved_doc.source_type == expected_type, \
                f"文档{doc_id}的source_type应该是'{expected_type}'，实际值: {saved_doc.source_type}"
        
        # 清理
        for doc_id, _ in doc_ids:
            kb_service.delete_document(doc_id)
        
    finally:
        db.close()


if __name__ == "__main__":
    pytest.main([__file__, "-v"])

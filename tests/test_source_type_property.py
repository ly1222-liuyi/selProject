"""
属性测试: 信息源类型标记完整性
Feature: campus-knowledge-agent, Property 21: 信息源类型标记完整性
验证需求: 8.1

测试目标:
- 对于任何存储到知识库的政策文档，必须包含有效的信息源类型标记（'crawler'或'web_search'），不能为空或未定义
"""

import pytest
from datetime import datetime
import uuid
from app.models.policy_document import PolicyDocument
from app.schemas.policy_document import PolicyDocumentCreate
from app.services.knowledge_base import KnowledgeBaseService
from app.database import get_db


def test_source_type_field_exists():
    """测试PolicyDocument模型包含source_type字段"""
    # 验证模型有source_type字段
    assert hasattr(PolicyDocument, 'source_type'), "PolicyDocument模型必须包含source_type字段"


def test_source_type_default_value():
    """测试source_type的默认值"""
    db = next(get_db())
    kb_service = KnowledgeBaseService(db)
    
    try:
        # 创建文档但不指定source_type
        doc_data = {
            "title": "测试文档-默认值",
            "content": "这是测试内容" * 10,
            "source_url": f"https://test.example.com/doc-default-{uuid.uuid4()}",
        }
        doc_create = PolicyDocumentCreate(**doc_data)
        
        # 验证默认值为'crawler'
        assert doc_create.source_type == 'crawler', "默认source_type应该是'crawler'"
        
        # 存储并验证
        doc_id = kb_service.save_document(doc_create)
        saved_doc = kb_service.get_document(doc_id)
        
        assert saved_doc.source_type == 'crawler', "存储后的默认source_type应该是'crawler'"
        
        # 清理
        kb_service.delete_document(doc_id)
        
    finally:
        db.close()


def test_source_type_crawler():
    """测试source_type设置为crawler"""
    db = next(get_db())
    kb_service = KnowledgeBaseService(db)
    
    try:
        doc_data = {
            "title": "测试文档-爬虫",
            "content": "这是爬虫采集的内容" * 10,
            "source_url": f"https://test.example.com/doc-crawler-{uuid.uuid4()}",
            "source_type": "crawler",
        }
        doc_create = PolicyDocumentCreate(**doc_data)
        
        assert doc_create.source_type == 'crawler'
        
        doc_id = kb_service.save_document(doc_create)
        saved_doc = kb_service.get_document(doc_id)
        
        assert saved_doc.source_type == 'crawler', "存储的文档source_type应该是'crawler'"
        
        kb_service.delete_document(doc_id)
        
    finally:
        db.close()


def test_source_type_web_search():
    """测试source_type设置为web_search"""
    db = next(get_db())
    kb_service = KnowledgeBaseService(db)
    
    try:
        doc_data = {
            "title": "测试文档-网络搜索",
            "content": "这是网络搜索的内容" * 10,
            "source_url": f"https://test.example.com/doc-websearch-{uuid.uuid4()}",
            "source_type": "web_search",
        }
        doc_create = PolicyDocumentCreate(**doc_data)
        
        assert doc_create.source_type == 'web_search'
        
        doc_id = kb_service.save_document(doc_create)
        saved_doc = kb_service.get_document(doc_id)
        
        assert saved_doc.source_type == 'web_search', "存储的文档source_type应该是'web_search'"
        
        kb_service.delete_document(doc_id)
        
    finally:
        db.close()


def test_source_type_validation():
    """测试source_type的验证逻辑"""
    # 测试无效的source_type值
    invalid_types = ['invalid', 'crawl', 'search', '']
    
    for invalid_type in invalid_types:
        with pytest.raises(ValueError):
            doc_data = {
                "title": "测试文档",
                "content": "这是测试内容" * 10,
                "source_url": f"https://test.example.com/doc_invalid_{uuid.uuid4()}",
                "source_type": invalid_type,
            }
            PolicyDocumentCreate(**doc_data)


def test_source_type_not_none():
    """测试source_type不能为None"""
    db = next(get_db())
    kb_service = KnowledgeBaseService(db)
    
    try:
        # 创建多个文档测试
        for i in range(5):
            doc_data = {
                "title": f"测试文档-{i}",
                "content": f"这是测试内容{i}" * 10,
                "source_url": f"https://test.example.com/doc-{i}-{uuid.uuid4()}",
                "source_type": "crawler" if i % 2 == 0 else "web_search",
            }
            doc_create = PolicyDocumentCreate(**doc_data)
            
            # 验证schema中source_type字段存在且有效
            assert hasattr(doc_create, 'source_type'), "文档必须包含source_type字段"
            assert doc_create.source_type in ['crawler', 'web_search'], \
                f"source_type必须是'crawler'或'web_search'，实际值: {doc_create.source_type}"
            
            # 存储文档
            doc_id = kb_service.save_document(doc_create)
            
            # 从数据库检索文档
            saved_doc = kb_service.get_document(doc_id)
            
            # 验证存储后的文档包含有效的source_type
            assert saved_doc is not None, "文档应该被成功存储"
            assert hasattr(saved_doc, 'source_type'), "存储的文档必须包含source_type字段"
            assert saved_doc.source_type is not None, "source_type不能为None"
            assert saved_doc.source_type != "", "source_type不能为空字符串"
            assert saved_doc.source_type in ['crawler', 'web_search'], \
                f"存储的文档source_type必须是'crawler'或'web_search'，实际值: {saved_doc.source_type}"
            
            # 清理测试数据
            kb_service.delete_document(doc_id)
        
    finally:
        db.close()


if __name__ == "__main__":
    pytest.main([__file__, "-v"])

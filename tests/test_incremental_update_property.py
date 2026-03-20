"""
增量更新属性测试
Feature: campus-knowledge-agent, Property 15: 增量更新一致性
验证需求: 5.2

使用Hypothesis进行基于属性的测试
"""

import pytest
from hypothesis import given, strategies as st, settings, HealthCheck
from datetime import datetime
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from uuid import uuid4

from app.database import Base
from app.models.policy_document import PolicyDocument
from app.services.knowledge_base import KnowledgeBaseService
from app.schemas.policy_document import PolicyDocumentCreate


# ============================================================================
# 测试数据库设置
# ============================================================================

@pytest.fixture(scope="function")
def test_db():
    """创建测试数据库"""
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(bind=engine)
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    session = TestingSessionLocal()
    yield session
    session.close()
    Base.metadata.drop_all(bind=engine)


@pytest.fixture(scope="function")
def kb_service(test_db):
    """创建知识库服务实例"""
    return KnowledgeBaseService(test_db)


# ============================================================================
# 数据生成策略
# ============================================================================

@st.composite
def document_strategy(draw):
    """生成文档数据"""
    title = draw(st.text(min_size=1, max_size=100))
    content = draw(st.text(min_size=1, max_size=1000))
    url = f"https://example.edu/doc/{uuid4()}"
    
    return PolicyDocumentCreate(
        title=title,
        content=content,
        source_url=url,
        publish_date=datetime(2024, 1, 1)
    )


# ============================================================================
# 属性测试
# ============================================================================

class TestIncrementalUpdateProperty:
    """
    测试增量更新一致性
    Feature: campus-knowledge-agent, Property 15: 增量更新一致性
    """
    
    @given(document_strategy())
    @settings(max_examples=100, deadline=None, suppress_health_check=[HealthCheck.function_scoped_fixture])
    def test_same_url_updates_existing_document(self, kb_service, doc_data):
        """
        属性 15: 增量更新一致性
        对于任何已存在的URL，再次保存应该更新而不是创建新文档
        
        验证需求: 5.2
        """
        # 第一次保存
        doc_id_1 = kb_service.save_document(doc_data)
        
        # 修改内容
        doc_data.content = doc_data.content + " UPDATED"
        
        # 使用batch_save_documents进行增量更新
        doc_ids = kb_service.batch_save_documents([doc_data])
        
        # 验证返回的是同一个ID
        assert len(doc_ids) == 1
        assert doc_ids[0] == doc_id_1, "相同URL应该更新现有文档而不是创建新文档"
        
        # 验证内容已更新
        from uuid import UUID
        updated_doc = kb_service.get_document(UUID(doc_id_1))
        assert "UPDATED" in updated_doc.content, "文档内容应该被更新"
    
    @given(document_strategy())
    @settings(max_examples=100, deadline=None, suppress_health_check=[HealthCheck.function_scoped_fixture])
    def test_different_url_creates_new_document(self, kb_service, doc_data):
        """
        测试不同URL创建新文档
        """
        # 第一次保存
        doc_id_1 = kb_service.save_document(doc_data)
        
        # 修改URL
        doc_data.source_url = f"https://example.edu/doc/{uuid4()}"
        
        # 保存
        doc_id_2 = kb_service.save_document(doc_data)
        
        # 验证创建了新文档
        assert doc_id_1 != doc_id_2, "不同URL应该创建新文档"
    
    @given(st.lists(document_strategy(), min_size=2, max_size=5))
    @settings(max_examples=50, deadline=None, suppress_health_check=[HealthCheck.function_scoped_fixture])
    def test_batch_update_preserves_document_count(self, kb_service, docs_data):
        """
        测试批量更新保持文档数量
        """
        # 确保URL唯一
        for i, doc in enumerate(docs_data):
            doc.source_url = f"https://example.edu/doc/batch_{i}"
        
        # 第一次批量保存
        doc_ids_1 = kb_service.batch_save_documents(docs_data)
        initial_count = len(doc_ids_1)
        
        # 修改内容
        for doc in docs_data:
            doc.content = doc.content + " UPDATED"
        
        # 第二次批量保存（应该更新）
        doc_ids_2 = kb_service.batch_save_documents(docs_data)
        
        # 验证文档数量不变
        assert len(doc_ids_2) == initial_count, "批量更新不应该改变文档数量"
        
        # 验证ID相同
        assert set(doc_ids_1) == set(doc_ids_2), "批量更新应该返回相同的文档ID"
    
    @given(document_strategy())
    @settings(max_examples=50, deadline=None, suppress_health_check=[HealthCheck.function_scoped_fixture])
    def test_content_hash_updates_on_content_change(self, kb_service, doc_data):
        """
        测试内容变化时哈希值更新
        """
        # 第一次保存
        doc_id = kb_service.save_document(doc_data)
        
        from uuid import UUID
        doc_1 = kb_service.get_document(UUID(doc_id))
        hash_1 = doc_1.content_hash
        
        # 修改内容
        doc_data.content = doc_data.content + " CHANGED"
        
        # 更新
        kb_service.batch_save_documents([doc_data])
        
        # 获取更新后的文档
        doc_2 = kb_service.get_document(UUID(doc_id))
        hash_2 = doc_2.content_hash
        
        # 验证哈希值已更新
        assert hash_1 != hash_2, "内容变化时哈希值应该更新"


class TestIncrementalUpdateEdgeCases:
    """测试增量更新的边缘情况"""
    
    def test_update_with_same_content(self, kb_service):
        """测试相同内容的更新"""
        doc = PolicyDocumentCreate(
            title="Test Document",
            content="Same content",
            source_url="https://example.edu/same",
            publish_date=datetime(2024, 1, 1)
        )
        
        # 第一次保存
        doc_id_1 = kb_service.save_document(doc)
        
        # 使用相同内容再次保存
        doc_ids = kb_service.batch_save_documents([doc])
        
        # 验证返回相同ID
        assert len(doc_ids) == 1
        assert doc_ids[0] == doc_id_1
    
    def test_update_only_title(self, kb_service):
        """测试只更新标题"""
        doc = PolicyDocumentCreate(
            title="Original Title",
            content="Content",
            source_url="https://example.edu/title",
            publish_date=datetime(2024, 1, 1)
        )
        
        doc_id = kb_service.save_document(doc)
        
        # 只修改标题
        doc.title = "Updated Title"
        kb_service.batch_save_documents([doc])
        
        # 验证标题已更新
        from uuid import UUID
        updated_doc = kb_service.get_document(UUID(doc_id))
        assert updated_doc.title == "Updated Title"
        assert updated_doc.content == "Content"
    
    def test_update_with_none_publish_date(self, kb_service):
        """测试更新时发布日期为None"""
        doc = PolicyDocumentCreate(
            title="Test",
            content="Content",
            source_url="https://example.edu/nodate",
            publish_date=datetime(2024, 1, 1)
        )
        
        doc_id = kb_service.save_document(doc)
        
        # 更新时设置发布日期为None
        doc.publish_date = None
        kb_service.batch_save_documents([doc])
        
        # 验证更新成功
        from uuid import UUID
        updated_doc = kb_service.get_document(UUID(doc_id))
        assert updated_doc.publish_date is None


class TestUpdateConsistency:
    """测试更新的一致性"""
    
    @given(document_strategy())
    @settings(max_examples=50, deadline=None, suppress_health_check=[HealthCheck.function_scoped_fixture])
    def test_multiple_updates_idempotent(self, kb_service, doc_data):
        """
        测试多次更新的幂等性
        """
        # 第一次保存
        doc_id = kb_service.save_document(doc_data)
        
        # 修改内容
        doc_data.content = "Final content"
        
        # 多次更新
        kb_service.batch_save_documents([doc_data])
        kb_service.batch_save_documents([doc_data])
        kb_service.batch_save_documents([doc_data])
        
        # 验证只有一个文档
        from uuid import UUID
        doc = kb_service.get_document(UUID(doc_id))
        assert doc.content == "Final content"
        
        # 验证数据库中只有一个文档
        all_docs = kb_service.db.query(PolicyDocument).filter(
            PolicyDocument.source_url == doc_data.source_url
        ).all()
        assert len(all_docs) == 1, "多次更新不应该创建重复文档"
    
    @given(document_strategy())
    @settings(max_examples=50, deadline=None, suppress_health_check=[HealthCheck.function_scoped_fixture])
    def test_update_preserves_id(self, kb_service, doc_data):
        """
        测试更新保持文档ID不变
        """
        # 第一次保存
        doc_id_1 = kb_service.save_document(doc_data)
        
        # 多次更新
        for i in range(5):
            doc_data.content = f"Content version {i}"
            doc_ids = kb_service.batch_save_documents([doc_data])
            assert doc_ids[0] == doc_id_1, f"第{i+1}次更新应该保持相同ID"


class TestUpdateTimestamps:
    """测试更新时间戳"""
    
    def test_last_update_date_changes(self, kb_service):
        """测试最后更新时间会变化"""
        import time
        
        doc = PolicyDocumentCreate(
            title="Test",
            content="Original",
            source_url="https://example.edu/timestamp",
            publish_date=datetime(2024, 1, 1)
        )
        
        doc_id = kb_service.save_document(doc)
        
        from uuid import UUID
        doc_1 = kb_service.get_document(UUID(doc_id))
        time_1 = doc_1.last_update_date
        
        # 等待一小段时间
        time.sleep(0.1)
        
        # 更新
        doc.content = "Updated"
        kb_service.batch_save_documents([doc])
        
        doc_2 = kb_service.get_document(UUID(doc_id))
        time_2 = doc_2.last_update_date
        
        # 验证时间戳已更新
        assert time_2 > time_1, "更新后的时间戳应该晚于原始时间戳"
    
    def test_crawl_date_preserved(self, kb_service):
        """测试爬取日期保持不变"""
        doc = PolicyDocumentCreate(
            title="Test",
            content="Original",
            source_url="https://example.edu/crawldate",
            publish_date=datetime(2024, 1, 1)
        )
        
        doc_id = kb_service.save_document(doc)
        
        from uuid import UUID
        doc_1 = kb_service.get_document(UUID(doc_id))
        crawl_date_1 = doc_1.crawl_date
        
        # 更新
        doc.content = "Updated"
        kb_service.batch_save_documents([doc])
        
        doc_2 = kb_service.get_document(UUID(doc_id))
        crawl_date_2 = doc_2.crawl_date
        
        # 验证爬取日期不变
        assert crawl_date_1 == crawl_date_2, "更新时爬取日期应该保持不变"

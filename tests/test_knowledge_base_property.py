"""
知识库服务属性测试
Feature: campus-knowledge-agent, Property 3: 文档存储往返一致性
验证需求: 1.4

使用Hypothesis进行基于属性的测试
"""

import pytest
from hypothesis import given, strategies as st, settings, assume, HealthCheck
from datetime import datetime, timedelta
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.database import Base
from app.models.policy_document import PolicyDocument
from app.services.knowledge_base import KnowledgeBaseService
from app.schemas.policy_document import PolicyDocumentCreate, PolicyDocumentUpdate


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
def policy_document_create_strategy(draw):
    """生成PolicyDocumentCreate数据"""
    import uuid
    title = draw(st.text(min_size=1, max_size=100))
    content = draw(st.text(min_size=1, max_size=1000))
    summary = draw(st.one_of(st.none(), st.text(max_size=200)))
    
    # 生成唯一的URL (添加UUID确保唯一性)
    domain = draw(st.text(min_size=3, max_size=20, alphabet=st.characters(whitelist_categories=('Ll', 'Nd'))))
    path = draw(st.text(min_size=1, max_size=50, alphabet=st.characters(whitelist_categories=('Ll', 'Nd', 'Pd'))))
    unique_id = str(uuid.uuid4())
    source_url = f"https://{domain}.edu/{path}/{unique_id}"
    
    source_department = draw(st.one_of(st.none(), st.text(max_size=50)))
    
    # 生成合理的日期
    base_date = datetime(2020, 1, 1)
    days_offset = draw(st.integers(min_value=0, max_value=1000))
    publish_date = base_date + timedelta(days=days_offset)
    
    tags = draw(st.one_of(st.none(), st.lists(st.text(min_size=1, max_size=20), max_size=5)))
    
    return PolicyDocumentCreate(
        title=title,
        content=content,
        summary=summary,
        source_url=source_url,
        source_department=source_department,
        publish_date=publish_date,
        tags=tags,
        metadata={}
    )


# ============================================================================
# 属性测试
# ============================================================================

class TestDocumentRoundTripProperty:
    """
    测试文档存储往返一致性
    Feature: campus-knowledge-agent, Property 3: 文档存储往返一致性
    """
    
    @given(policy_document_create_strategy())
    @settings(max_examples=100, deadline=None, suppress_health_check=[HealthCheck.function_scoped_fixture])
    def test_document_save_and_retrieve_roundtrip(self, kb_service, doc_data):
        """
        属性 3: 文档存储往返一致性
        对于任何提取的政策文档，将其存储到知识库后再检索回来，
        应该得到内容等价的文档（往返属性）
        
        验证需求: 1.4
        """
        # 保存文档
        doc_id = kb_service.save_document(doc_data)
        
        # 检索文档
        from uuid import UUID
        retrieved_doc = kb_service.get_document(UUID(doc_id))
        
        # 验证文档存在
        assert retrieved_doc is not None, "保存的文档应该能被检索到"
        
        # 验证核心字段一致性
        assert retrieved_doc.title == doc_data.title, "标题应该一致"
        assert retrieved_doc.content == doc_data.content, "内容应该一致"
        assert retrieved_doc.summary == doc_data.summary, "摘要应该一致"
        assert retrieved_doc.source_url == doc_data.source_url, "来源URL应该一致"
        assert retrieved_doc.source_department == doc_data.source_department, "来源部门应该一致"
        
        # 验证日期字段
        if doc_data.publish_date:
            assert retrieved_doc.publish_date == doc_data.publish_date, "发布日期应该一致"
        
        # 验证标签
        if doc_data.tags:
            assert retrieved_doc.tags == doc_data.tags, "标签应该一致"
        
        # 验证自动生成的字段存在
        assert retrieved_doc.id is not None, "ID应该被自动生成"
        assert retrieved_doc.crawl_date is not None, "爬取时间应该被自动设置"
        assert retrieved_doc.last_update_date is not None, "更新时间应该被自动设置"
        assert retrieved_doc.content_hash is not None, "内容哈希应该被自动生成"
        assert retrieved_doc.status == 'active', "默认状态应该是active"
    
    @given(policy_document_create_strategy())
    @settings(max_examples=50, deadline=None, suppress_health_check=[HealthCheck.function_scoped_fixture])
    def test_document_update_preserves_id(self, kb_service, doc_data):
        """
        测试文档更新保持ID不变
        """
        # 保存文档
        from uuid import UUID
        doc_id = UUID(kb_service.save_document(doc_data))
        
        # 更新文档
        update_data = PolicyDocumentUpdate(
            title="Updated Title",
            content="Updated Content"
        )
        kb_service.update_document(doc_id, update_data)
        
        # 检索更新后的文档
        updated_doc = kb_service.get_document(doc_id)
        
        # 验证ID不变
        assert updated_doc.id == doc_id, "更新后ID应该保持不变"
        
        # 验证更新生效
        assert updated_doc.title == "Updated Title", "标题应该被更新"
        assert updated_doc.content == "Updated Content", "内容应该被更新"
        
        # 验证未更新的字段保持不变
        assert updated_doc.source_url == doc_data.source_url, "未更新的字段应该保持不变"
    
    @given(policy_document_create_strategy())
    @settings(max_examples=50, deadline=None, suppress_health_check=[HealthCheck.function_scoped_fixture])
    def test_content_hash_consistency(self, kb_service, doc_data):
        """
        测试内容哈希的一致性
        相同内容应该生成相同的哈希
        """
        # 保存文档
        from uuid import UUID
        doc_id = UUID(kb_service.save_document(doc_data))
        
        # 检索文档
        doc = kb_service.get_document(doc_id)
        
        # 手动计算哈希
        expected_hash = PolicyDocument.generate_content_hash(doc_data.content)
        
        # 验证哈希一致
        assert doc.content_hash == expected_hash, "存储的哈希应该与手动计算的一致"


class TestDocumentBatchOperations:
    """测试批量操作"""
    
    @given(st.lists(policy_document_create_strategy(), min_size=1, max_size=10))
    @settings(max_examples=20, deadline=None, suppress_health_check=[HealthCheck.function_scoped_fixture])
    def test_batch_save_all_documents_retrievable(self, kb_service, docs_data):
        """
        测试批量保存的所有文档都可以被检索
        """
        # 确保URL唯一
        for i, doc in enumerate(docs_data):
            doc.source_url = f"{doc.source_url}_{i}"
        
        # 批量保存
        doc_ids = kb_service.batch_save_documents(docs_data)
        
        # 验证返回的ID数量
        assert len(doc_ids) == len(docs_data), "返回的ID数量应该与输入文档数量一致"
        
        # 验证所有文档都可以被检索
        from uuid import UUID
        for doc_id in doc_ids:
            doc = kb_service.get_document(UUID(doc_id))
            assert doc is not None, f"文档 {doc_id} 应该可以被检索到"


class TestDocumentDuplicateDetection:
    """
    测试重复文档检测
    相关属性将在任务2.5中测试
    """
    
    @given(policy_document_create_strategy())
    @settings(max_examples=50, deadline=None, suppress_health_check=[HealthCheck.function_scoped_fixture])
    def test_get_document_by_url(self, kb_service, doc_data):
        """
        测试通过URL检索文档
        """
        # 保存文档
        kb_service.save_document(doc_data)
        
        # 通过URL检索
        doc = kb_service.get_document_by_url(doc_data.source_url)
        
        # 验证找到文档
        assert doc is not None, "应该能通过URL找到文档"
        assert doc.source_url == doc_data.source_url, "URL应该匹配"
    
    @given(policy_document_create_strategy())
    @settings(max_examples=50, deadline=None, suppress_health_check=[HealthCheck.function_scoped_fixture])
    def test_get_document_by_content_hash(self, kb_service, doc_data):
        """
        测试通过内容哈希检索文档
        """
        # 保存文档
        kb_service.save_document(doc_data)
        
        # 计算哈希
        content_hash = PolicyDocument.generate_content_hash(doc_data.content)
        
        # 通过哈希检索
        doc = kb_service.get_document_by_content_hash(content_hash)
        
        # 验证找到文档
        assert doc is not None, "应该能通过内容哈希找到文档"
        assert doc.content_hash == content_hash, "哈希应该匹配"


class TestDocumentExpiration:
    """
    测试文档过期功能
    相关属性将在任务2.6中测试
    """
    
    def test_mark_expired_documents_basic(self, kb_service):
        """
        测试标记过期文档的基本功能
        """
        # 创建一个旧文档
        old_doc = PolicyDocumentCreate(
            title="Old Document",
            content="Old content",
            source_url="https://example.edu/old",
            publish_date=datetime(2020, 1, 1)
        )
        kb_service.save_document(old_doc)
        
        # 创建一个新文档
        new_doc = PolicyDocumentCreate(
            title="New Document",
            content="New content",
            source_url="https://example.edu/new",
            publish_date=datetime(2023, 1, 1)
        )
        kb_service.save_document(new_doc)
        
        # 标记2022年之前的文档为过期
        count = kb_service.mark_expired_documents(datetime(2022, 1, 1))
        
        # 验证标记了1个文档
        assert count == 1, "应该标记1个过期文档"
        
        # 验证旧文档被标记为过期
        old_doc_retrieved = kb_service.get_document_by_url("https://example.edu/old")
        assert old_doc_retrieved.status == 'expired', "旧文档应该被标记为过期"
        
        # 验证新文档仍然是active
        new_doc_retrieved = kb_service.get_document_by_url("https://example.edu/new")
        assert new_doc_retrieved.status == 'active', "新文档应该保持active状态"


# ============================================================================
# 边缘情况测试
# ============================================================================

class TestEdgeCases:
    """测试边缘情况"""
    
    def test_get_nonexistent_document(self, kb_service):
        """测试获取不存在的文档"""
        from uuid import uuid4
        doc = kb_service.get_document(uuid4())
        assert doc is None, "不存在的文档应该返回None"
    
    def test_update_nonexistent_document(self, kb_service):
        """测试更新不存在的文档"""
        from uuid import uuid4
        update_data = PolicyDocumentUpdate(title="New Title")
        
        with pytest.raises(ValueError):
            kb_service.update_document(uuid4(), update_data)
    
    def test_delete_nonexistent_document(self, kb_service):
        """测试删除不存在的文档（应该不抛出异常）"""
        from uuid import uuid4
        # 不应该抛出异常
        kb_service.delete_document(uuid4())

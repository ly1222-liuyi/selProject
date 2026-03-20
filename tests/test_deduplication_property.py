"""
文档去重属性测试
Feature: campus-knowledge-agent, Property 4: 重复文档去重
验证需求: 1.5

使用Hypothesis进行基于属性的测试
"""

import pytest
from hypothesis import given, strategies as st, settings, HealthCheck
from datetime import datetime, timedelta
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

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

class TestDocumentDeduplicationProperty:
    """
    测试文档去重
    Feature: campus-knowledge-agent, Property 4: 重复文档去重
    """
    
    @given(policy_document_create_strategy())
    @settings(max_examples=100, deadline=None, suppress_health_check=[HealthCheck.function_scoped_fixture])
    def test_duplicate_url_prevents_duplicate_documents(self, kb_service, doc_data):
        """
        属性 4: 重复文档去重
        对于任何政策文档，如果存储两次相同内容（基于URL），
        知识库中应该只有一个文档实例
        
        验证需求: 1.5
        """
        # 第一次保存
        doc_id1 = kb_service.save_document(doc_data)
        
        # 第二次保存相同URL的文档（通过batch_save_documents）
        doc_ids = kb_service.batch_save_documents([doc_data])
        
        # 验证返回的是同一个文档ID（更新而非创建）
        assert len(doc_ids) == 1, "应该只返回一个文档ID"
        assert doc_ids[0] == doc_id1, "应该返回相同的文档ID（更新而非创建新文档）"
        
        # 验证数据库中只有一个文档
        from uuid import UUID
        doc = kb_service.get_document(UUID(doc_id1))
        assert doc is not None, "文档应该存在"
        
        # 通过URL查询，应该只有一个
        doc_by_url = kb_service.get_document_by_url(doc_data.source_url)
        assert doc_by_url is not None, "应该能通过URL找到文档"
        assert str(doc_by_url.id) == doc_id1, "应该是同一个文档"
    
    @given(policy_document_create_strategy())
    @settings(max_examples=100, deadline=None, suppress_health_check=[HealthCheck.function_scoped_fixture])
    def test_duplicate_content_hash_detection(self, kb_service, doc_data):
        """
        测试基于内容哈希的重复检测
        相同内容应该生成相同的哈希
        """
        # 保存第一个文档
        doc_id1 = kb_service.save_document(doc_data)
        
        # 创建一个不同URL但相同内容的文档
        doc_data2 = PolicyDocumentCreate(
            title=doc_data.title,
            content=doc_data.content,  # 相同内容
            summary=doc_data.summary,
            source_url=doc_data.source_url + "_different",  # 不同URL
            source_department=doc_data.source_department,
            publish_date=doc_data.publish_date,
            tags=doc_data.tags,
            metadata=doc_data.metadata
        )
        
        # 保存第二个文档
        doc_id2 = kb_service.save_document(doc_data2)
        
        # 获取两个文档
        from uuid import UUID
        doc1 = kb_service.get_document(UUID(doc_id1))
        doc2 = kb_service.get_document(UUID(doc_id2))
        
        # 验证内容哈希相同
        assert doc1.content_hash == doc2.content_hash, "相同内容应该生成相同的哈希"
        
        # 验证可以通过哈希找到文档（会找到第一个）
        doc_by_hash = kb_service.get_document_by_content_hash(doc1.content_hash)
        assert doc_by_hash is not None, "应该能通过哈希找到文档"
    
    @given(policy_document_create_strategy())
    @settings(max_examples=50, deadline=None, suppress_health_check=[HealthCheck.function_scoped_fixture])
    def test_batch_save_updates_existing_document(self, kb_service, doc_data):
        """
        测试批量保存时更新现有文档
        """
        # 第一次保存
        doc_id1 = kb_service.save_document(doc_data)
        
        # 修改文档内容
        doc_data_updated = PolicyDocumentCreate(
            title="Updated Title",
            content="Updated Content",
            summary=doc_data.summary,
            source_url=doc_data.source_url,  # 相同URL
            source_department=doc_data.source_department,
            publish_date=doc_data.publish_date,
            tags=doc_data.tags,
            metadata=doc_data.metadata
        )
        
        # 批量保存（应该更新而非创建）
        doc_ids = kb_service.batch_save_documents([doc_data_updated])
        
        # 验证返回相同的ID
        assert len(doc_ids) == 1
        assert doc_ids[0] == doc_id1, "应该更新现有文档"
        
        # 验证内容已更新
        from uuid import UUID
        doc = kb_service.get_document(UUID(doc_id1))
        assert doc.title == "Updated Title", "标题应该被更新"
        assert doc.content == "Updated Content", "内容应该被更新"
        
        # 验证内容哈希也更新了
        expected_hash = PolicyDocument.generate_content_hash("Updated Content")
        assert doc.content_hash == expected_hash, "内容哈希应该被更新"
    
    @given(st.lists(policy_document_create_strategy(), min_size=2, max_size=5))
    @settings(max_examples=20, deadline=None, suppress_health_check=[HealthCheck.function_scoped_fixture])
    def test_batch_save_with_duplicates(self, kb_service, docs_data):
        """
        测试批量保存包含重复URL的文档列表
        """
        # 确保至少有一个重复
        if len(docs_data) >= 2:
            docs_data[1].source_url = docs_data[0].source_url
        
        # 批量保存
        doc_ids = kb_service.batch_save_documents(docs_data)
        
        # 验证返回的ID数量
        assert len(doc_ids) == len(docs_data), "应该为每个输入返回一个ID"
        
        # 验证重复的URL对应相同的ID
        if len(docs_data) >= 2 and docs_data[1].source_url == docs_data[0].source_url:
            assert doc_ids[0] == doc_ids[1], "相同URL应该对应相同的文档ID"


class TestContentHashProperties:
    """测试内容哈希的属性"""
    
    @given(st.text(min_size=1, max_size=1000))
    @settings(max_examples=100)
    def test_same_content_same_hash(self, content):
        """
        测试相同内容生成相同哈希
        """
        hash1 = PolicyDocument.generate_content_hash(content)
        hash2 = PolicyDocument.generate_content_hash(content)
        
        assert hash1 == hash2, "相同内容应该生成相同的哈希"
    
    @given(st.text(min_size=1, max_size=1000), st.text(min_size=1, max_size=1000))
    @settings(max_examples=100)
    def test_different_content_different_hash(self, content1, content2):
        """
        测试不同内容生成不同哈希
        """
        # 确保内容不同
        if content1 == content2:
            content2 = content2 + "_different"
        
        hash1 = PolicyDocument.generate_content_hash(content1)
        hash2 = PolicyDocument.generate_content_hash(content2)
        
        assert hash1 != hash2, "不同内容应该生成不同的哈希"
    
    @given(st.text(min_size=1, max_size=1000))
    @settings(max_examples=100)
    def test_hash_deterministic(self, content):
        """
        测试哈希生成是确定性的
        多次生成应该得到相同结果
        """
        hashes = [PolicyDocument.generate_content_hash(content) for _ in range(10)]
        
        # 所有哈希应该相同
        assert len(set(hashes)) == 1, "哈希生成应该是确定性的"


class TestURLUniqueness:
    """测试URL唯一性约束"""
    
    @given(policy_document_create_strategy())
    @settings(max_examples=50, deadline=None, suppress_health_check=[HealthCheck.function_scoped_fixture])
    def test_url_uniqueness_in_database(self, kb_service, doc_data):
        """
        测试数据库中URL的唯一性
        """
        # 保存文档
        doc_id1 = kb_service.save_document(doc_data)
        
        # 尝试保存相同URL的文档（直接调用save_document会违反唯一约束）
        # 这里我们测试get_document_by_url能正确找到已存在的文档
        existing_doc = kb_service.get_document_by_url(doc_data.source_url)
        
        assert existing_doc is not None, "应该能找到已存在的文档"
        assert str(existing_doc.id) == doc_id1, "应该是同一个文档"


# ============================================================================
# 边缘情况测试
# ============================================================================

class TestDeduplicationEdgeCases:
    """测试去重的边缘情况"""
    
    def test_empty_content_deduplication(self, kb_service):
        """测试最小内容的去重"""
        # 使用最小长度的内容(1个字符)而不是空字符串
        doc1 = PolicyDocumentCreate(
            title="Doc 1",
            content=" ",  # 单个空格字符
            source_url="https://example.edu/doc1"
        )
        doc2 = PolicyDocumentCreate(
            title="Doc 2",
            content=" ",  # 单个空格字符
            source_url="https://example.edu/doc2"
        )
        
        # 保存两个最小内容的文档
        doc_id1 = kb_service.save_document(doc1)
        doc_id2 = kb_service.save_document(doc2)
        
        # 验证是两个不同的文档（URL不同）
        assert doc_id1 != doc_id2
        
        # 但内容哈希应该相同
        from uuid import UUID
        d1 = kb_service.get_document(UUID(doc_id1))
        d2 = kb_service.get_document(UUID(doc_id2))
        assert d1.content_hash == d2.content_hash, "空内容应该生成相同的哈希"
    
    def test_whitespace_only_content(self, kb_service):
        """测试只包含空白字符的内容"""
        doc1 = PolicyDocumentCreate(
            title="Doc 1",
            content="   ",
            source_url="https://example.edu/doc1"
        )
        doc2 = PolicyDocumentCreate(
            title="Doc 2",
            content="   ",
            source_url="https://example.edu/doc2"
        )
        
        doc_id1 = kb_service.save_document(doc1)
        doc_id2 = kb_service.save_document(doc2)
        
        # 验证内容哈希相同
        from uuid import UUID
        d1 = kb_service.get_document(UUID(doc_id1))
        d2 = kb_service.get_document(UUID(doc_id2))
        assert d1.content_hash == d2.content_hash, "相同的空白内容应该生成相同的哈希"

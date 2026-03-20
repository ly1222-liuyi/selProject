"""
将默认知识库内容迁移到智能默认知识库
对每个文档进行智能正文提取处理
"""
import hashlib
import uuid
import re
from datetime import datetime
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
import os
from dotenv import load_dotenv

load_dotenv()

# 导入智能提取器
import sys
sys.path.insert(0, '.')
from app.services.smart_content_extractor import SmartContentExtractor

db_url = os.getenv('DATABASE_URL', 'postgresql://postgres:postgres@localhost:5432/campus_knowledge')
engine = create_engine(db_url)
Session = sessionmaker(bind=engine)

def generate_content_hash(content: str) -> str:
    """生成内容哈希"""
    return hashlib.sha256(content.encode('utf-8')).hexdigest()


# 常见的导航/菜单词汇（精确匹配）- 这些单独成行时应该被过滤
NAV_KEYWORDS = {
    '首页', '本站首页', '网站首页', '返回首页', '河大首页',
    '部门概况', '部门简介', '机构设置', '组织机构',
    '主要职责', '工作职责', '职能职责',
    '发展历程', '历史沿革',
    '联系我们', '联系方式', '在线留言',
    '通知公告', '通知/公告', '公告通知', '通知/动态',
    '校园网络', '网络服务', '网络安全', '网络报修',
    '上网认证', '认证服务', 'WEBVPN', 'VPN服务',
    '服务器业务', '服务器托管', '主机托管',
    '网络及域名', '域名服务', '域名申请',
    '网站服务', '网站建设', '网站群',
    '信息服务', '信息化服务', '信息化流程',
    '数据交换', '数据服务', '数据中心',
    '企业微信', '微信服务',
    '临时下网', '下网申请', '临时上网',
    '培训/推广', '培训推广', '技术培训',
    '云桌面计算', '云计算', '云服务',
    '高性能计算', '平台介绍', '业务申请', '科研成果', '使用帮助',
    '规章制度', '服务指南', '密码问题', '密码找回',
    '上网认证', '邮件系统',
    '更多', '查看更多', '了解更多',
    '登录', '注册', '退出',
    '搜索', '站内搜索',
    '设为首页', '加入收藏', '收藏本站',
    '打印', '关闭', '返回',
    '上一篇', '下一篇', '上一页', '下一页',
    '相关文章', '相关链接', '友情链接',
    '版权所有', '技术支持', '备案号', '后台管理',
    '文档内容',  # 标题行
}

# 需要过滤的正则模式
NOISE_PATTERNS = [
    r'^首页\s*[|｜>]',
    r'^网站地图',
    r'^联系我们$',
    r'^友情链接',
    r'^版权所有',
    r'^Copyright',
    r'^ICP备',
    r'^备案号',
    r'^冀ICP备',
    r'^\s*返回顶部\s*$',
    r'^\s*回到顶部\s*$',
    r'^\s*上一篇\s*[:：]',
    r'^\s*下一篇\s*[:：]',
    r'^\s*相关文章\s*$',
    r'^\s*热门推荐\s*$',
    r'^\s*最新动态\s*$',
    r'^\s*点击.*?查看',
    r'^\s*阅读.*?原文',
    r'^\s*分享到',
    r'^\s*\d+\s*$',  # 单独的数字（可能是页码）
    r'^\s*[<>【】\[\]]\s*$',  # 单独的符号
    r'^地址[:：]?\s*中国',  # 地址行
    r'^邮编\s*\d+',  # 邮编行
    r'^CopyRight',  # 版权声明
    r'^\s*-\s*$',  # 单独的横线
]


def clean_text_content(content: str) -> str:
    """
    清理纯文本内容，移除无关信息（导航菜单、页脚等）
    """
    if not content:
        return ""
    
    lines = content.split('\n')
    
    # 第一遍：标记每行是否是导航/噪音
    line_info = []
    for line in lines:
        stripped = line.strip()
        is_noise = False
        
        # 空行
        if not stripped:
            line_info.append({'line': stripped, 'is_noise': False, 'is_empty': True, 'length': 0})
            continue
        
        # 检查是否是导航关键词
        if stripped in NAV_KEYWORDS:
            is_noise = True
        
        # 检查正则模式
        if not is_noise:
            for pattern in NOISE_PATTERNS:
                if re.match(pattern, stripped, re.IGNORECASE):
                    is_noise = True
                    break
        
        line_info.append({
            'line': stripped, 
            'is_noise': is_noise, 
            'is_empty': False, 
            'length': len(stripped)
        })
    
    # 第二遍：检测连续短行（导航菜单特征）
    i = 0
    while i < len(line_info):
        info = line_info[i]
        
        if info['is_empty'] or info['is_noise']:
            i += 1
            continue
        
        # 如果是短行（<10字符），检查是否是连续短行的一部分
        if info['length'] < 10:
            # 计算连续短行数量
            short_count = 0
            j = i
            while j < len(line_info) and j < i + 20:
                if line_info[j]['is_empty']:
                    j += 1
                    continue
                if line_info[j]['length'] < 10:
                    short_count += 1
                    j += 1
                else:
                    break
            
            # 如果连续有4个以上的短行，标记为导航菜单
            if short_count >= 4:
                for k in range(i, j):
                    if not line_info[k]['is_empty'] and line_info[k]['length'] < 10:
                        line_info[k]['is_noise'] = True
                i = j
                continue
        
        i += 1
    
    # 第三遍：构建结果
    result_lines = []
    for info in line_info:
        if info['is_empty']:
            # 保留空行用于段落分隔，但不要连续多个
            if result_lines and result_lines[-1] != '':
                result_lines.append('')
        elif not info['is_noise']:
            result_lines.append(info['line'])
    
    # 合并结果
    result = '\n'.join(result_lines)
    
    # 移除多余空白
    result = re.sub(r'\n{3,}', '\n\n', result)
    result = re.sub(r'[ \t]+', ' ', result)
    
    return result.strip()


def migrate_documents():
    """迁移文档到智能知识库"""
    session = Session()
    extractor = SmartContentExtractor(min_content_length=50)
    
    try:
        # 获取默认知识库中的所有文档
        result = session.execute(text("""
            SELECT id, title, content, source_url, source_department, source_type, 
                   publish_date, crawl_date, status, tags, extra_metadata
            FROM policy_documents 
            WHERE knowledge_base_id = 'default'
            ORDER BY crawl_date DESC
        """))
        
        docs = result.fetchall()
        print(f"找到 {len(docs)} 个默认知识库文档")
        
        created_count = 0
        updated_count = 0
        skipped_count = 0
        
        for doc in docs:
            doc_id, title, content, source_url, source_department, source_type, \
                publish_date, crawl_date, status, tags, extra_metadata = doc
            
            # 智能提取正文 - 使用改进的清理函数
            smart_content = clean_text_content(content)
            smart_title = title
            
            # 如果智能提取后内容太短，使用原内容
            if len(smart_content) < 50:
                smart_content = content
            
            # 生成智能知识库的URL（添加#smart后缀）
            smart_url = f"{source_url}#smart"
            
            # 生成内容哈希
            smart_content_hash = generate_content_hash(smart_content)
            
            # 检查是否已存在
            existing = session.execute(text("""
                SELECT id, content_hash FROM policy_documents 
                WHERE source_url = :url AND knowledge_base_id = 'smart_default'
            """), {'url': smart_url}).fetchone()
            
            if existing:
                existing_id, existing_hash = existing
                if existing_hash != smart_content_hash:
                    # 更新现有文档
                    session.execute(text("""
                        UPDATE policy_documents 
                        SET title = :title, content = :content, content_hash = :hash,
                            last_update_date = NOW()
                        WHERE id = :id
                    """), {
                        'title': smart_title,
                        'content': smart_content,
                        'hash': smart_content_hash,
                        'id': existing_id
                    })
                    updated_count += 1
                    print(f"  更新: {smart_title[:50]}...")
                else:
                    skipped_count += 1
            else:
                # 创建新文档
                new_id = str(uuid.uuid4())
                session.execute(text("""
                    INSERT INTO policy_documents (
                        id, title, content, source_url, source_department, source_type,
                        knowledge_base_id, publish_date, crawl_date, last_update_date,
                        status, tags, extra_metadata, content_hash
                    ) VALUES (
                        :id, :title, :content, :url, :dept, :type,
                        'smart_default', :pub_date, :crawl_date, NOW(),
                        :status, :tags, :metadata, :hash
                    )
                """), {
                    'id': new_id,
                    'title': smart_title,
                    'content': smart_content,
                    'url': smart_url,
                    'dept': source_department,
                    'type': source_type,
                    'pub_date': publish_date,
                    'crawl_date': crawl_date,
                    'status': status,
                    'tags': tags,
                    'metadata': extra_metadata,
                    'hash': smart_content_hash
                })
                created_count += 1
                print(f"  创建: {smart_title[:50]}... (原文{len(content)}字 -> 智能{len(smart_content)}字)")
        
        session.commit()
        
        # 更新知识库文档计数
        session.execute(text("""
            UPDATE knowledge_bases 
            SET document_count = (
                SELECT COUNT(*) FROM policy_documents WHERE knowledge_base_id = 'smart_default'
            )
            WHERE id = 'smart_default'
        """))
        session.commit()
        
        print(f"\n迁移完成!")
        print(f"  创建: {created_count} 个文档")
        print(f"  更新: {updated_count} 个文档")
        print(f"  跳过: {skipped_count} 个文档（内容未变化）")
        
    except Exception as e:
        session.rollback()
        print(f"迁移失败: {e}")
        raise
    finally:
        session.close()


if __name__ == '__main__':
    print("=" * 60)
    print("开始将默认知识库内容迁移到智能默认知识库")
    print("=" * 60)
    migrate_documents()

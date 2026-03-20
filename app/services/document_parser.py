"""
文档解析服务 - 支持PDF、DOCX等文件格式的文本提取
支持智能分段：根据文档结构（标题、段落、章节）进行语义分段
支持Token计算：基于字符类型估算token数量
"""
import io
import re
from typing import Optional, List, Dict, Any
import logging

logger = logging.getLogger(__name__)


def estimate_tokens(text: str) -> int:
    """
    估算文本的token数量
    
    规则：
    - 1个英文字符 ≈ 0.3个token
    - 1个中文字符 ≈ 0.6个token
    - 空格和标点符号 ≈ 0.2个token
    
    Args:
        text: 输入文本
        
    Returns:
        估算的token数量
    """
    if not text:
        return 0
    
    chinese_count = 0
    english_count = 0
    other_count = 0
    
    for char in text:
        if '\u4e00' <= char <= '\u9fff':
            # 中文字符
            chinese_count += 1
        elif char.isalpha():
            # 英文字母
            english_count += 1
        else:
            # 空格、标点等
            other_count += 1
    
    # 计算token数
    tokens = chinese_count * 0.6 + english_count * 0.3 + other_count * 0.2
    return int(tokens) + 1  # 向上取整


def tokens_to_chars(tokens: int, text_sample: str = "") -> int:
    """
    将token数转换为大致的字符数
    
    Args:
        tokens: token数量
        text_sample: 文本样本，用于判断中英文比例
        
    Returns:
        估算的字符数
    """
    if text_sample:
        # 根据样本判断中英文比例
        chinese_ratio = sum(1 for c in text_sample if '\u4e00' <= c <= '\u9fff') / max(len(text_sample), 1)
        if chinese_ratio > 0.5:
            # 主要是中文，1 token ≈ 1.67 字符
            return int(tokens * 1.67)
        else:
            # 主要是英文，1 token ≈ 3.3 字符
            return int(tokens * 3.3)
    # 默认混合文本，1 token ≈ 2 字符
    return int(tokens * 2)


class DocumentSegment:
    """文档分段"""
    def __init__(self, text: str, segment_type: str = "paragraph", title: str = ""):
        self.text = text
        self.segment_type = segment_type  # title, paragraph, list, table
        self.title = title
        self.char_count = len(text)
        self.token_count = estimate_tokens(text)


def extract_text_from_pdf(file_content: bytes) -> str:
    """
    从PDF文件中提取文本内容
    
    Args:
        file_content: PDF文件的二进制内容
        
    Returns:
        提取的文本内容
    """
    try:
        import fitz  # PyMuPDF
        
        # 从内存中打开PDF
        doc = fitz.open(stream=file_content, filetype="pdf")
        
        text_parts = []
        for page_num in range(len(doc)):
            page = doc[page_num]
            text = page.get_text()
            if text.strip():
                text_parts.append(text)
        
        doc.close()
        
        return "\n\n".join(text_parts)
    except ImportError:
        logger.error("PyMuPDF not installed. Please install with: pip install PyMuPDF")
        raise ValueError("PDF解析库未安装")
    except Exception as e:
        logger.error(f"PDF解析失败: {e}")
        raise ValueError(f"PDF解析失败: {str(e)}")


def extract_structured_from_pdf(file_content: bytes, max_tokens: int = 500, overlap_tokens: int = 50) -> List[Dict[str, Any]]:
    """
    从PDF文件中提取结构化内容，智能识别标题和段落
    使用快速文本提取 + 正则匹配识别标题，避免慢速的字体解析
    
    Args:
        file_content: PDF文件的二进制内容
        max_tokens: 每个分段的最大token数
        overlap_tokens: 分段重叠的token数
        
    Returns:
        结构化的分段列表
    """
    try:
        import fitz  # PyMuPDF
        
        doc = fitz.open(stream=file_content, filetype="pdf")
        
        # 快速提取全部文本
        all_text = ""
        for page_num in range(len(doc)):
            page = doc[page_num]
            text = page.get_text()
            if text.strip():
                all_text += text + "\n\n"
        
        doc.close()
        
        # 使用智能分段处理文本
        return smart_segment_text(all_text, max_tokens, overlap_tokens)
        
    except ImportError:
        logger.error("PyMuPDF not installed")
        raise ValueError("PDF解析库未安装")
    except Exception as e:
        logger.error(f"PDF结构化解析失败: {e}")
        raise ValueError(f"PDF解析失败: {str(e)}")


def smart_segment_text(text: str, max_tokens: int = 500, overlap_tokens: int = 50) -> List[Dict[str, Any]]:
    """
    智能分段：根据文本结构进行语义分段，基于token限制
    
    Args:
        text: 原始文本
        max_tokens: 最大token数（默认500）
        overlap_tokens: 重叠token数（默认50）
        
    Returns:
        分段列表
    """
    if not text or not text.strip():
        return []
    
    segments = []
    
    # 将token转换为大致字符数
    max_chars = tokens_to_chars(max_tokens, text[:1000] if len(text) > 1000 else text)
    
    # 按双换行分割成段落
    paragraphs = re.split(r'\n\s*\n', text)
    
    current_segment = {"title": "", "content": [], "type": "paragraph"}
    current_length = 0
    
    # 标题匹配模式
    title_patterns = [
        r'^第[一二三四五六七八九十\d]+[章节条款]',
        r'^[一二三四五六七八九十]+[、.．]',
        r'^[\d]+[、.．\s]',
        r'^[（\(][一二三四五六七八九十\d]+[）\)]',
    ]
    
    for para in paragraphs:
        para = para.strip()
        if not para:
            continue
        
        # 检查是否为标题
        is_title = False
        for pattern in title_patterns:
            if re.match(pattern, para) and len(para) < 100:
                is_title = True
                break
        
        if is_title:
            # 保存之前的segment（如果有内容）
            if current_segment["content"]:
                content_text = "\n\n".join(current_segment["content"])
                segments.append({
                    "title": current_segment["title"],
                    "content": content_text,
                    "type": "section",
                    "char_count": len(content_text),
                    "token_count": estimate_tokens(content_text)
                })
            # 开始新section，标题作为内容的一部分
            current_segment = {"title": para, "content": [], "type": "section"}
            current_length = 0
        else:
            # 检查是否需要开始新段（基于字符数，间接控制token）
            if current_length + len(para) > max_chars and current_segment["content"]:
                content_text = "\n\n".join(current_segment["content"])
                segments.append({
                    "title": current_segment["title"],
                    "content": content_text,
                    "type": "paragraph",
                    "char_count": len(content_text),
                    "token_count": estimate_tokens(content_text)
                })
                current_segment = {"title": "", "content": [para], "type": "paragraph"}
                current_length = len(para)
            else:
                current_segment["content"].append(para)
                current_length += len(para)
    
    # 保存最后一个segment
    if current_segment["content"]:
        content_text = "\n\n".join(current_segment["content"])
        segments.append({
            "title": current_segment["title"],
            "content": content_text,
            "type": current_segment["type"],
            "char_count": len(content_text),
            "token_count": estimate_tokens(content_text)
        })
    elif current_segment["title"]:
        # 如果只有标题没有内容，把标题作为内容
        segments.append({
            "title": "",
            "content": current_segment["title"],
            "type": "paragraph",
            "char_count": len(current_segment["title"]),
            "token_count": estimate_tokens(current_segment["title"])
        })
    
    # 如果没有分段结果，把整个文本作为一个段
    if not segments:
        segments.append({
            "title": "",
            "content": text.strip(),
            "type": "paragraph",
            "char_count": len(text.strip()),
            "token_count": estimate_tokens(text.strip())
        })
    
    # 对超长的segment进行二次分割
    final_segments = []
    for seg in segments:
        if seg["token_count"] > max_tokens:
            sub_segments = split_by_tokens(seg["content"], max_tokens, overlap_tokens, seg["title"])
            final_segments.extend(sub_segments)
        else:
            final_segments.append(seg)
    
    return final_segments


def split_by_tokens(text: str, max_tokens: int, overlap_tokens: int, title: str = "") -> List[Dict[str, Any]]:
    """
    按token限制分割文本
    
    Args:
        text: 要分割的文本
        max_tokens: 最大token数
        overlap_tokens: 重叠token数
        title: 标题（只给第一个分段）
        
    Returns:
        分段列表
    """
    segments = []
    max_chars = tokens_to_chars(max_tokens, text)
    overlap_chars = tokens_to_chars(overlap_tokens, text)
    
    start = 0
    is_first = True
    
    while start < len(text):
        end = min(start + max_chars, len(text))
        
        # 尝试在句子边界处分割
        if end < len(text):
            # 查找最近的句子结束符
            for sep in ['。', '！', '？', '.', '!', '?', '\n']:
                last_sep = text.rfind(sep, start, end)
                if last_sep > start + max_chars // 2:
                    end = last_sep + 1
                    break
        
        chunk = text[start:end].strip()
        if chunk:
            segments.append({
                "title": title if is_first else "",
                "content": chunk,
                "type": "paragraph",
                "char_count": len(chunk),
                "token_count": estimate_tokens(chunk)
            })
            is_first = False
        
        # 计算下一个起始位置（考虑重叠）
        start = end - overlap_chars
        if start >= len(text) - overlap_chars:
            break
    
    return segments


def extract_text_from_docx(file_content: bytes) -> str:
    """
    从DOCX文件中提取文本内容
    
    Args:
        file_content: DOCX文件的二进制内容
        
    Returns:
        提取的文本内容
    """
    try:
        from docx import Document
        
        doc = Document(io.BytesIO(file_content))
        
        text_parts = []
        for para in doc.paragraphs:
            if para.text.strip():
                text_parts.append(para.text)
        
        return "\n\n".join(text_parts)
    except ImportError:
        logger.error("python-docx not installed. Please install with: pip install python-docx")
        raise ValueError("DOCX解析库未安装")
    except Exception as e:
        logger.error(f"DOCX解析失败: {e}")
        raise ValueError(f"DOCX解析失败: {str(e)}")


def extract_text_from_file(file_content: bytes, filename: str) -> str:
    """
    根据文件类型提取文本内容
    
    Args:
        file_content: 文件的二进制内容
        filename: 文件名（用于判断文件类型）
        
    Returns:
        提取的文本内容
    """
    filename_lower = filename.lower()
    
    if filename_lower.endswith('.pdf'):
        return extract_text_from_pdf(file_content)
    elif filename_lower.endswith('.docx'):
        return extract_text_from_docx(file_content)
    elif filename_lower.endswith(('.txt', '.md', '.markdown', '.csv', '.html', '.htm')):
        # 文本文件直接解码
        try:
            return file_content.decode('utf-8')
        except UnicodeDecodeError:
            try:
                return file_content.decode('gbk')
            except UnicodeDecodeError:
                return file_content.decode('latin-1')
    else:
        raise ValueError(f"不支持的文件格式: {filename}")



def extract_structured_from_docx(file_content: bytes, max_tokens: int = 500, overlap_tokens: int = 50) -> List[Dict[str, Any]]:
    """
    从DOCX文件中提取结构化内容
    
    Args:
        file_content: DOCX文件的二进制内容
        max_tokens: 每个分段的最大token数
        overlap_tokens: 分段重叠的token数
        
    Returns:
        结构化的分段列表
    """
    try:
        from docx import Document
        from docx.enum.style import WD_STYLE_TYPE
        
        doc = Document(io.BytesIO(file_content))
        segments = []
        current_section = {"title": "", "content": [], "type": "section"}
        
        for para in doc.paragraphs:
            text = para.text.strip()
            if not text:
                continue
            
            # 检查段落样式是否为标题
            is_heading = False
            if para.style and para.style.name:
                style_name = para.style.name.lower()
                if 'heading' in style_name or 'title' in style_name or '标题' in style_name:
                    is_heading = True
            
            # 检查是否为标题模式
            if not is_heading:
                title_patterns = [
                    r'^第[一二三四五六七八九十\d]+[章节条款]',
                    r'^[一二三四五六七八九十]+[、.．]',
                    r'^[\d]+[、.．\s]',
                    r'^[（\(][一二三四五六七八九十\d]+[）\)]',
                ]
                for pattern in title_patterns:
                    if re.match(pattern, text) and len(text) < 100:
                        is_heading = True
                        break
            
            if is_heading:
                # 保存之前的section
                if current_section["content"]:
                    content_text = "\n\n".join(current_section["content"])
                    segments.append({
                        "title": current_section["title"],
                        "content": content_text,
                        "type": "section",
                        "char_count": len(content_text),
                        "token_count": estimate_tokens(content_text)
                    })
                current_section = {"title": text, "content": [], "type": "section"}
            else:
                current_section["content"].append(text)
        
        # 保存最后一个section
        if current_section["content"]:
            content_text = "\n\n".join(current_section["content"])
            segments.append({
                "title": current_section["title"],
                "content": content_text,
                "type": "section",
                "char_count": len(content_text),
                "token_count": estimate_tokens(content_text)
            })
        
        if not segments:
            return smart_segment_text(extract_text_from_docx(file_content), max_tokens, overlap_tokens)
        
        # 对超长的segment进行二次分割
        final_segments = []
        for seg in segments:
            if seg.get("token_count", 0) > max_tokens:
                sub_segments = split_by_tokens(seg["content"], max_tokens, overlap_tokens, seg["title"])
                final_segments.extend(sub_segments)
            else:
                final_segments.append(seg)
        
        return final_segments
        
    except ImportError:
        raise ValueError("DOCX解析库未安装")
    except Exception as e:
        logger.error(f"DOCX结构化解析失败: {e}")
        text = extract_text_from_docx(file_content)
        return smart_segment_text(text, max_tokens, overlap_tokens)


def extract_structured_from_file(file_content: bytes, filename: str, max_tokens: int = 500, overlap_tokens: int = 50) -> List[Dict[str, Any]]:
    """
    根据文件类型提取结构化内容
    
    Args:
        file_content: 文件的二进制内容
        filename: 文件名
        max_tokens: 每个分段的最大token数
        overlap_tokens: 分段重叠的token数
        
    Returns:
        结构化的分段列表
    """
    filename_lower = filename.lower()
    
    if filename_lower.endswith('.pdf'):
        return extract_structured_from_pdf(file_content, max_tokens, overlap_tokens)
    elif filename_lower.endswith('.docx'):
        return extract_structured_from_docx(file_content, max_tokens, overlap_tokens)
    elif filename_lower.endswith(('.txt', '.md', '.markdown', '.csv', '.html', '.htm')):
        # 文本文件
        try:
            text = file_content.decode('utf-8')
        except UnicodeDecodeError:
            try:
                text = file_content.decode('gbk')
            except UnicodeDecodeError:
                text = file_content.decode('latin-1')
        return smart_segment_text(text, max_tokens, overlap_tokens)
    else:
        raise ValueError(f"不支持的文件格式: {filename}")

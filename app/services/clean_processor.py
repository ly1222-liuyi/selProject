"""
文本清洗处理器 - 参考 Dify 的 clean_process.py 实现
提供文档内容的清洗和预处理功能
"""
import re
import logging
from typing import Optional
from dataclasses import dataclass

logger = logging.getLogger(__name__)


@dataclass
class CleanConfig:
    """清洗配置"""
    remove_extra_spaces: bool = True
    remove_urls: bool = True
    remove_emails: bool = True
    remove_special_chars: bool = False
    fix_unicode: bool = True
    remove_html_tags: bool = True  # 新增：移除 HTML 标签


class CleanProcessor:
    """
    文本清洗处理器
    
    参考 Dify 的实现，提供以下清洗功能：
    - 移除多余空白字符
    - 移除 URL 和邮箱
    - 移除特殊字符
    - 修复 Unicode 问题
    """
    
    def __init__(self, config: Optional[CleanConfig] = None):
        self.config = config or CleanConfig()
    
    def clean(self, text: str, config: Optional[CleanConfig] = None) -> str:
        """
        清洗文本内容
        
        Args:
            text: 原始文本
            config: 清洗配置（可选，使用实例配置）
        
        Returns:
            清洗后的文本
        """
        if not text:
            return ""
        
        cfg = config or self.config
        result = text
        
        # 1. 修复 Unicode 问题
        if cfg.fix_unicode:
            result = self._fix_unicode(result)
        
        # 2. 移除 HTML 标签（在移除 URL 之前）
        if cfg.remove_html_tags:
            result = self._remove_html_tags(result)
        
        # 3. 移除 URL
        if cfg.remove_urls:
            result = self._remove_urls(result)
        
        # 4. 移除邮箱
        if cfg.remove_emails:
            result = self._remove_emails(result)
        
        # 5. 移除特殊字符
        if cfg.remove_special_chars:
            result = self._remove_special_chars(result)
        
        # 6. 处理空白字符（最后处理，避免影响其他规则）
        if cfg.remove_extra_spaces:
            result = self._remove_extra_spaces(result)
        
        return result.strip()
    
    def _fix_unicode(self, text: str) -> str:
        """修复损坏的 Unicode 字符"""
        try:
            # 尝试修复常见的编码问题
            # 替换零宽字符
            text = re.sub(r'[\u200b\u200c\u200d\ufeff]', '', text)
            # 替换不可见控制字符（保留换行和制表符）
            text = re.sub(r'[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]', '', text)
            return text
        except Exception as e:
            logger.warning(f"修复 Unicode 失败: {e}")
            return text
    
    def _remove_html_tags(self, text: str) -> str:
        """移除 HTML 标签和相关内容"""
        try:
            # 移除 script 和 style 标签及其内容
            text = re.sub(r'<script[^>]*>.*?</script>', '', text, flags=re.DOTALL | re.IGNORECASE)
            text = re.sub(r'<style[^>]*>.*?</style>', '', text, flags=re.DOTALL | re.IGNORECASE)
            
            # 移除 HTML 注释
            text = re.sub(r'<!--.*?-->', '', text, flags=re.DOTALL)
            
            # 移除所有 HTML 标签
            text = re.sub(r'<[^>]+>', '', text)
            
            # 解码常见的 HTML 实体
            html_entities = {
                '&nbsp;': ' ',
                '&lt;': '<',
                '&gt;': '>',
                '&amp;': '&',
                '&quot;': '"',
                '&apos;': "'",
                '&#39;': "'",
                '&ldquo;': '"',
                '&rdquo;': '"',
                '&lsquo;': "'",
                '&rsquo;': "'",
                '&mdash;': '—',
                '&ndash;': '–',
                '&hellip;': '...',
            }
            for entity, char in html_entities.items():
                text = text.replace(entity, char)
            
            # 移除数字形式的 HTML 实体
            text = re.sub(r'&#\d+;', '', text)
            text = re.sub(r'&#x[0-9a-fA-F]+;', '', text)
            
            return text
        except Exception as e:
            logger.warning(f"移除 HTML 标签失败: {e}")
            return text
    
    def _remove_urls(self, text: str) -> str:
        """移除 URL"""
        # 匹配 http/https URL
        text = re.sub(r'https?://[^\s<>"{}|\\^`\[\]]+', '', text)
        # 匹配 www 开头的 URL
        text = re.sub(r'www\.[^\s<>"{}|\\^`\[\]]+', '', text)
        return text
    
    def _remove_emails(self, text: str) -> str:
        """移除邮箱地址"""
        text = re.sub(r'[\w.-]+@[\w.-]+\.\w+', '', text)
        return text
    
    def _remove_special_chars(self, text: str) -> str:
        """移除特殊字符（保留中文、英文、数字和基本标点）"""
        # 保留中文、英文、数字、空白和基本标点
        text = re.sub(r'[^\u4e00-\u9fa5a-zA-Z0-9\s.,!?;:，。！？；：、""''（）【】\n\r\t-]', '', text)
        return text
    
    def _remove_extra_spaces(self, text: str) -> str:
        """移除多余的空白字符"""
        # 替换连续的空格和制表符为单个空格
        text = re.sub(r'[ \t]+', ' ', text)
        # 替换连续的换行为最多两个换行
        text = re.sub(r'\n{3,}', '\n\n', text)
        # 移除行首行尾的空格
        lines = text.split('\n')
        lines = [line.strip() for line in lines]
        text = '\n'.join(lines)
        return text


# 便捷函数
def clean_text(
    text: str,
    remove_extra_spaces: bool = True,
    remove_urls: bool = True,
    remove_emails: bool = True,
    remove_special_chars: bool = False,
    fix_unicode: bool = True,
    remove_html_tags: bool = True
) -> str:
    """
    清洗文本的便捷函数
    
    Args:
        text: 原始文本
        remove_extra_spaces: 是否移除多余空白
        remove_urls: 是否移除 URL
        remove_emails: 是否移除邮箱
        remove_special_chars: 是否移除特殊字符
        fix_unicode: 是否修复 Unicode
        remove_html_tags: 是否移除 HTML 标签
    
    Returns:
        清洗后的文本
    """
    config = CleanConfig(
        remove_extra_spaces=remove_extra_spaces,
        remove_urls=remove_urls,
        remove_emails=remove_emails,
        remove_special_chars=remove_special_chars,
        fix_unicode=fix_unicode,
        remove_html_tags=remove_html_tags
    )
    processor = CleanProcessor(config)
    return processor.clean(text)

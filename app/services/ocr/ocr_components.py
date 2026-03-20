"""
OCR综合组件：配置、指标、内容合并器

包含OCRConfig、OCRMetrics和ContentMerger的实现
"""

import os
import logging
from dataclasses import dataclass, field
from typing import List, Tuple, Literal, Dict
from copy import deepcopy

logger = logging.getLogger(__name__)


# ============================================================================
# OCR Configuration
# ============================================================================

@dataclass
class OCRConfig:
    """OCR configuration settings"""
    
    # Enable/disable OCR
    enabled: bool = True
    
    # OCR engine selection
    engine: Literal['paddleocr', 'tesseract', 'cloud'] = 'paddleocr'
    
    # Processing thresholds
    text_threshold: int = 20  # Min chars in desc to skip OCR
    max_images_per_post: int = 3  # Max images to process per post
    ocr_timeout: float = 30.0  # Timeout per image in seconds
    
    # Cache settings
    cache_enabled: bool = True
    cache_expiration_days: int = 30
    cache_dir: str = "data/ocr_cache"
    
    # PaddleOCR specific
    paddleocr_lang: str = 'ch'  # Chinese
    paddleocr_use_gpu: bool = False  # Windows compatibility
    paddleocr_use_angle_cls: bool = True  # Handle rotated text
    
    # Tesseract specific
    tesseract_lang: str = 'chi_sim+chi_tra+eng'
    tesseract_config: str = '--psm 6'  # Assume uniform block of text
    
    @classmethod
    def from_app_config(cls, app_config) -> 'OCRConfig':
        """Load OCR config from application config"""
        return cls(
            enabled=getattr(app_config, 'OCR_ENABLED', True),
            engine=getattr(app_config, 'OCR_ENGINE', 'paddleocr'),
            text_threshold=getattr(app_config, 'OCR_TEXT_THRESHOLD', 20),
            max_images_per_post=getattr(app_config, 'OCR_MAX_IMAGES', 3),
            ocr_timeout=getattr(app_config, 'OCR_TIMEOUT', 30.0),
            cache_enabled=getattr(app_config, 'OCR_CACHE_ENABLED', True),
            cache_expiration_days=getattr(app_config, 'OCR_CACHE_EXPIRATION_DAYS', 30),
        )


# ============================================================================
# OCR Metrics
# ============================================================================

@dataclass
class OCRMetrics:
    """OCR performance metrics"""
    
    images_processed: int = 0
    images_cached: int = 0
    images_failed: int = 0
    total_processing_time: float = 0.0
    processing_times: List[float] = field(default_factory=list)
    
    def record_success(self, processing_time: float, from_cache: bool):
        """Record successful OCR processing"""
        self.images_processed += 1
        if from_cache:
            self.images_cached += 1
        else:
            self.total_processing_time += processing_time
            self.processing_times.append(processing_time)
    
    def record_failure(self):
        """Record OCR processing failure"""
        self.images_failed += 1
    
    def get_stats(self) -> Dict:
        """
        Return statistics dictionary.
        
        Returns:
        {
            "images_processed": 150,
            "images_cached": 45,
            "images_failed": 5,
            "cache_hit_rate": 0.30,
            "success_rate": 0.967,
            "avg_processing_time": 2.5,
            "total_processing_time": 262.5
        }
        """
        total_attempts = self.images_processed + self.images_failed
        non_cached = self.images_processed - self.images_cached
        
        return {
            "images_processed": self.images_processed,
            "images_cached": self.images_cached,
            "images_failed": self.images_failed,
            "cache_hit_rate": self.images_cached / total_attempts if total_attempts > 0 else 0.0,
            "success_rate": self.images_processed / total_attempts if total_attempts > 0 else 0.0,
            "avg_processing_time": (
                self.total_processing_time / non_cached if non_cached > 0 else 0.0
            ),
            "total_processing_time": self.total_processing_time
        }
    
    def reset(self):
        """Reset all metrics"""
        self.images_processed = 0
        self.images_cached = 0
        self.images_failed = 0
        self.total_processing_time = 0.0
        self.processing_times.clear()


# ============================================================================
# Content Merger
# ============================================================================

class ContentMerger:
    """Merges OCR extracted text with MediaContent"""
    
    @staticmethod
    def merge(content, extracted_texts: List[Tuple[int, str, float]]):
        """
        Merge extracted texts into MediaContent.
        
        Args:
            content: Original MediaContent (from media_crawler)
            extracted_texts: List of (image_index, text, confidence) tuples
        
        Returns:
            Updated MediaContent with merged text
        
        Merging strategy:
        1. Preserve original title and desc
        2. Append section header: "\n\n[图片文字内容]"
        3. For each extracted text:
           - Add label: "图片{index+1}文字: "
           - Add extracted text
           - Add confidence if < 0.6: " (置信度: {conf:.0%})"
        4. Ensure final content is not empty
        """
        # Create a copy to avoid modifying original
        merged_content = deepcopy(content)
        
        # If no extracted texts, return original
        if not extracted_texts:
            return merged_content
        
        # Filter out empty texts
        valid_texts = [(idx, text, conf) for idx, text, conf in extracted_texts if text.strip()]
        
        if not valid_texts:
            return merged_content
        
        # Build merged content
        content_parts = [merged_content.content] if merged_content.content else []
        
        # Add section header
        content_parts.append("\n[图片文字内容]")
        
        # Add each extracted text
        for image_index, text, confidence in valid_texts:
            # Label with image number
            label = f"图片{image_index + 1}文字: "
            
            # Add confidence indicator for low confidence
            if confidence < 0.6:
                confidence_note = f" (置信度: {confidence:.0%})"
                content_parts.append(f"{label}{text}{confidence_note}")
            else:
                content_parts.append(f"{label}{text}")
        
        # Combine all parts
        merged_content.content = "\n\n".join(content_parts)
        
        # Ensure content is not empty
        if not merged_content.content.strip():
            merged_content.content = "该笔记内容为空"
        
        return merged_content

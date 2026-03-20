"""
OCR (Optical Character Recognition) services for extracting text from images.

This package provides OCR capabilities for the MediaCrawler service to extract
text content from images in 小红书 posts where text is embedded in images.
"""

from .ocr_engine import OCREngine, OCRResult
from .ocr_exceptions import (
    OCRException,
    OCREngineInitError,
    OCRProcessingError,
    OCRTimeoutError,
    OCRCacheError
)
from .paddleocr_engine import PaddleOCREngine
from .tesseract_engine import TesseractOCREngine
from .ocr_cache import OCRCache
from .ocr_components import OCRConfig, OCRMetrics, ContentMerger
from .ocr_processor import OCRProcessor

__all__ = [
    'OCREngine',
    'OCRResult',
    'OCRException',
    'OCREngineInitError',
    'OCRProcessingError',
    'OCRTimeoutError',
    'OCRCacheError',
    'PaddleOCREngine',
    'TesseractOCREngine',
    'OCRCache',
    'OCRConfig',
    'OCRMetrics',
    'ContentMerger',
    'OCRProcessor',
]

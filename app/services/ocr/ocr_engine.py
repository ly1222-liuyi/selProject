"""
OCR Engine abstract base class and data models.

Provides a unified interface for different OCR backends (PaddleOCR, Tesseract, Cloud APIs).
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Optional


@dataclass
class OCRResult:
    """
    Result from OCR processing.
    
    Attributes:
        text: Extracted text content
        confidence: Confidence score (0.0-1.0)
        success: Whether extraction succeeded
        error_message: Error message if failed
    """
    text: str
    confidence: float
    success: bool
    error_message: Optional[str] = None


class OCREngine(ABC):
    """
    Abstract base class for OCR engines.
    
    Provides a unified interface for different OCR backends, allowing
    the system to switch between PaddleOCR, Tesseract, or cloud services.
    """
    
    @abstractmethod
    async def initialize(self) -> bool:
        """
        Initialize the OCR engine.
        
        Returns:
            True if initialization succeeded, False otherwise
        """
        pass
    
    @abstractmethod
    async def extract_text(self, image_data: bytes) -> OCRResult:
        """
        Extract text from image binary data.
        
        Args:
            image_data: Image binary data (JPEG, PNG, etc.)
            
        Returns:
            OCRResult with extracted text and confidence score
        """
        pass
    
    @abstractmethod
    async def close(self):
        """Clean up resources."""
        pass

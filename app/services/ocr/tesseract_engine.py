"""
Tesseract OCR engine implementation.

Provides OCR capabilities using Tesseract OCR as a fallback option when PaddleOCR is unavailable.
"""

import logging
import asyncio
from typing import Optional
from io import BytesIO
from PIL import Image

from .ocr_engine import OCREngine, OCRResult
from .ocr_exceptions import OCREngineInitError, OCRProcessingError

logger = logging.getLogger(__name__)


class TesseractOCREngine(OCREngine):
    """
    Tesseract OCR engine for text recognition.
    
    Features:
    - Widely available and easy to install
    - Supports multiple languages including Chinese
    - Lower accuracy than PaddleOCR but more compatible
    - Good fallback option
    """
    
    def __init__(
        self,
        lang: str = 'chi_sim+chi_tra+eng',
        config: str = '--psm 6'
    ):
        """
        Initialize Tesseract OCR engine configuration.
        
        Args:
            lang: Language codes (e.g., 'chi_sim+chi_tra+eng' for Chinese and English)
            config: Tesseract configuration string (--psm 6 assumes uniform block of text)
        """
        self.lang = lang
        self.config = config
        self.initialized = False
    
    async def initialize(self) -> bool:
        """
        Initialize the Tesseract OCR engine.
        
        Returns:
            True if initialization succeeded, False otherwise
        """
        try:
            # Import pytesseract (lazy import)
            import pytesseract
            
            # Verify Tesseract is installed by getting version
            loop = asyncio.get_event_loop()
            version = await loop.run_in_executor(
                None,
                pytesseract.get_tesseract_version
            )
            
            self.initialized = True
            logger.info(f"Tesseract OCR engine initialized successfully (version={version}, lang={self.lang})")
            return True
            
        except ImportError as e:
            logger.error(f"pytesseract not installed: {e}")
            raise OCREngineInitError(f"pytesseract library not available: {e}")
        except Exception as e:
            logger.error(f"Failed to initialize Tesseract: {e}")
            raise OCREngineInitError(f"Tesseract initialization failed: {e}")
    
    async def extract_text(self, image_data: bytes) -> OCRResult:
        """
        Extract text from image binary data.
        
        Args:
            image_data: Image binary data (JPEG, PNG, etc.)
            
        Returns:
            OCRResult with extracted text and confidence score
        """
        if not self.initialized:
            return OCRResult(
                text="",
                confidence=0.0,
                success=False,
                error_message="OCR engine not initialized"
            )
        
        try:
            import pytesseract
            
            # Convert bytes to PIL Image
            image = Image.open(BytesIO(image_data))
            
            # Run OCR in thread pool to avoid blocking
            loop = asyncio.get_event_loop()
            
            # Get text
            text = await loop.run_in_executor(
                None,
                lambda: pytesseract.image_to_string(
                    image,
                    lang=self.lang,
                    config=self.config
                )
            )
            
            # Get confidence data
            try:
                data = await loop.run_in_executor(
                    None,
                    lambda: pytesseract.image_to_data(
                        image,
                        lang=self.lang,
                        config=self.config,
                        output_type=pytesseract.Output.DICT
                    )
                )
                
                # Calculate average confidence from word-level confidences
                confidences = [
                    float(conf) / 100.0  # Convert to 0-1 range
                    for conf in data.get('conf', [])
                    if conf != -1  # -1 means no confidence available
                ]
                
                avg_confidence = sum(confidences) / len(confidences) if confidences else 0.0
                
            except Exception as conf_error:
                logger.warning(f"Could not get confidence data: {conf_error}")
                avg_confidence = 0.5  # Default confidence when unavailable
            
            # Clean up text
            text = text.strip()
            
            return OCRResult(
                text=text,
                confidence=avg_confidence,
                success=True,
                error_message=None
            )
            
        except Exception as e:
            logger.error(f"Tesseract OCR processing error: {e}")
            return OCRResult(
                text="",
                confidence=0.0,
                success=False,
                error_message=f"OCR processing failed: {str(e)}"
            )
    
    async def close(self):
        """Clean up resources."""
        self.initialized = False
        logger.info("Tesseract OCR engine closed")

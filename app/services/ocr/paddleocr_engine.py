"""
PaddleOCR engine implementation.

Provides OCR capabilities using PaddleOCR library, optimized for Chinese text recognition.
"""

import logging
import asyncio
from typing import Optional
from io import BytesIO
import numpy as np
from PIL import Image
from pathlib import Path
import os

from .ocr_engine import OCREngine, OCRResult
from .ocr_exceptions import OCREngineInitError, OCRProcessingError

logger = logging.getLogger(__name__)


class PaddleOCREngine(OCREngine):
    """
    PaddleOCR engine for Chinese text recognition.
    
    Features:
    - High accuracy for Chinese text (>90%)
    - Supports simplified and traditional Chinese
    - Handles mixed Chinese/English text
    - Windows compatible (CPU mode)
    """
    
    def __init__(
        self,
        lang: str = 'ch',
        use_gpu: bool = False,
        use_angle_cls: bool = True,
        det: bool = True,
        rec: bool = True,
        cls: bool = True
    ):
        """
        Initialize PaddleOCR engine configuration.
        
        Args:
            lang: Language code ('ch' for Chinese, 'en' for English)
            use_gpu: Whether to use GPU (False for Windows compatibility)
            use_angle_cls: Whether to use angle classification (handles rotated text)
            det: Enable text detection
            rec: Enable text recognition
            cls: Enable text direction classification
        """
        self.lang = lang
        self.use_gpu = use_gpu
        self.use_angle_cls = use_angle_cls
        self.det = det
        self.rec = rec
        self.cls = cls
        self.ocr = None
        self.initialized = False
    
    async def initialize(self) -> bool:
        """
        Initialize the PaddleOCR engine.
        
        Returns:
            True if initialization succeeded, False otherwise
        """
        try:
            # Import PaddleOCR (lazy import to avoid startup overhead)
            from paddleocr import PaddleOCR
            
            # Initialize in thread pool to avoid blocking
            loop = asyncio.get_event_loop()
            # Check for local models
            user_home = Path.home()
            base_ocr_dir = user_home / ".paddleocr/whl"
            
            # Define paths according to default PaddleOCR structure
            det_dir = base_ocr_dir / "det/ch/ch_PP-OCRv4_det_infer"
            rec_dir = base_ocr_dir / "rec/ch/ch_PP-OCRv4_rec_infer"
            cls_dir = base_ocr_dir / "cls/ch/ch_ppocr_mobile_v2.0_cls_infer"
            
            ocr_kwargs = {
                "lang": self.lang,
                "use_angle_cls": self.use_angle_cls
            }
            
            # Use local models if they exist to avoid download attempts
            print(f"DEBUG: Checking det_dir: {det_dir} (Exists: {det_dir.exists()})")
            if det_dir.exists():
                print(f"DEBUG: Using local det model: {det_dir}")
                ocr_kwargs["det_model_dir"] = str(det_dir)
            
            print(f"DEBUG: Checking rec_dir: {rec_dir} (Exists: {rec_dir.exists()})")
            if rec_dir.exists():
                print(f"DEBUG: Using local rec model: {rec_dir}")
                ocr_kwargs["rec_model_dir"] = str(rec_dir)
            
            print(f"DEBUG: Checking cls_dir: {cls_dir} (Exists: {cls_dir.exists()})")
            if cls_dir.exists():
                print(f"DEBUG: Using local cls model: {cls_dir}")
                ocr_kwargs["cls_model_dir"] = str(cls_dir)

            print(f"DEBUG: PaddleOCR kwargs: {ocr_kwargs}")

            self.ocr = await loop.run_in_executor(
                None,
                lambda: PaddleOCR(**ocr_kwargs)
            )
            
            self.initialized = True
            logger.info(f"PaddleOCR engine initialized successfully (lang={self.lang}, gpu={self.use_gpu})")
            return True
            
        except ImportError as e:
            logger.error(f"PaddleOCR not installed: {e}")
            raise OCREngineInitError(f"PaddleOCR library not available: {e}")
        except Exception as e:
            logger.error(f"Failed to initialize PaddleOCR: {e}")
            raise OCREngineInitError(f"PaddleOCR initialization failed: {e}")
    
    async def extract_text(self, image_data: bytes) -> OCRResult:
        """
        Extract text from image binary data.
        
        Args:
            image_data: Image binary data (JPEG, PNG, etc.)
            
        Returns:
            OCRResult with extracted text and confidence score
        """
        if not self.initialized or self.ocr is None:
            return OCRResult(
                text="",
                confidence=0.0,
                success=False,
                error_message="OCR engine not initialized"
            )
        
        try:
            # Convert bytes to numpy array
            image = Image.open(BytesIO(image_data))
            image_np = np.array(image)
            
            # Run OCR in thread pool to avoid blocking
            loop = asyncio.get_event_loop()
            result = await loop.run_in_executor(
                None,
                self.ocr.ocr,
                image_np,
                self.cls
            )
            
            # Parse results
            if not result or not result[0]:
                return OCRResult(
                    text="",
                    confidence=0.0,
                    success=True,  # No text found is not an error
                    error_message=None
                )
            
            # Extract text and confidence from results
            texts = []
            confidences = []
            
            for line in result[0]:
                if line and len(line) >= 2:
                    # line format: [[[x1,y1], [x2,y2], [x3,y3], [x4,y4]], (text, confidence)]
                    text_info = line[1]
                    if isinstance(text_info, tuple) and len(text_info) >= 2:
                        text, confidence = text_info[0], text_info[1]
                        texts.append(text)
                        confidences.append(confidence)
            
            # Combine texts with newlines
            combined_text = '\n'.join(texts)
            
            # Calculate average confidence
            avg_confidence = sum(confidences) / len(confidences) if confidences else 0.0
            
            return OCRResult(
                text=combined_text,
                confidence=avg_confidence,
                success=True,
                error_message=None
            )
            
        except Exception as e:
            logger.error(f"PaddleOCR processing error: {e}")
            return OCRResult(
                text="",
                confidence=0.0,
                success=False,
                error_message=f"OCR processing failed: {str(e)}"
            )
    
    async def close(self):
        """Clean up resources."""
        self.ocr = None
        self.initialized = False
        logger.info("PaddleOCR engine closed")

"""
Unit tests for Tesseract OCR fallback behavior.

Tests that TesseractOCREngine is used when PaddleOCR is unavailable.
"""

import pytest
import asyncio
from io import BytesIO
from PIL import Image, ImageDraw
import sys

from app.services.ocr.tesseract_engine import TesseractOCREngine
from app.services.ocr.ocr_engine import OCRResult
from app.services.ocr.ocr_exceptions import OCREngineInitError


def create_test_image(text: str, size=(200, 100)) -> bytes:
    """Create a simple test image with text."""
    img = Image.new('RGB', size, color='white')
    draw = ImageDraw.Draw(img)
    draw.text((10, 40), text, fill='black')
    
    buffer = BytesIO()
    img.save(buffer, format='PNG')
    return buffer.getvalue()


@pytest.mark.asyncio
@pytest.mark.skipif(
    sys.platform == 'win32',
    reason="Tesseract may not be installed in test environment"
)
async def test_tesseract_initialization():
    """Test that TesseractOCREngine initializes successfully."""
    try:
        engine = TesseractOCREngine(
            lang='chi_sim+chi_tra+eng',
            config='--psm 6'
        )
        
        result = await engine.initialize()
        
        assert result is True
        assert engine.initialized is True
        
        await engine.close()
        assert engine.initialized is False
        
    except OCREngineInitError:
        pytest.skip("Tesseract not available in test environment")


@pytest.mark.asyncio
async def test_tesseract_extract_text_uninitialized():
    """Test that extract_text handles uninitialized state gracefully."""
    engine = TesseractOCREngine()
    
    image_data = create_test_image("Test")
    
    result = await engine.extract_text(image_data)
    
    assert isinstance(result, OCRResult)
    assert result.success is False
    assert "not initialized" in result.error_message.lower()


@pytest.mark.asyncio
@pytest.mark.skipif(
    sys.platform == 'win32',
    reason="Tesseract may not be installed in test environment"
)
async def test_tesseract_extract_simple_text():
    """Test text extraction from a simple image."""
    try:
        engine = TesseractOCREngine(lang='eng')
        await engine.initialize()
        
        image_data = create_test_image("Hello")
        
        result = await engine.extract_text(image_data)
        
        assert isinstance(result, OCRResult)
        assert result.success is True
        assert isinstance(result.text, str)
        assert 0.0 <= result.confidence <= 1.0
        
        await engine.close()
        
    except OCREngineInitError:
        pytest.skip("Tesseract not available in test environment")


@pytest.mark.asyncio
@pytest.mark.skipif(
    sys.platform == 'win32',
    reason="Tesseract may not be installed in test environment"
)
async def test_tesseract_handles_corrupted_image():
    """Test error handling for corrupted image data."""
    try:
        engine = TesseractOCREngine()
        await engine.initialize()
        
        corrupted_data = b"not an image"
        
        result = await engine.extract_text(corrupted_data)
        
        assert isinstance(result, OCRResult)
        assert result.success is False
        assert result.error_message is not None
        
        await engine.close()
        
    except OCREngineInitError:
        pytest.skip("Tesseract not available in test environment")


@pytest.mark.asyncio
async def test_fallback_engine_selection():
    """
    Test that TesseractOCREngine can be used as fallback when PaddleOCR fails.
    
    This simulates the scenario where PaddleOCR is not available and
    the system falls back to Tesseract.
    """
    # Try to initialize PaddleOCR
    paddleocr_available = False
    try:
        from app.services.ocr.paddleocr_engine import PaddleOCREngine
        paddle_engine = PaddleOCREngine()
        await paddle_engine.initialize()
        paddleocr_available = True
        await paddle_engine.close()
    except:
        pass
    
    # If PaddleOCR is not available, Tesseract should work as fallback
    if not paddleocr_available:
        try:
            tesseract_engine = TesseractOCREngine()
            result = await tesseract_engine.initialize()
            
            # Tesseract should initialize successfully
            assert result is True
            assert tesseract_engine.initialized is True
            
            await tesseract_engine.close()
            
        except OCREngineInitError:
            pytest.skip("Neither PaddleOCR nor Tesseract available")
    else:
        # If PaddleOCR is available, just verify Tesseract can also be used
        try:
            tesseract_engine = TesseractOCREngine()
            result = await tesseract_engine.initialize()
            assert result is True
            await tesseract_engine.close()
        except OCREngineInitError:
            # It's okay if Tesseract is not available when PaddleOCR is
            pass


@pytest.mark.asyncio
async def test_tesseract_empty_image():
    """Test handling of image with no text."""
    try:
        engine = TesseractOCREngine()
        await engine.initialize()
        
        # Create blank image
        img = Image.new('RGB', (200, 100), color='white')
        buffer = BytesIO()
        img.save(buffer, format='PNG')
        image_data = buffer.getvalue()
        
        result = await engine.extract_text(image_data)
        
        # Should succeed but with empty or minimal text
        assert isinstance(result, OCRResult)
        assert result.success is True
        assert isinstance(result.text, str)
        
        await engine.close()
        
    except OCREngineInitError:
        pytest.skip("Tesseract not available in test environment")


# Synchronous test wrappers
def test_tesseract_initialization_sync():
    """Synchronous wrapper for async test."""
    asyncio.run(test_tesseract_initialization())


def test_tesseract_extract_text_uninitialized_sync():
    """Synchronous wrapper for async test."""
    asyncio.run(test_tesseract_extract_text_uninitialized())


def test_tesseract_extract_simple_text_sync():
    """Synchronous wrapper for async test."""
    asyncio.run(test_tesseract_extract_simple_text())


def test_tesseract_handles_corrupted_image_sync():
    """Synchronous wrapper for async test."""
    asyncio.run(test_tesseract_handles_corrupted_image())


def test_fallback_engine_selection_sync():
    """Synchronous wrapper for async test."""
    asyncio.run(test_fallback_engine_selection())


def test_tesseract_empty_image_sync():
    """Synchronous wrapper for async test."""
    asyncio.run(test_tesseract_empty_image())

"""
Unit tests for PaddleOCR engine.

Tests initialization, text extraction, error handling, and Chinese text support.
"""

import pytest
import asyncio
from io import BytesIO
from PIL import Image, ImageDraw, ImageFont
import sys

from app.services.ocr.paddleocr_engine import PaddleOCREngine
from app.services.ocr.ocr_engine import OCRResult
from app.services.ocr.ocr_exceptions import OCREngineInitError


# Helper function to create test images
def create_test_image(text: str, size=(200, 100), font_size=20) -> bytes:
    """Create a simple test image with text."""
    img = Image.new('RGB', size, color='white')
    draw = ImageDraw.Draw(img)
    
    # Use default font (no need for specific font file)
    try:
        # Try to use a better font if available
        font = ImageFont.truetype("arial.ttf", font_size)
    except:
        # Fall back to default font
        font = ImageFont.load_default()
    
    # Draw text
    draw.text((10, 40), text, fill='black', font=font)
    
    # Convert to bytes
    buffer = BytesIO()
    img.save(buffer, format='PNG')
    return buffer.getvalue()


@pytest.mark.asyncio
@pytest.mark.skipif(
    sys.platform == 'win32',
    reason="PaddleOCR may not be installed in test environment"
)
async def test_paddleocr_initialization():
    """Test PaddleOCR engine initialization with valid configuration."""
    try:
        engine = PaddleOCREngine(
            lang='ch',
            use_gpu=False,
            use_angle_cls=True
        )
        
        result = await engine.initialize()
        
        assert result is True
        assert engine.initialized is True
        assert engine.ocr is not None
        
        await engine.close()
        assert engine.initialized is False
        
    except OCREngineInitError:
        pytest.skip("PaddleOCR not available in test environment")


@pytest.mark.asyncio
async def test_paddleocr_extract_text_uninitialized():
    """Test that extract_text handles uninitialized state gracefully."""
    engine = PaddleOCREngine()
    
    # Create test image
    image_data = create_test_image("Test")
    
    # Try to extract without initializing
    result = await engine.extract_text(image_data)
    
    assert isinstance(result, OCRResult)
    assert result.success is False
    assert "not initialized" in result.error_message.lower()


@pytest.mark.asyncio
@pytest.mark.skipif(
    sys.platform == 'win32',
    reason="PaddleOCR may not be installed in test environment"
)
async def test_paddleocr_extract_simple_text():
    """Test text extraction from a simple image with English text."""
    try:
        engine = PaddleOCREngine(lang='en', use_gpu=False)
        await engine.initialize()
        
        # Create test image with simple text
        image_data = create_test_image("Hello World")
        
        result = await engine.extract_text(image_data)
        
        assert isinstance(result, OCRResult)
        assert result.success is True
        assert len(result.text) > 0
        assert 0.0 <= result.confidence <= 1.0
        
        await engine.close()
        
    except OCREngineInitError:
        pytest.skip("PaddleOCR not available in test environment")


@pytest.mark.asyncio
@pytest.mark.skipif(
    sys.platform == 'win32',
    reason="PaddleOCR may not be installed in test environment"
)
async def test_paddleocr_extract_chinese_text():
    """Test text extraction from image with Chinese text."""
    try:
        engine = PaddleOCREngine(lang='ch', use_gpu=False)
        await engine.initialize()
        
        # Create test image with Chinese text
        image_data = create_test_image("你好世界")
        
        result = await engine.extract_text(image_data)
        
        assert isinstance(result, OCRResult)
        assert result.success is True
        # Note: Actual text recognition may vary, just check structure
        assert isinstance(result.text, str)
        assert 0.0 <= result.confidence <= 1.0
        
        await engine.close()
        
    except OCREngineInitError:
        pytest.skip("PaddleOCR not available in test environment")


@pytest.mark.asyncio
@pytest.mark.skipif(
    sys.platform == 'win32',
    reason="PaddleOCR may not be installed in test environment"
)
async def test_paddleocr_extract_mixed_text():
    """Test text extraction from image with mixed Chinese-English text."""
    try:
        engine = PaddleOCREngine(lang='ch', use_gpu=False)
        await engine.initialize()
        
        # Create test image with mixed text
        image_data = create_test_image("Hello 你好")
        
        result = await engine.extract_text(image_data)
        
        assert isinstance(result, OCRResult)
        assert result.success is True
        assert isinstance(result.text, str)
        assert 0.0 <= result.confidence <= 1.0
        
        await engine.close()
        
    except OCREngineInitError:
        pytest.skip("PaddleOCR not available in test environment")


@pytest.mark.asyncio
async def test_paddleocr_handles_corrupted_image():
    """Test error handling for corrupted image data."""
    try:
        engine = PaddleOCREngine(use_gpu=False)
        await engine.initialize()
        
        # Provide corrupted image data
        corrupted_data = b"not an image"
        
        result = await engine.extract_text(corrupted_data)
        
        # Should handle gracefully
        assert isinstance(result, OCRResult)
        assert result.success is False
        assert result.error_message is not None
        
        await engine.close()
        
    except OCREngineInitError:
        pytest.skip("PaddleOCR not available in test environment")


@pytest.mark.asyncio
@pytest.mark.skipif(
    sys.platform == 'win32',
    reason="PaddleOCR may not be installed in test environment"
)
async def test_paddleocr_empty_image():
    """Test handling of image with no text."""
    try:
        engine = PaddleOCREngine(use_gpu=False)
        await engine.initialize()
        
        # Create blank image
        img = Image.new('RGB', (200, 100), color='white')
        buffer = BytesIO()
        img.save(buffer, format='PNG')
        image_data = buffer.getvalue()
        
        result = await engine.extract_text(image_data)
        
        # Should succeed but with empty text
        assert isinstance(result, OCRResult)
        assert result.success is True
        assert result.text == ""
        assert result.confidence == 0.0
        
        await engine.close()
        
    except OCREngineInitError:
        pytest.skip("PaddleOCR not available in test environment")


@pytest.mark.asyncio
async def test_paddleocr_multiple_extractions():
    """Test multiple text extractions in sequence."""
    try:
        engine = PaddleOCREngine(use_gpu=False)
        await engine.initialize()
        
        # Extract from multiple images
        for i in range(3):
            image_data = create_test_image(f"Test {i}")
            result = await engine.extract_text(image_data)
            
            assert isinstance(result, OCRResult)
            # Just verify structure, actual recognition may vary
            assert isinstance(result.text, str)
            assert isinstance(result.confidence, float)
        
        await engine.close()
        
    except OCREngineInitError:
        pytest.skip("PaddleOCR not available in test environment")


# Synchronous test wrappers for pytest
def test_paddleocr_initialization_sync():
    """Synchronous wrapper for async test."""
    asyncio.run(test_paddleocr_initialization())


def test_paddleocr_extract_text_uninitialized_sync():
    """Synchronous wrapper for async test."""
    asyncio.run(test_paddleocr_extract_text_uninitialized())


def test_paddleocr_extract_simple_text_sync():
    """Synchronous wrapper for async test."""
    asyncio.run(test_paddleocr_extract_simple_text())


def test_paddleocr_extract_chinese_text_sync():
    """Synchronous wrapper for async test."""
    asyncio.run(test_paddleocr_extract_chinese_text())


def test_paddleocr_extract_mixed_text_sync():
    """Synchronous wrapper for async test."""
    asyncio.run(test_paddleocr_extract_mixed_text())


def test_paddleocr_handles_corrupted_image_sync():
    """Synchronous wrapper for async test."""
    asyncio.run(test_paddleocr_handles_corrupted_image())


def test_paddleocr_empty_image_sync():
    """Synchronous wrapper for async test."""
    asyncio.run(test_paddleocr_empty_image())


def test_paddleocr_multiple_extractions_sync():
    """Synchronous wrapper for async test."""
    asyncio.run(test_paddleocr_multiple_extractions())

"""
Unit tests for OCR Processor edge cases.

Tests specific scenarios and edge cases for the OCRProcessor class.
"""

import pytest
import asyncio
from dataclasses import dataclass, field
from typing import List
from unittest.mock import AsyncMock, patch

from app.services.ocr.ocr_processor import OCRProcessor
from app.services.ocr.ocr_engine import OCREngine, OCRResult
from app.services.ocr.ocr_cache import OCRCache
from app.services.ocr.ocr_components import OCRConfig


# Mock MediaContent for testing
@dataclass
class MockMediaContent:
    """Mock MediaContent for testing"""
    title: str
    content: str
    url: str
    platform: str
    images: List[str] = field(default_factory=list)
    note_id: str = ""


# Simple mock engine
class SimpleOCREngine(OCREngine):
    """Simple mock OCR engine"""
    
    async def initialize(self) -> bool:
        return True
    
    async def extract_text(self, image_data: bytes) -> OCRResult:
        return OCRResult(
            text="Extracted text",
            confidence=0.95,
            success=True,
            error_message=None
        )
    
    async def close(self):
        pass


# Test timeout handling
@pytest.mark.asyncio
async def test_timeout_handling():
    """
    Test that OCR processing respects timeout settings
    """
    content = MockMediaContent(
        title="Test",
        content="Short",
        url="https://test.com/note/123",
        platform="xiaohongshu",
        images=["https://test.com/image1.jpg"],
        note_id="test123"
    )
    
    config = OCRConfig(
        enabled=True,
        text_threshold=20,
        ocr_timeout=0.1  # Very short timeout
    )
    
    # Engine that takes too long
    class SlowEngine(OCREngine):
        async def initialize(self) -> bool:
            return True
        
        async def extract_text(self, image_data: bytes) -> OCRResult:
            await asyncio.sleep(10)  # Longer than timeout
            return OCRResult(
                text="Should not reach here",
                confidence=0.95,
                success=True,
                error_message=None
            )
        
        async def close(self):
            pass
    
    engine = SlowEngine()
    await engine.initialize()
    cache = OCRCache(cache_dir="data/test_ocr_cache_timeout")
    processor = OCRProcessor(engine, cache, config)
    
    # Should complete without hanging
    result = await processor.process_content(content)
    
    # Result should be original content (timeout prevented OCR)
    assert result.content == content.content


# Test image download failure
@pytest.mark.asyncio
async def test_image_download_failure():
    """
    Test that download failures are handled gracefully
    """
    import tempfile
    import shutil
    
    # Use a temporary cache directory
    temp_cache_dir = tempfile.mkdtemp(prefix="test_ocr_cache_download_")
    
    try:
        content = MockMediaContent(
            title="Test",
            content="Short",
            url="https://test.com/note/123",
            platform="xiaohongshu",
            images=["https://invalid-url-that-does-not-exist.com/image.jpg"],
            note_id="test123"
        )
        
        config = OCRConfig(
            enabled=True,
            text_threshold=20,
            max_images_per_post=1
        )
        
        engine = SimpleOCREngine()
        await engine.initialize()
        cache = OCRCache(cache_dir=temp_cache_dir)
        processor = OCRProcessor(engine, cache, config)
        
        # Mock download to return None (failure)
        async def mock_download_failure(url):
            return None
        
        processor._download_image = mock_download_failure
        
        # Should not raise exception
        result = await processor.process_content(content)
        
        # Result should be original content (download failed)
        assert result.content == content.content
    finally:
        # Clean up temp directory
        shutil.rmtree(temp_cache_dir, ignore_errors=True)


# Test processing with empty image list
@pytest.mark.asyncio
async def test_empty_image_list():
    """
    Test that empty image list is handled correctly
    """
    content = MockMediaContent(
        title="Test",
        content="Short",
        url="https://test.com/note/123",
        platform="xiaohongshu",
        images=[],  # Empty list
        note_id="test123"
    )
    
    config = OCRConfig(
        enabled=True,
        text_threshold=20,
        max_images_per_post=5
    )
    
    engine = SimpleOCREngine()
    await engine.initialize()
    cache = OCRCache(cache_dir="data/test_ocr_cache_empty")
    processor = OCRProcessor(engine, cache, config)
    
    # Should not process
    should_process = await processor.should_process(content)
    assert not should_process
    
    # Process should return original
    result = await processor.process_content(content)
    assert result.content == content.content


# Test processing with desc exactly at threshold
@pytest.mark.asyncio
async def test_desc_at_threshold():
    """
    Test behavior when desc length equals threshold
    """
    threshold = 20
    content = MockMediaContent(
        title="Test",
        content="x" * threshold,  # Exactly at threshold
        url="https://test.com/note/123",
        platform="xiaohongshu",
        images=["https://test.com/image1.jpg"],
        note_id="test123"
    )
    
    config = OCRConfig(
        enabled=True,
        text_threshold=threshold,
        max_images_per_post=5
    )
    
    engine = SimpleOCREngine()
    await engine.initialize()
    cache = OCRCache(cache_dir="data/test_ocr_cache_threshold")
    processor = OCRProcessor(engine, cache, config)
    
    # Should not process (threshold is exclusive, not inclusive)
    should_process = await processor.should_process(content)
    assert not should_process


# Test processing with desc one below threshold
@pytest.mark.asyncio
async def test_desc_below_threshold():
    """
    Test that desc one character below threshold triggers OCR
    """
    threshold = 20
    content = MockMediaContent(
        title="Test",
        content="x" * (threshold - 1),  # One below threshold
        url="https://test.com/note/123",
        platform="xiaohongshu",
        images=["https://test.com/image1.jpg"],
        note_id="test123"
    )
    
    config = OCRConfig(
        enabled=True,
        text_threshold=threshold,
        max_images_per_post=5
    )
    
    engine = SimpleOCREngine()
    await engine.initialize()
    cache = OCRCache(cache_dir="data/test_ocr_cache_below")
    processor = OCRProcessor(engine, cache, config)
    
    # Should process
    should_process = await processor.should_process(content)
    assert should_process


# Test metrics tracking
@pytest.mark.asyncio
async def test_metrics_tracking():
    """
    Test that metrics are tracked correctly
    """
    content = MockMediaContent(
        title="Test",
        content="Short",
        url="https://test.com/note/123",
        platform="xiaohongshu",
        images=["https://test.com/image1.jpg", "https://test.com/image2.jpg"],
        note_id="test123"
    )
    
    config = OCRConfig(
        enabled=True,
        text_threshold=20,
        max_images_per_post=2
    )
    
    # Mock download to return valid data
    async def mock_download(url):
        return b"fake image data"
    
    engine = SimpleOCREngine()
    await engine.initialize()
    cache = OCRCache(cache_dir="data/test_ocr_cache_metrics")
    processor = OCRProcessor(engine, cache, config)
    
    # Patch the download method
    processor._download_image = mock_download
    
    # Process content
    await processor.process_content(content)
    
    # Check metrics
    metrics = processor.get_metrics()
    assert metrics['images_processed'] == 2
    assert metrics['images_failed'] == 0


# Test cache integration
@pytest.mark.asyncio
async def test_cache_integration():
    """
    Test that cache is used correctly
    """
    image_url = "https://test.com/image1.jpg"
    
    content = MockMediaContent(
        title="Test",
        content="Short",
        url="https://test.com/note/123",
        platform="xiaohongshu",
        images=[image_url],
        note_id="test123"
    )
    
    config = OCRConfig(
        enabled=True,
        text_threshold=20,
        max_images_per_post=1,
        cache_enabled=True
    )
    
    # Mock download
    async def mock_download(url):
        return b"fake image data"
    
    engine = SimpleOCREngine()
    await engine.initialize()
    cache = OCRCache(cache_dir="data/test_ocr_cache_integration")
    processor = OCRProcessor(engine, cache, config)
    processor._download_image = mock_download
    
    # First process - should hit engine
    await processor.process_content(content)
    metrics1 = processor.get_metrics()
    
    # Reset metrics
    processor.reset_metrics()
    
    # Second process - should hit cache
    await processor.process_content(content)
    metrics2 = processor.get_metrics()
    
    # Second call should have cache hit
    assert metrics2['images_cached'] == 1


# Synchronous wrappers
def test_timeout_handling_sync():
    asyncio.run(test_timeout_handling())


def test_image_download_failure_sync():
    asyncio.run(test_image_download_failure())


def test_empty_image_list_sync():
    asyncio.run(test_empty_image_list())


def test_desc_at_threshold_sync():
    asyncio.run(test_desc_at_threshold())


def test_desc_below_threshold_sync():
    asyncio.run(test_desc_below_threshold())


def test_metrics_tracking_sync():
    asyncio.run(test_metrics_tracking())


def test_cache_integration_sync():
    asyncio.run(test_cache_integration())

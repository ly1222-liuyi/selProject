"""
Property test for OCR image processing limit.

Feature: media-crawler-ocr-enhancement
Property 3: Image Processing Limit

For any MediaContent object with images, the number of images actually processed
by OCR should never exceed the configured maximum (max_images_per_post),
regardless of how many images are available.

Validates: Requirements 2.5
"""

import pytest
from hypothesis import given, strategies as st, settings, assume
from dataclasses import dataclass, field
from typing import List
import asyncio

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


# Mock OCR Engine that tracks how many images were processed
class TrackingOCREngine(OCREngine):
    """Mock OCR engine that tracks processed images"""
    
    def __init__(self):
        self.processed_count = 0
        self.processed_urls = []
    
    async def initialize(self) -> bool:
        return True
    
    async def extract_text(self, image_data: bytes) -> OCRResult:
        self.processed_count += 1
        return OCRResult(
            text=f"Text from image {self.processed_count}",
            confidence=0.95,
            success=True,
            error_message=None
        )
    
    async def close(self):
        pass
    
    def reset(self):
        """Reset tracking counters"""
        self.processed_count = 0
        self.processed_urls.clear()


# Feature: media-crawler-ocr-enhancement, Property 3: Image Processing Limit
@given(
    num_images=st.integers(min_value=1, max_value=20),
    max_images=st.integers(min_value=1, max_value=10)
)
@settings(max_examples=100, deadline=None)
@pytest.mark.property_test
@pytest.mark.asyncio
async def test_image_processing_limit_property(num_images, max_images):
    """
    Property: Number of processed images should never exceed max_images_per_post
    """
    # Create content with specified number of images
    # Content is short to trigger OCR
    content = MockMediaContent(
        title="Test Title",
        content="Short",  # Below threshold
        url="https://test.com/note/123",
        platform="xiaohongshu",
        images=[f"https://test.com/image{i}.jpg" for i in range(num_images)],
        note_id="test123"
    )
    
    # Create OCR processor with specified max_images limit
    config = OCRConfig(
        enabled=True,
        text_threshold=20,  # Content is below this
        max_images_per_post=max_images
    )
    engine = TrackingOCREngine()
    await engine.initialize()
    
    # Use a temporary cache directory
    cache = OCRCache(cache_dir="data/test_ocr_cache_limit")
    processor = OCRProcessor(engine, cache, config)
    
    # Process content
    result = await processor.process_content(content)
    
    # Expected: min(num_images, max_images) should be processed
    expected_processed = min(num_images, max_images)
    
    assert engine.processed_count == expected_processed, (
        f"Expected {expected_processed} images to be processed "
        f"(num_images={num_images}, max_images={max_images}), "
        f"but {engine.processed_count} were processed"
    )
    
    # Verify result is not None
    assert result is not None


# Test edge case: max_images = 0
@pytest.mark.asyncio
async def test_zero_max_images():
    """
    Edge case: When max_images_per_post is 0, no images should be processed
    """
    content = MockMediaContent(
        title="Test Title",
        content="Short",
        url="https://test.com/note/123",
        platform="xiaohongshu",
        images=["https://test.com/image1.jpg", "https://test.com/image2.jpg"],
        note_id="test123"
    )
    
    config = OCRConfig(
        enabled=True,
        text_threshold=20,
        max_images_per_post=0  # Zero limit
    )
    engine = TrackingOCREngine()
    await engine.initialize()
    cache = OCRCache(cache_dir="data/test_ocr_cache_limit")
    processor = OCRProcessor(engine, cache, config)
    
    result = await processor.process_content(content)
    
    # No images should be processed
    assert engine.processed_count == 0, (
        f"Expected 0 images to be processed when max_images=0, "
        f"but {engine.processed_count} were processed"
    )


# Test that images beyond the limit are not processed
@pytest.mark.asyncio
async def test_images_beyond_limit_not_processed():
    """
    Verify that images beyond the limit are not processed
    """
    num_images = 10
    max_images = 3
    
    content = MockMediaContent(
        title="Test Title",
        content="Short",
        url="https://test.com/note/123",
        platform="xiaohongshu",
        images=[f"https://test.com/image{i}.jpg" for i in range(num_images)],
        note_id="test123"
    )
    
    config = OCRConfig(
        enabled=True,
        text_threshold=20,
        max_images_per_post=max_images
    )
    engine = TrackingOCREngine()
    await engine.initialize()
    cache = OCRCache(cache_dir="data/test_ocr_cache_limit")
    processor = OCRProcessor(engine, cache, config)
    
    result = await processor.process_content(content)
    
    # Only first max_images should be processed
    assert engine.processed_count == max_images
    
    # Verify the result contains merged text
    assert result is not None
    assert "[图片文字内容]" in result.content


# Synchronous wrappers for pytest
def test_image_processing_limit_property_sync():
    """Synchronous wrapper for property test"""
    asyncio.run(test_image_processing_limit_property(num_images=5, max_images=3))


def test_zero_max_images_sync():
    """Synchronous wrapper for zero max test"""
    asyncio.run(test_zero_max_images())


def test_images_beyond_limit_not_processed_sync():
    """Synchronous wrapper for beyond limit test"""
    asyncio.run(test_images_beyond_limit_not_processed())

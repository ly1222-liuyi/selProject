"""
Property test for configuration-driven OCR processing.

Feature: media-crawler-ocr-enhancement
Property 5: Configuration-Driven Processing

For any MediaContent object, when OCR is disabled in the configuration,
no OCR processing should occur and the MediaContent should be returned unchanged.

Validates: Requirements 4.6
"""

import pytest
from hypothesis import given, strategies as st, settings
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


# Mock OCR Engine that tracks if it was called
class TrackingOCREngine(OCREngine):
    """Mock OCR engine that tracks if extract_text was called"""
    
    def __init__(self):
        self.was_called = False
        self.call_count = 0
    
    async def initialize(self) -> bool:
        return True
    
    async def extract_text(self, image_data: bytes) -> OCRResult:
        self.was_called = True
        self.call_count += 1
        return OCRResult(
            text="Extracted text",
            confidence=0.95,
            success=True,
            error_message=None
        )
    
    async def close(self):
        pass
    
    def reset(self):
        """Reset tracking"""
        self.was_called = False
        self.call_count = 0


# Feature: media-crawler-ocr-enhancement, Property 5: Configuration-Driven Processing
@given(
    content_text=st.text(min_size=0, max_size=50),
    num_images=st.integers(min_value=1, max_value=5),
    enabled=st.booleans()
)
@settings(max_examples=100, deadline=None)
@pytest.mark.property_test
@pytest.mark.asyncio
async def test_config_driven_processing_property(content_text, num_images, enabled):
    """
    Property: OCR processing respects the enabled configuration flag
    """
    # Create content that would normally trigger OCR (short text, has images)
    content = MockMediaContent(
        title="Test Title",
        content=content_text,
        url="https://test.com/note/123",
        platform="xiaohongshu",
        images=[f"https://test.com/image{i}.jpg" for i in range(num_images)],
        note_id="test123"
    )
    
    # Store original content for comparison
    original_content = content.content
    
    # Create OCR processor with specified enabled flag
    config = OCRConfig(
        enabled=enabled,
        text_threshold=100,  # High threshold to ensure OCR would be triggered if enabled
        max_images_per_post=num_images
    )
    engine = TrackingOCREngine()
    await engine.initialize()
    cache = OCRCache(cache_dir="data/test_ocr_cache_config")
    processor = OCRProcessor(engine, cache, config)
    
    # Process content
    result = await processor.process_content(content)
    
    if enabled:
        # If enabled and conditions met, OCR should be called
        if len(content_text) < 100 and num_images > 0:
            assert engine.was_called, (
                "OCR engine should be called when enabled and conditions met"
            )
            # Content may be modified
        else:
            # Conditions not met, OCR should not be called
            assert not engine.was_called, (
                "OCR engine should not be called when conditions not met"
            )
            assert result.content == original_content
    else:
        # If disabled, OCR should never be called
        assert not engine.was_called, (
            f"OCR engine should not be called when disabled, "
            f"but was called {engine.call_count} times"
        )
        # Content should be unchanged
        assert result.content == original_content, (
            "Content should be unchanged when OCR is disabled"
        )


# Test that disabling OCR prevents all processing
@pytest.mark.asyncio
async def test_disabled_ocr_no_processing():
    """
    Verify that when OCR is disabled, no processing occurs regardless of content
    """
    content = MockMediaContent(
        title="Test Title",
        content="",  # Empty content - would normally trigger OCR
        url="https://test.com/note/123",
        platform="xiaohongshu",
        images=["https://test.com/image1.jpg", "https://test.com/image2.jpg"],
        note_id="test123"
    )
    
    config = OCRConfig(
        enabled=False,  # Disabled
        text_threshold=20,
        max_images_per_post=5
    )
    engine = TrackingOCREngine()
    await engine.initialize()
    cache = OCRCache(cache_dir="data/test_ocr_cache_config")
    processor = OCRProcessor(engine, cache, config)
    
    result = await processor.process_content(content)
    
    # Engine should not be called
    assert not engine.was_called, "OCR engine should not be called when disabled"
    
    # Content should be unchanged
    assert result.content == content.content


# Test that enabling OCR allows processing
@pytest.mark.asyncio
async def test_enabled_ocr_allows_processing():
    """
    Verify that when OCR is enabled, processing occurs when conditions are met
    """
    content = MockMediaContent(
        title="Test Title",
        content="Short",  # Below threshold
        url="https://test.com/note/123",
        platform="xiaohongshu",
        images=["https://test.com/image1.jpg"],
        note_id="test123"
    )
    
    config = OCRConfig(
        enabled=True,  # Enabled
        text_threshold=20,
        max_images_per_post=5
    )
    engine = TrackingOCREngine()
    await engine.initialize()
    cache = OCRCache(cache_dir="data/test_ocr_cache_config")
    processor = OCRProcessor(engine, cache, config)
    
    result = await processor.process_content(content)
    
    # Engine should be called
    assert engine.was_called, "OCR engine should be called when enabled and conditions met"
    
    # Content should be modified
    assert result.content != content.content
    assert "[图片文字内容]" in result.content


# Synchronous wrappers for pytest
def test_config_driven_processing_property_sync():
    """Synchronous wrapper for property test"""
    asyncio.run(test_config_driven_processing_property(
        content_text="Short",
        num_images=2,
        enabled=True
    ))


def test_disabled_ocr_no_processing_sync():
    """Synchronous wrapper for disabled test"""
    asyncio.run(test_disabled_ocr_no_processing())


def test_enabled_ocr_allows_processing_sync():
    """Synchronous wrapper for enabled test"""
    asyncio.run(test_enabled_ocr_allows_processing())

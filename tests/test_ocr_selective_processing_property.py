"""
Property test for OCR selective processing conditions.

Feature: media-crawler-ocr-enhancement
Property 2: Selective OCR Processing Conditions

For any MediaContent object, OCR processing should be triggered if and only if:
(1) the content has at least one image, AND
(2) the desc field length is less than the configured text threshold.
If either condition is false, OCR should be skipped.

Validates: Requirements 2.1, 2.3, 2.4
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


# Mock OCR Engine for testing
class MockOCREngine(OCREngine):
    """Mock OCR engine that always returns success"""
    
    async def initialize(self) -> bool:
        return True
    
    async def extract_text(self, image_data: bytes) -> OCRResult:
        return OCRResult(
            text="Mock extracted text",
            confidence=0.95,
            success=True,
            error_message=None
        )
    
    async def close(self):
        pass


# Feature: media-crawler-ocr-enhancement, Property 2: Selective OCR Processing Conditions
@given(
    content_length=st.integers(min_value=0, max_value=100),
    num_images=st.integers(min_value=0, max_value=10),
    threshold=st.integers(min_value=10, max_value=50)
)
@settings(max_examples=100, deadline=None)
@pytest.mark.property_test
@pytest.mark.asyncio
async def test_selective_ocr_processing_property(content_length, num_images, threshold):
    """
    Property: OCR should be triggered iff content has images AND content < threshold
    """
    # Create mock content
    content = MockMediaContent(
        title="Test Title",
        content="x" * content_length,  # Content with specified length
        url="https://test.com/note/123",
        platform="xiaohongshu",
        images=[f"https://test.com/image{i}.jpg" for i in range(num_images)],
        note_id="test123"
    )
    
    # Create OCR processor with specified threshold
    config = OCRConfig(
        enabled=True,
        text_threshold=threshold
    )
    engine = MockOCREngine()
    cache = OCRCache(cache_dir="data/test_ocr_cache")
    processor = OCRProcessor(engine, cache, config)
    
    # Test should_process
    should_process = await processor.should_process(content)
    
    # Expected: should process iff (num_images > 0) AND (content_length < threshold)
    expected = (num_images > 0) and (content_length < threshold)
    
    assert should_process == expected, (
        f"Expected should_process={expected} for "
        f"content_length={content_length}, num_images={num_images}, threshold={threshold}, "
        f"but got {should_process}"
    )


# Test with OCR disabled
@given(
    content_length=st.integers(min_value=0, max_value=100),
    num_images=st.integers(min_value=0, max_value=10),
    threshold=st.integers(min_value=10, max_value=50)
)
@settings(max_examples=50, deadline=None)
@pytest.mark.property_test
@pytest.mark.asyncio
async def test_ocr_disabled_never_processes(content_length, num_images, threshold):
    """
    Property: When OCR is disabled, should_process always returns False
    """
    content = MockMediaContent(
        title="Test Title",
        content="x" * content_length,
        url="https://test.com/note/123",
        platform="xiaohongshu",
        images=[f"https://test.com/image{i}.jpg" for i in range(num_images)],
        note_id="test123"
    )
    
    # Create processor with OCR disabled
    config = OCRConfig(
        enabled=False,  # OCR disabled
        text_threshold=threshold
    )
    engine = MockOCREngine()
    cache = OCRCache(cache_dir="data/test_ocr_cache")
    processor = OCRProcessor(engine, cache, config)
    
    # Test should_process
    should_process = await processor.should_process(content)
    
    # Should always be False when OCR is disabled
    assert should_process is False, (
        f"Expected should_process=False when OCR disabled, "
        f"but got {should_process}"
    )


# Synchronous wrapper for pytest
def test_selective_ocr_processing_property_sync(content_length=15, num_images=2, threshold=20):
    """Synchronous wrapper for property test"""
    asyncio.run(test_selective_ocr_processing_property(content_length, num_images, threshold))


def test_ocr_disabled_never_processes_sync(content_length=15, num_images=2, threshold=20):
    """Synchronous wrapper for disabled test"""
    asyncio.run(test_ocr_disabled_never_processes(content_length, num_images, threshold))

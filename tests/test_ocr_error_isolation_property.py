"""
Property test for OCR error isolation in multi-image processing.

Feature: media-crawler-ocr-enhancement
Property 9: Error Isolation in Multi-Image Processing

For any MediaContent with multiple images, if OCR processing fails for one image
(download failure or processing exception), the system should continue processing
the remaining images and not propagate the exception to the caller.

Validates: Requirements 6.2, 6.3, 6.5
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


# Mock OCR Engine that fails on specific images
class SelectiveFailureEngine(OCREngine):
    """Mock OCR engine that fails on specific image indices"""
    
    def __init__(self, fail_on_indices: List[int]):
        self.fail_on_indices = set(fail_on_indices)
        self.call_count = 0
        self.successful_calls = 0
        self.failed_calls = 0
    
    async def initialize(self) -> bool:
        return True
    
    async def extract_text(self, image_data: bytes) -> OCRResult:
        current_index = self.call_count
        self.call_count += 1
        
        if current_index in self.fail_on_indices:
            # Simulate failure
            self.failed_calls += 1
            return OCRResult(
                text="",
                confidence=0.0,
                success=False,
                error_message=f"Simulated failure for image {current_index}"
            )
        else:
            # Success
            self.successful_calls += 1
            return OCRResult(
                text=f"Text from image {current_index}",
                confidence=0.95,
                success=True,
                error_message=None
            )
    
    async def close(self):
        pass


# Feature: media-crawler-ocr-enhancement, Property 9: Error Isolation in Multi-Image Processing
@given(
    num_images=st.integers(min_value=2, max_value=10),
    fail_index=st.integers(min_value=0, max_value=9)
)
@settings(max_examples=100, deadline=None)
@pytest.mark.property_test
@pytest.mark.asyncio
async def test_error_isolation_property(num_images, fail_index):
    """
    Property: Failure on one image should not prevent processing of other images
    """
    # Ensure fail_index is within range
    assume(fail_index < num_images)
    
    # Create content with multiple images
    content = MockMediaContent(
        title="Test Title",
        content="Short",  # Below threshold
        url="https://test.com/note/123",
        platform="xiaohongshu",
        images=[f"https://test.com/image{i}.jpg" for i in range(num_images)],
        note_id="test123"
    )
    
    # Create OCR processor with engine that fails on specific index
    config = OCRConfig(
        enabled=True,
        text_threshold=20,
        max_images_per_post=num_images
    )
    engine = SelectiveFailureEngine(fail_on_indices=[fail_index])
    await engine.initialize()
    cache = OCRCache(cache_dir="data/test_ocr_cache_isolation")
    processor = OCRProcessor(engine, cache, config)
    
    # Process content - should not raise exception
    try:
        result = await processor.process_content(content)
        
        # Verify result is not None
        assert result is not None, "Result should not be None even with failures"
        
        # Verify that other images were processed successfully
        expected_successful = num_images - 1  # All except the failed one
        assert engine.successful_calls == expected_successful, (
            f"Expected {expected_successful} successful calls, "
            f"but got {engine.successful_calls}"
        )
        
        # Verify that the failed image was attempted
        assert engine.failed_calls == 1, (
            f"Expected 1 failed call, but got {engine.failed_calls}"
        )
        
        # Verify that successful texts are in the result
        for i in range(num_images):
            if i != fail_index:
                expected_text = f"Text from image {i}"
                assert expected_text in result.content, (
                    f"Text from successful image {i} should be in result"
                )
        
    except Exception as e:
        pytest.fail(f"process_content should not raise exception, but raised: {e}")


# Test that all images fail gracefully
@pytest.mark.asyncio
async def test_all_images_fail_gracefully():
    """
    Verify that if all images fail, the process completes without exception
    """
    num_images = 3
    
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
        max_images_per_post=num_images
    )
    
    # Engine that fails on all images
    engine = SelectiveFailureEngine(fail_on_indices=list(range(num_images)))
    await engine.initialize()
    cache = OCRCache(cache_dir="data/test_ocr_cache_isolation")
    processor = OCRProcessor(engine, cache, config)
    
    # Should not raise exception
    result = await processor.process_content(content)
    
    # Result should be original content (no OCR text added)
    assert result.content == content.content, (
        "Content should be unchanged when all OCR attempts fail"
    )
    
    # All calls should have failed
    assert engine.failed_calls == num_images


# Test that exception in engine doesn't crash processor
@pytest.mark.asyncio
async def test_exception_in_engine_isolated():
    """
    Verify that exceptions raised by the engine are caught and isolated
    """
    num_images = 3
    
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
        max_images_per_post=num_images
    )
    
    # Engine that raises exception on second image
    class ExceptionEngine(OCREngine):
        def __init__(self):
            self.call_count = 0
        
        async def initialize(self) -> bool:
            return True
        
        async def extract_text(self, image_data: bytes) -> OCRResult:
            self.call_count += 1
            if self.call_count == 2:
                raise RuntimeError("Simulated engine exception")
            return OCRResult(
                text=f"Text {self.call_count}",
                confidence=0.95,
                success=True,
                error_message=None
            )
        
        async def close(self):
            pass
    
    engine = ExceptionEngine()
    await engine.initialize()
    cache = OCRCache(cache_dir="data/test_ocr_cache_isolation")
    processor = OCRProcessor(engine, cache, config)
    
    # Should not raise exception
    result = await processor.process_content(content)
    
    # Result should contain text from images 1 and 3 (not 2)
    assert "Text 1" in result.content
    assert "Text 3" in result.content


# Synchronous wrappers for pytest
def test_error_isolation_property_sync():
    """Synchronous wrapper for property test"""
    asyncio.run(test_error_isolation_property(num_images=5, fail_index=2))


def test_all_images_fail_gracefully_sync():
    """Synchronous wrapper for all fail test"""
    asyncio.run(test_all_images_fail_gracefully())


def test_exception_in_engine_isolated_sync():
    """Synchronous wrapper for exception test"""
    asyncio.run(test_exception_in_engine_isolated())

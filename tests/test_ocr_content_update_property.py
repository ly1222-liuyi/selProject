"""
Property test for OCR content update.

Feature: media-crawler-ocr-enhancement
Property 4: Content Update After OCR

For any MediaContent that undergoes OCR processing with successful text extraction,
the content field in the returned MediaContent should contain the extracted text
appended to the original content.

Validates: Requirements 3.3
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


# Mock OCR Engine that returns predictable text
class PredictableOCREngine(OCREngine):
    """Mock OCR engine that returns predictable text"""
    
    def __init__(self, extracted_text: str = "Extracted OCR text"):
        self.extracted_text = extracted_text
    
    async def initialize(self) -> bool:
        return True
    
    async def extract_text(self, image_data: bytes) -> OCRResult:
        return OCRResult(
            text=self.extracted_text,
            confidence=0.95,
            success=True,
            error_message=None
        )
    
    async def close(self):
        pass


# Feature: media-crawler-ocr-enhancement, Property 4: Content Update After OCR
@given(
    original_content=st.text(min_size=0, max_size=50),
    extracted_text=st.text(min_size=1, max_size=100),
    num_images=st.integers(min_value=1, max_value=5)
)
@settings(max_examples=100, deadline=None)
@pytest.mark.property_test
@pytest.mark.asyncio
async def test_content_update_after_ocr_property(original_content, extracted_text, num_images):
    """
    Property: After OCR, content should contain both original and extracted text
    """
    # Create content with short text to trigger OCR
    content = MockMediaContent(
        title="Test Title",
        content=original_content,
        url="https://test.com/note/123",
        platform="xiaohongshu",
        images=[f"https://test.com/image{i}.jpg" for i in range(num_images)],
        note_id="test123"
    )
    
    # Create OCR processor
    config = OCRConfig(
        enabled=True,
        text_threshold=100,  # High threshold to ensure OCR is triggered
        max_images_per_post=num_images
    )
    engine = PredictableOCREngine(extracted_text=extracted_text)
    await engine.initialize()
    cache = OCRCache(cache_dir="data/test_ocr_cache_update")
    processor = OCRProcessor(engine, cache, config)
    
    # Process content
    result = await processor.process_content(content)
    
    # Verify result is not None
    assert result is not None, "Result should not be None"
    
    # Verify original content is preserved (if not empty)
    if original_content.strip():
        assert original_content in result.content, (
            f"Original content '{original_content}' should be preserved in result"
        )
    
    # Verify extracted text is present
    assert extracted_text in result.content, (
        f"Extracted text '{extracted_text}' should be in result content"
    )
    
    # Verify section header is present
    assert "[图片文字内容]" in result.content, (
        "Section header '[图片文字内容]' should be in result content"
    )


# Test that content is updated for each processed image
@pytest.mark.asyncio
async def test_multiple_images_all_in_content():
    """
    Verify that text from all processed images appears in final content
    """
    num_images = 3
    
    content = MockMediaContent(
        title="Test Title",
        content="Original",
        url="https://test.com/note/123",
        platform="xiaohongshu",
        images=[f"https://test.com/image{i}.jpg" for i in range(num_images)],
        note_id="test123"
    )
    
    config = OCRConfig(
        enabled=True,
        text_threshold=100,
        max_images_per_post=num_images
    )
    
    # Engine that returns unique text for each call
    class UniqueTextEngine(OCREngine):
        def __init__(self):
            self.call_count = 0
        
        async def initialize(self) -> bool:
            return True
        
        async def extract_text(self, image_data: bytes) -> OCRResult:
            self.call_count += 1
            return OCRResult(
                text=f"Text from image {self.call_count}",
                confidence=0.95,
                success=True,
                error_message=None
            )
        
        async def close(self):
            pass
    
    engine = UniqueTextEngine()
    await engine.initialize()
    cache = OCRCache(cache_dir="data/test_ocr_cache_update")
    processor = OCRProcessor(engine, cache, config)
    
    result = await processor.process_content(content)
    
    # Verify all image texts are present
    for i in range(1, num_images + 1):
        expected_text = f"Text from image {i}"
        assert expected_text in result.content, (
            f"Text from image {i} should be in result content"
        )


# Test that failed OCR doesn't corrupt content
@pytest.mark.asyncio
async def test_failed_ocr_preserves_original():
    """
    Verify that if OCR fails, original content is preserved
    """
    original_content = "Original content"
    
    content = MockMediaContent(
        title="Test Title",
        content=original_content,
        url="https://test.com/note/123",
        platform="xiaohongshu",
        images=["https://test.com/image1.jpg"],
        note_id="test123"
    )
    
    config = OCRConfig(
        enabled=True,
        text_threshold=100,
        max_images_per_post=1
    )
    
    # Engine that always fails
    class FailingEngine(OCREngine):
        async def initialize(self) -> bool:
            return True
        
        async def extract_text(self, image_data: bytes) -> OCRResult:
            return OCRResult(
                text="",
                confidence=0.0,
                success=False,
                error_message="Simulated failure"
            )
        
        async def close(self):
            pass
    
    engine = FailingEngine()
    await engine.initialize()
    cache = OCRCache(cache_dir="data/test_ocr_cache_update")
    processor = OCRProcessor(engine, cache, config)
    
    result = await processor.process_content(content)
    
    # Original content should be preserved
    assert result.content == original_content, (
        "Original content should be preserved when OCR fails"
    )


# Synchronous wrappers for pytest
def test_content_update_after_ocr_property_sync():
    """Synchronous wrapper for property test"""
    asyncio.run(test_content_update_after_ocr_property(
        original_content="Original",
        extracted_text="Extracted",
        num_images=2
    ))


def test_multiple_images_all_in_content_sync():
    """Synchronous wrapper for multiple images test"""
    asyncio.run(test_multiple_images_all_in_content())


def test_failed_ocr_preserves_original_sync():
    """Synchronous wrapper for failed OCR test"""
    asyncio.run(test_failed_ocr_preserves_original())

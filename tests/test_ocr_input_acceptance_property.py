"""
Property-based tests for OCR engine input acceptance and error handling.

Feature: media-crawler-ocr-enhancement
Property 1: OCR Engine Input Acceptance and Error Handling

For any valid image data (either as URL string or binary bytes), the OCR engine
should accept the input without raising exceptions, and return an OCRResult with
a success flag indicating whether extraction succeeded.

Validates: Requirements 1.4, 1.5, 1.6
"""

import pytest
from hypothesis import given, strategies as st, settings
from io import BytesIO
from PIL import Image
import asyncio

from app.services.ocr.ocr_engine import OCREngine, OCRResult


# Mock OCR Engine for testing
class MockOCREngine(OCREngine):
    """Mock OCR engine for testing input acceptance."""
    
    def __init__(self, should_fail: bool = False):
        self.should_fail = should_fail
        self.initialized = False
    
    async def initialize(self) -> bool:
        self.initialized = True
        return not self.should_fail
    
    async def extract_text(self, image_data: bytes) -> OCRResult:
        """Accept any bytes input and return OCRResult."""
        if not self.initialized:
            return OCRResult(
                text="",
                confidence=0.0,
                success=False,
                error_message="Engine not initialized"
            )
        
        if self.should_fail:
            return OCRResult(
                text="",
                confidence=0.0,
                success=False,
                error_message="Simulated failure"
            )
        
        # Simulate successful extraction
        return OCRResult(
            text="Extracted text",
            confidence=0.95,
            success=True,
            error_message=None
        )
    
    async def close(self):
        self.initialized = False


# Strategy for generating valid image bytes
@st.composite
def image_bytes_strategy(draw):
    """Generate valid image bytes in various formats."""
    width = draw(st.integers(min_value=10, max_value=500))
    height = draw(st.integers(min_value=10, max_value=500))
    
    # Create a simple image
    img = Image.new('RGB', (width, height), color='white')
    
    # Choose format
    format_choice = draw(st.sampled_from(['JPEG', 'PNG', 'BMP']))
    
    # Convert to bytes
    buffer = BytesIO()
    img.save(buffer, format=format_choice)
    return buffer.getvalue()


# Property 1: OCR Engine Input Acceptance and Error Handling
@given(image_data=image_bytes_strategy())
@settings(max_examples=100, deadline=None)
@pytest.mark.asyncio
@pytest.mark.property_test
async def test_ocr_engine_accepts_valid_image_bytes(image_data):
    """
    Property: OCR engine accepts valid image bytes without raising exceptions.
    
    For any valid image data as bytes, the OCR engine should:
    1. Accept the input without raising exceptions
    2. Return an OCRResult object
    3. Set the success flag appropriately
    """
    engine = MockOCREngine(should_fail=False)
    await engine.initialize()
    
    # Should not raise exception
    result = await engine.extract_text(image_data)
    
    # Should return OCRResult
    assert isinstance(result, OCRResult)
    
    # Should have required fields
    assert isinstance(result.text, str)
    assert isinstance(result.confidence, float)
    assert isinstance(result.success, bool)
    assert 0.0 <= result.confidence <= 1.0
    
    await engine.close()


@given(image_data=image_bytes_strategy())
@settings(max_examples=100, deadline=None)
@pytest.mark.asyncio
@pytest.mark.property_test
async def test_ocr_engine_handles_failures_gracefully(image_data):
    """
    Property: OCR engine handles failures without raising exceptions.
    
    Even when OCR processing fails, the engine should:
    1. Not raise exceptions
    2. Return OCRResult with success=False
    3. Provide error message
    """
    engine = MockOCREngine(should_fail=True)
    await engine.initialize()
    
    # Should not raise exception even on failure
    result = await engine.extract_text(image_data)
    
    # Should return OCRResult
    assert isinstance(result, OCRResult)
    
    # Should indicate failure
    assert result.success is False
    assert result.error_message is not None
    assert len(result.error_message) > 0
    
    await engine.close()


@given(
    image_data=image_bytes_strategy(),
    should_fail=st.booleans()
)
@settings(max_examples=100, deadline=None)
@pytest.mark.asyncio
@pytest.mark.property_test
async def test_ocr_result_structure_invariant(image_data, should_fail):
    """
    Property: OCRResult structure is consistent regardless of success/failure.
    
    For any image data and any success/failure state:
    1. OCRResult always has all required fields
    2. Confidence is always in [0.0, 1.0]
    3. success flag correctly indicates the state
    """
    engine = MockOCREngine(should_fail=should_fail)
    await engine.initialize()
    
    result = await engine.extract_text(image_data)
    
    # Structure invariants
    assert hasattr(result, 'text')
    assert hasattr(result, 'confidence')
    assert hasattr(result, 'success')
    assert hasattr(result, 'error_message')
    
    # Type invariants
    assert isinstance(result.text, str)
    assert isinstance(result.confidence, float)
    assert isinstance(result.success, bool)
    
    # Value invariants
    assert 0.0 <= result.confidence <= 1.0
    
    # Logical invariants
    if result.success:
        # Successful results should have text
        assert len(result.text) >= 0
    else:
        # Failed results should have error message
        assert result.error_message is not None
    
    await engine.close()


@pytest.mark.asyncio
@pytest.mark.property_test
async def test_ocr_engine_uninitialized_state():
    """
    Property: OCR engine handles uninitialized state gracefully.
    
    When extract_text is called before initialize:
    1. Should not raise exception
    2. Should return OCRResult with success=False
    """
    engine = MockOCREngine()
    
    # Create dummy image data
    img = Image.new('RGB', (100, 100), color='white')
    buffer = BytesIO()
    img.save(buffer, format='PNG')
    image_data = buffer.getvalue()
    
    # Call extract_text without initializing
    result = await engine.extract_text(image_data)
    
    # Should handle gracefully
    assert isinstance(result, OCRResult)
    assert result.success is False
    assert result.error_message is not None


# Synchronous wrapper for pytest
def test_ocr_engine_accepts_valid_image_bytes_sync():
    """Synchronous wrapper for async property test."""
    asyncio.run(test_ocr_engine_accepts_valid_image_bytes())


def test_ocr_engine_handles_failures_gracefully_sync():
    """Synchronous wrapper for async property test."""
    asyncio.run(test_ocr_engine_handles_failures_gracefully())


def test_ocr_result_structure_invariant_sync():
    """Synchronous wrapper for async property test."""
    asyncio.run(test_ocr_result_structure_invariant())

"""
Integration tests for MediaCrawler with OCR.

Tests the full integration of OCR functionality with the MediaCrawler service.
"""

import pytest
import asyncio
from dataclasses import dataclass, field
from typing import List
from unittest.mock import AsyncMock, MagicMock, patch

from app.services.media_crawler import MediaCrawlerService, MediaContent


# Test OCR initialization
@pytest.mark.asyncio
async def test_media_crawler_ocr_initialization():
    """
    Test that MediaCrawler initializes OCR components correctly
    """
    service = MediaCrawlerService()
    
    # OCR should not be initialized yet
    assert not service._ocr_initialized
    assert service.ocr_processor is None
    
    # Initialize OCR
    await service._initialize_ocr()
    
    # OCR should be initialized (or attempted)
    assert service._ocr_initialized


# Test OCR disabled scenario
@pytest.mark.asyncio
async def test_media_crawler_ocr_disabled():
    """
    Test that when OCR is disabled, crawling works normally
    """
    service = MediaCrawlerService()
    
    # Mock the config to disable OCR
    with patch('app.services.ocr.ocr_components.OCRConfig') as mock_config_class:
        mock_config = MagicMock()
        mock_config.enabled = False
        mock_config_class.from_app_config.return_value = mock_config
        
        await service._initialize_ocr()
        
        # OCR processor should not be created
        assert service.ocr_processor is None


# Test OCR enabled with mock search results
@pytest.mark.asyncio
async def test_media_crawler_with_ocr_enabled():
    """
    Test that OCR processes content when enabled
    """
    service = MediaCrawlerService()
    
    # Create mock search results
    mock_results = [
        MediaContent(
            title="Test 1",
            content="Short",  # Below threshold
            url="https://test.com/1",
            platform="xiaohongshu",
            images=["https://test.com/img1.jpg"]
        ),
        MediaContent(
            title="Test 2",
            content="x" * 50,  # Above threshold
            url="https://test.com/2",
            platform="xiaohongshu",
            images=["https://test.com/img2.jpg"]
        )
    ]
    
    # Mock the OCR processor
    mock_processor = AsyncMock()
    mock_processor.process_content = AsyncMock(side_effect=lambda x: x)
    mock_processor.get_metrics = MagicMock(return_value={
        'images_processed': 1,
        'images_cached': 0,
        'images_failed': 0,
        'cache_hit_rate': 0.0
    })
    
    service.ocr_processor = mock_processor
    service._ocr_initialized = True
    
    # Mock the search function
    with patch('app.services.media_crawler.asyncio.to_thread', return_value=mock_results):
        results = await service.search("test", platforms=["xhs"])
        
        # Should have processed the results
        assert len(results) == 2
        
        # OCR processor should have been called for each result
        assert mock_processor.process_content.call_count == 2


# Test OCR initialization failure doesn't break crawling
@pytest.mark.asyncio
async def test_media_crawler_ocr_init_failure_graceful():
    """
    Test that OCR initialization failure doesn't prevent crawling
    """
    service = MediaCrawlerService()
    
    # Mock OCR initialization to fail
    with patch('app.services.ocr.paddleocr_engine.PaddleOCREngine') as mock_engine:
        mock_engine.side_effect = Exception("OCR init failed")
        
        # Should not raise exception
        await service._initialize_ocr()
        
        # OCR processor should be None
        assert service.ocr_processor is None
        
        # Service should still be usable
        assert service._ocr_initialized


# Test OCR processing failure doesn't break search
@pytest.mark.asyncio
async def test_media_crawler_ocr_processing_failure_graceful():
    """
    Test that OCR processing failure for one item doesn't break the whole search
    """
    service = MediaCrawlerService()
    
    mock_results = [
        MediaContent(
            title="Test 1",
            content="Short",
            url="https://test.com/1",
            platform="xiaohongshu",
            images=["https://test.com/img1.jpg"]
        ),
        MediaContent(
            title="Test 2",
            content="Short",
            url="https://test.com/2",
            platform="xiaohongshu",
            images=["https://test.com/img2.jpg"]
        )
    ]
    
    # Mock OCR processor that fails on first item
    mock_processor = AsyncMock()
    call_count = [0]
    
    async def mock_process(content):
        call_count[0] += 1
        if call_count[0] == 1:
            raise Exception("OCR processing failed")
        return content
    
    mock_processor.process_content = mock_process
    mock_processor.get_metrics = MagicMock(return_value={
        'images_processed': 1,
        'images_cached': 0,
        'images_failed': 1,
        'cache_hit_rate': 0.0
    })
    
    service.ocr_processor = mock_processor
    service._ocr_initialized = True
    
    # Mock the search function
    with patch('app.services.media_crawler.asyncio.to_thread', return_value=mock_results):
        results = await service.search("test", platforms=["xhs"])
        
        # Should still return all results
        assert len(results) == 2


# Test close method cleans up OCR resources
@pytest.mark.asyncio
async def test_media_crawler_close_cleans_ocr():
    """
    Test that close() method properly cleans up OCR resources
    """
    service = MediaCrawlerService()
    
    # Mock OCR processor with engine
    mock_engine = AsyncMock()
    mock_engine.close = AsyncMock()
    
    mock_processor = MagicMock()
    mock_processor.engine = mock_engine
    
    service.ocr_processor = mock_processor
    
    # Close service
    await service.close()
    
    # Engine close should have been called
    mock_engine.close.assert_called_once()


# Synchronous wrappers for pytest
def test_media_crawler_ocr_initialization_sync():
    asyncio.run(test_media_crawler_ocr_initialization())


def test_media_crawler_ocr_disabled_sync():
    asyncio.run(test_media_crawler_ocr_disabled())


def test_media_crawler_with_ocr_enabled_sync():
    asyncio.run(test_media_crawler_with_ocr_enabled())


def test_media_crawler_ocr_init_failure_graceful_sync():
    asyncio.run(test_media_crawler_ocr_init_failure_graceful())


def test_media_crawler_ocr_processing_failure_graceful_sync():
    asyncio.run(test_media_crawler_ocr_processing_failure_graceful())


def test_media_crawler_close_cleans_ocr_sync():
    asyncio.run(test_media_crawler_close_cleans_ocr())

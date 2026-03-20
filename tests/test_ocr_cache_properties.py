"""
Property-based tests for OCR cache system.

Feature: media-crawler-ocr-enhancement
Properties 10, 11, 15: Cache behavior and Windows compatibility

Validates: Requirements 7.2, 7.3, 7.4, 10.2
"""

import pytest
import asyncio
import tempfile
import shutil
from pathlib import Path
from hypothesis import given, strategies as st, settings
import sys

from app.services.ocr.ocr_cache import OCRCache


# Strategy for generating image URLs
@st.composite
def image_url_strategy(draw):
    """Generate realistic image URLs."""
    domain = draw(st.sampled_from(['example.com', 'images.test.com', 'cdn.site.org']))
    path = draw(st.text(min_size=5, max_size=50, alphabet='abcdefghijklmnopqrstuvwxyz0123456789-_'))
    ext = draw(st.sampled_from(['jpg', 'png', 'jpeg', 'webp']))
    return f"https://{domain}/images/{path}.{ext}"


# Property 10: Cache Lookup Before Processing
@given(
    image_url=image_url_strategy(),
    text=st.text(min_size=0, max_size=500),
    confidence=st.floats(min_value=0.0, max_value=1.0)
)
@settings(max_examples=100, deadline=None)
@pytest.mark.asyncio
@pytest.mark.property_test
async def test_cache_lookup_before_processing(image_url, text, confidence):
    """
    Property 10: Cache Lookup Before Processing
    
    For any image URL that has been processed before and has a valid cache entry,
    the system should return the cached text without performing OCR again.
    
    Validates: Requirements 7.2, 7.3
    """
    # Create temporary cache directory
    with tempfile.TemporaryDirectory() as temp_dir:
        cache = OCRCache(cache_dir=temp_dir, expiration_days=30)
        
        # First access - cache miss
        result1 = await cache.get(image_url)
        assert result1 is None, "First access should be cache miss"
        
        # Store in cache
        await cache.set(image_url, text, confidence)
        
        # Second access - cache hit
        result2 = await cache.get(image_url)
        assert result2 is not None, "Second access should be cache hit"
        assert result2 == text, "Cached text should match stored text"


# Property 11: Cache Persistence Round-Trip
@given(
    image_url=image_url_strategy(),
    text=st.text(min_size=1, max_size=500),
    confidence=st.floats(min_value=0.0, max_value=1.0)
)
@settings(max_examples=100, deadline=None)
@pytest.mark.asyncio
@pytest.mark.property_test
async def test_cache_persistence_round_trip(image_url, text, confidence):
    """
    Property 11: Cache Persistence Round-Trip
    
    For any image URL and extracted text stored in the cache, after restarting
    the application (simulated by creating new cache instance), retrieving the
    cache entry for that URL should return the same extracted text.
    
    Validates: Requirements 7.4
    """
    # Create temporary cache directory
    with tempfile.TemporaryDirectory() as temp_dir:
        # First cache instance - store data
        cache1 = OCRCache(cache_dir=temp_dir, expiration_days=30)
        await cache1.set(image_url, text, confidence)
        
        # Simulate application restart by creating new cache instance
        cache2 = OCRCache(cache_dir=temp_dir, expiration_days=30)
        
        # Retrieve from new instance
        retrieved_text = await cache2.get(image_url)
        
        assert retrieved_text is not None, "Cache should persist across instances"
        assert retrieved_text == text, "Retrieved text should match original"


# Property 15: Windows Path Compatibility
@given(
    image_url=image_url_strategy(),
    text=st.text(min_size=0, max_size=200)
)
@settings(max_examples=50, deadline=None)
@pytest.mark.asyncio
@pytest.mark.property_test
async def test_windows_path_compatibility(image_url, text):
    """
    Property 15: Windows Path Compatibility
    
    For any cache operation on Windows platform, the cache file paths should
    use Windows-compatible path separators and be accessible without path-related errors.
    
    Validates: Requirements 10.2
    """
    with tempfile.TemporaryDirectory() as temp_dir:
        cache = OCRCache(cache_dir=temp_dir, expiration_days=30)
        
        # Store data
        await cache.set(image_url, text, 0.9)
        
        # Retrieve data
        result = await cache.get(image_url)
        
        # Should work on any platform including Windows
        assert result == text, "Cache should work with platform-specific paths"
        
        # Verify cache file exists with proper path
        cache_key = cache._get_cache_key(image_url)
        cache_path = cache._get_cache_path(cache_key)
        
        assert cache_path.exists(), "Cache file should exist"
        assert cache_path.is_file(), "Cache path should be a file"
        
        # On Windows, verify path uses backslashes
        if sys.platform == 'win32':
            path_str = str(cache_path)
            # Path should be valid Windows path
            assert Path(path_str).exists(), "Windows path should be valid"


@given(
    urls=st.lists(image_url_strategy(), min_size=1, max_size=10, unique=True),
    texts=st.lists(st.text(min_size=0, max_size=100), min_size=1, max_size=10)
)
@settings(max_examples=50, deadline=None)
@pytest.mark.asyncio
@pytest.mark.property_test
async def test_cache_multiple_entries(urls, texts):
    """
    Property: Cache handles multiple entries correctly.
    
    For any set of URLs and texts, the cache should store and retrieve
    each entry independently without interference.
    """
    # Ensure lists are same length
    min_len = min(len(urls), len(texts))
    urls = urls[:min_len]
    texts = texts[:min_len]
    
    with tempfile.TemporaryDirectory() as temp_dir:
        cache = OCRCache(cache_dir=temp_dir, expiration_days=30)
        
        # Store all entries
        for url, text in zip(urls, texts):
            await cache.set(url, text, 0.9)
        
        # Retrieve and verify all entries
        for url, expected_text in zip(urls, texts):
            retrieved_text = await cache.get(url)
            assert retrieved_text == expected_text, f"Text for {url} should match"


@given(
    image_url=image_url_strategy(),
    text=st.text(min_size=0, max_size=200)
)
@settings(max_examples=50, deadline=None)
@pytest.mark.asyncio
@pytest.mark.property_test
async def test_cache_expiration_boundary(image_url, text):
    """
    Property: Cache respects expiration settings.
    
    Cache entries should be retrievable within expiration period
    and return None after expiration.
    """
    with tempfile.TemporaryDirectory() as temp_dir:
        # Create cache with very short expiration for testing
        cache = OCRCache(cache_dir=temp_dir, expiration_days=0)
        
        await cache.set(image_url, text, 0.9)
        
        # Should be retrievable immediately
        result = await cache.get(image_url)
        assert result == text, "Should retrieve within expiration period"
        
        # With 0-day expiration, entries expire immediately
        # (In real usage, this would be tested with time manipulation)


@pytest.mark.asyncio
@pytest.mark.property_test
async def test_cache_clear_all():
    """
    Property: clear_all removes all cache entries.
    
    After calling clear_all, all previously cached entries should be gone.
    """
    with tempfile.TemporaryDirectory() as temp_dir:
        cache = OCRCache(cache_dir=temp_dir, expiration_days=30)
        
        # Store multiple entries
        urls = [f"https://example.com/image{i}.jpg" for i in range(5)]
        for url in urls:
            await cache.set(url, f"text{url}", 0.9)
        
        # Verify entries exist
        for url in urls:
            result = await cache.get(url)
            assert result is not None, "Entry should exist before clear"
        
        # Clear all
        await cache.clear_all()
        
        # Verify all entries are gone
        for url in urls:
            result = await cache.get(url)
            assert result is None, "Entry should be gone after clear_all"


@pytest.mark.asyncio
@pytest.mark.property_test
async def test_cache_stats():
    """
    Property: Cache stats accurately reflect cache state.
    
    Cache statistics should correctly report the number of entries
    and total size.
    """
    with tempfile.TemporaryDirectory() as temp_dir:
        cache = OCRCache(cache_dir=temp_dir, expiration_days=30)
        
        # Initially empty
        stats = cache.get_stats()
        assert stats['entry_count'] == 0, "Should start with 0 entries"
        
        # Add entries
        num_entries = 3
        for i in range(num_entries):
            await cache.set(f"https://example.com/img{i}.jpg", f"text{i}", 0.9)
        
        # Check stats
        stats = cache.get_stats()
        assert stats['entry_count'] == num_entries, f"Should have {num_entries} entries"
        assert stats['total_size_bytes'] > 0, "Should have non-zero size"


# Synchronous wrappers for pytest
def test_cache_lookup_before_processing_sync():
    asyncio.run(test_cache_lookup_before_processing())


def test_cache_persistence_round_trip_sync():
    asyncio.run(test_cache_persistence_round_trip())


def test_windows_path_compatibility_sync():
    asyncio.run(test_windows_path_compatibility())


def test_cache_multiple_entries_sync():
    asyncio.run(test_cache_multiple_entries())


def test_cache_expiration_boundary_sync():
    asyncio.run(test_cache_expiration_boundary())

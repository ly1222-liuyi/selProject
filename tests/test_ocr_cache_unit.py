"""
Unit tests for OCR cache edge cases.

Tests cache with expired entries, corrupted files, and clear operations.
"""

import pytest
import asyncio
import tempfile
import json
from pathlib import Path
from datetime import datetime, timedelta

from app.services.ocr.ocr_cache import OCRCache


@pytest.mark.asyncio
async def test_cache_with_expired_entries():
    """Test that expired cache entries are not returned."""
    with tempfile.TemporaryDirectory() as temp_dir:
        # Create cache with 0-day expiration
        cache = OCRCache(cache_dir=temp_dir, expiration_days=0)
        
        image_url = "https://example.com/test.jpg"
        text = "Test text"
        
        # Store entry
        await cache.set(image_url, text, 0.9)
        
        # Manually modify timestamp to make it expired
        cache_key = cache._get_cache_key(image_url)
        cache_path = cache._get_cache_path(cache_key)
        
        # Read and modify cache file
        with open(cache_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        # Set timestamp to 2 days ago
        old_timestamp = datetime.now() - timedelta(days=2)
        data['timestamp'] = old_timestamp.isoformat()
        
        with open(cache_path, 'w', encoding='utf-8') as f:
            json.dump(data, f)
        
        # Try to retrieve - should return None (expired)
        result = await cache.get(image_url)
        assert result is None, "Expired entry should not be returned"
        
        # Cache file should be deleted
        assert not cache_path.exists(), "Expired cache file should be deleted"


@pytest.mark.asyncio
async def test_cache_with_corrupted_json():
    """Test that corrupted cache files are handled gracefully."""
    with tempfile.TemporaryDirectory() as temp_dir:
        cache = OCRCache(cache_dir=temp_dir, expiration_days=30)
        
        image_url = "https://example.com/test.jpg"
        
        # Create corrupted cache file
        cache_key = cache._get_cache_key(image_url)
        cache_path = cache._get_cache_path(cache_key)
        
        # Write invalid JSON
        with open(cache_path, 'w') as f:
            f.write("{ invalid json }")
        
        # Try to retrieve - should return None gracefully
        result = await cache.get(image_url)
        assert result is None, "Corrupted cache should return None"


@pytest.mark.asyncio
async def test_cache_clear_all_functionality():
    """Test clear_all removes all cache entries."""
    with tempfile.TemporaryDirectory() as temp_dir:
        cache = OCRCache(cache_dir=temp_dir, expiration_days=30)
        
        # Store multiple entries
        urls = [
            "https://example.com/img1.jpg",
            "https://example.com/img2.jpg",
            "https://example.com/img3.jpg"
        ]
        
        for url in urls:
            await cache.set(url, f"text for {url}", 0.9)
        
        # Verify entries exist
        for url in urls:
            result = await cache.get(url)
            assert result is not None, "Entry should exist"
        
        # Clear all
        await cache.clear_all()
        
        # Verify all entries are gone
        for url in urls:
            result = await cache.get(url)
            assert result is None, "Entry should be gone after clear_all"
        
        # Verify cache directory is empty
        cache_files = list(Path(temp_dir).glob("*.json"))
        assert len(cache_files) == 0, "Cache directory should be empty"


@pytest.mark.asyncio
async def test_cache_clear_expired_functionality():
    """Test clear_expired removes only expired entries."""
    with tempfile.TemporaryDirectory() as temp_dir:
        cache = OCRCache(cache_dir=temp_dir, expiration_days=1)
        
        # Store entries
        url1 = "https://example.com/img1.jpg"
        url2 = "https://example.com/img2.jpg"
        
        await cache.set(url1, "text1", 0.9)
        await cache.set(url2, "text2", 0.9)
        
        # Manually expire first entry
        cache_key1 = cache._get_cache_key(url1)
        cache_path1 = cache._get_cache_path(cache_key1)
        
        with open(cache_path1, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        old_timestamp = datetime.now() - timedelta(days=2)
        data['timestamp'] = old_timestamp.isoformat()
        
        with open(cache_path1, 'w', encoding='utf-8') as f:
            json.dump(data, f)
        
        # Clear expired
        await cache.clear_expired()
        
        # First entry should be gone
        result1 = await cache.get(url1)
        assert result1 is None, "Expired entry should be removed"
        
        # Second entry should still exist
        result2 = await cache.get(url2)
        assert result2 == "text2", "Non-expired entry should remain"


@pytest.mark.asyncio
async def test_cache_missing_timestamp():
    """Test cache handles entries without timestamp field."""
    with tempfile.TemporaryDirectory() as temp_dir:
        cache = OCRCache(cache_dir=temp_dir, expiration_days=30)
        
        image_url = "https://example.com/test.jpg"
        
        # Create cache entry without timestamp
        cache_key = cache._get_cache_key(image_url)
        cache_path = cache._get_cache_path(cache_key)
        
        data = {
            'url': image_url,
            'text': 'test text',
            'confidence': 0.9,
            'version': '1.0'
            # No timestamp field
        }
        
        with open(cache_path, 'w', encoding='utf-8') as f:
            json.dump(data, f)
        
        # Should handle gracefully
        result = await cache.get(image_url)
        # Without timestamp, entry is treated as valid
        assert result == 'test text', "Entry without timestamp should be retrievable"


@pytest.mark.asyncio
async def test_cache_stats_accuracy():
    """Test cache statistics are accurate."""
    with tempfile.TemporaryDirectory() as temp_dir:
        cache = OCRCache(cache_dir=temp_dir, expiration_days=30)
        
        # Initially empty
        stats = cache.get_stats()
        assert stats['entry_count'] == 0
        assert stats['total_size_bytes'] == 0
        
        # Add entries
        await cache.set("https://example.com/img1.jpg", "text1", 0.9)
        await cache.set("https://example.com/img2.jpg", "text2", 0.9)
        
        # Check stats
        stats = cache.get_stats()
        assert stats['entry_count'] == 2
        assert stats['total_size_bytes'] > 0
        assert stats['total_size_mb'] > 0
        assert 'cache_dir' in stats
        assert 'expiration_days' in stats


@pytest.mark.asyncio
async def test_cache_unicode_text():
    """Test cache handles Unicode text correctly."""
    with tempfile.TemporaryDirectory() as temp_dir:
        cache = OCRCache(cache_dir=temp_dir, expiration_days=30)
        
        image_url = "https://example.com/chinese.jpg"
        chinese_text = "你好世界 Hello World 🌍"
        
        # Store Unicode text
        await cache.set(image_url, chinese_text, 0.95)
        
        # Retrieve and verify
        result = await cache.get(image_url)
        assert result == chinese_text, "Unicode text should be preserved"


@pytest.mark.asyncio
async def test_cache_empty_text():
    """Test cache handles empty text correctly."""
    with tempfile.TemporaryDirectory() as temp_dir:
        cache = OCRCache(cache_dir=temp_dir, expiration_days=30)
        
        image_url = "https://example.com/empty.jpg"
        
        # Store empty text
        await cache.set(image_url, "", 0.0)
        
        # Retrieve and verify
        result = await cache.get(image_url)
        assert result == "", "Empty text should be cached"


@pytest.mark.asyncio
async def test_cache_very_long_text():
    """Test cache handles very long text."""
    with tempfile.TemporaryDirectory() as temp_dir:
        cache = OCRCache(cache_dir=temp_dir, expiration_days=30)
        
        image_url = "https://example.com/long.jpg"
        long_text = "A" * 10000  # 10K characters
        
        # Store long text
        await cache.set(image_url, long_text, 0.9)
        
        # Retrieve and verify
        result = await cache.get(image_url)
        assert result == long_text, "Long text should be cached correctly"
        assert len(result) == 10000


@pytest.mark.asyncio
async def test_cache_special_characters_in_url():
    """Test cache handles URLs with special characters."""
    with tempfile.TemporaryDirectory() as temp_dir:
        cache = OCRCache(cache_dir=temp_dir, expiration_days=30)
        
        # URL with query parameters and special chars
        image_url = "https://example.com/img.jpg?size=large&quality=high&user=test@email.com"
        text = "test text"
        
        # Store and retrieve
        await cache.set(image_url, text, 0.9)
        result = await cache.get(image_url)
        
        assert result == text, "URLs with special characters should work"


# Synchronous wrappers
def test_cache_with_expired_entries_sync():
    asyncio.run(test_cache_with_expired_entries())


def test_cache_with_corrupted_json_sync():
    asyncio.run(test_cache_with_corrupted_json())


def test_cache_clear_all_functionality_sync():
    asyncio.run(test_cache_clear_all_functionality())


def test_cache_clear_expired_functionality_sync():
    asyncio.run(test_cache_clear_expired_functionality())


def test_cache_missing_timestamp_sync():
    asyncio.run(test_cache_missing_timestamp())


def test_cache_stats_accuracy_sync():
    asyncio.run(test_cache_stats_accuracy())


def test_cache_unicode_text_sync():
    asyncio.run(test_cache_unicode_text())


def test_cache_empty_text_sync():
    asyncio.run(test_cache_empty_text())


def test_cache_very_long_text_sync():
    asyncio.run(test_cache_very_long_text())


def test_cache_special_characters_in_url_sync():
    asyncio.run(test_cache_special_characters_in_url())

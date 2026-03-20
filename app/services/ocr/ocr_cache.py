"""
OCR result caching system.

Provides disk-based persistent cache for OCR results to avoid redundant processing
of identical images.
"""

import hashlib
import json
import logging
import asyncio
from pathlib import Path
from typing import Optional, Dict
from datetime import datetime, timedelta

from .ocr_exceptions import OCRCacheError

logger = logging.getLogger(__name__)


class OCRCache:
    """
    Persistent cache for OCR results.
    
    Features:
    - Disk-based storage for persistence across restarts
    - SHA256 URL hashing for cache keys
    - Expiration mechanism (default 30 days)
    - Windows-compatible path handling
    """
    
    def __init__(self, cache_dir: str = "data/ocr_cache", expiration_days: int = 30):
        """
        Initialize OCR cache.
        
        Args:
            cache_dir: Directory for cache storage
            expiration_days: Number of days before cache entries expire
        """
        self.cache_dir = Path(cache_dir)
        self.expiration_days = expiration_days
        self.cache_version = "1.0"
        
        # Create cache directory if it doesn't exist
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        
        logger.info(f"OCR cache initialized: dir={self.cache_dir}, expiration={expiration_days} days")
    
    def _get_cache_key(self, image_url: str) -> str:
        """
        Generate cache key from image URL using SHA256 hash.
        
        Args:
            image_url: Image URL to hash
            
        Returns:
            SHA256 hash as hex string
        """
        return hashlib.sha256(image_url.encode('utf-8')).hexdigest()
    
    def _get_cache_path(self, cache_key: str) -> Path:
        """
        Get file path for cache entry.
        
        Args:
            cache_key: Cache key (SHA256 hash)
            
        Returns:
            Path to cache file
        """
        return self.cache_dir / f"{cache_key}.json"
    
    async def get(self, image_url: str) -> Optional[str]:
        """
        Retrieve cached OCR result for image URL.
        
        Args:
            image_url: Image URL to look up
            
        Returns:
            Cached text if found and not expired, None otherwise
        """
        try:
            cache_key = self._get_cache_key(image_url)
            cache_path = self._get_cache_path(cache_key)
            
            # Check if cache file exists
            if not cache_path.exists():
                return None
            
            # Read cache file in thread pool to avoid blocking
            loop = asyncio.get_event_loop()
            cache_data = await loop.run_in_executor(
                None,
                self._read_cache_file,
                cache_path
            )
            
            if cache_data is None:
                return None
            
            # Check expiration
            timestamp_str = cache_data.get('timestamp')
            if timestamp_str:
                timestamp = datetime.fromisoformat(timestamp_str)
                expiration_date = timestamp + timedelta(days=self.expiration_days)
                
                if datetime.now() > expiration_date:
                    logger.debug(f"Cache entry expired: {cache_key}")
                    # Delete expired entry
                    await loop.run_in_executor(None, cache_path.unlink, True)
                    return None
            
            # Return cached text
            text = cache_data.get('text', '')
            logger.debug(f"Cache hit: {cache_key}")
            return text
            
        except Exception as e:
            logger.error(f"Error reading from cache: {e}")
            return None
    
    def _read_cache_file(self, cache_path: Path) -> Optional[Dict]:
        """
        Read and parse cache file (synchronous).
        
        Args:
            cache_path: Path to cache file
            
        Returns:
            Parsed cache data or None if error
        """
        try:
            with open(cache_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            logger.warning(f"Failed to read cache file {cache_path}: {e}")
            return None
    
    async def set(self, image_url: str, text: str, confidence: float):
        """
        Store OCR result in cache.
        
        Args:
            image_url: Image URL (used as cache key)
            text: Extracted text to cache
            confidence: OCR confidence score
        """
        try:
            cache_key = self._get_cache_key(image_url)
            cache_path = self._get_cache_path(cache_key)
            
            # Prepare cache entry
            cache_entry = {
                'url': image_url,
                'text': text,
                'confidence': confidence,
                'timestamp': datetime.now().isoformat(),
                'version': self.cache_version
            }
            
            # Write cache file in thread pool to avoid blocking
            loop = asyncio.get_event_loop()
            await loop.run_in_executor(
                None,
                self._write_cache_file,
                cache_path,
                cache_entry
            )
            
            logger.debug(f"Cache stored: {cache_key}")
            
        except Exception as e:
            logger.error(f"Error writing to cache: {e}")
            # Don't raise exception - cache failures should not break OCR
    
    def _write_cache_file(self, cache_path: Path, cache_entry: Dict):
        """
        Write cache entry to file (synchronous).
        
        Args:
            cache_path: Path to cache file
            cache_entry: Cache data to write
        """
        try:
            with open(cache_path, 'w', encoding='utf-8') as f:
                json.dump(cache_entry, f, ensure_ascii=False, indent=2)
        except Exception as e:
            logger.warning(f"Failed to write cache file {cache_path}: {e}")
    
    async def clear_expired(self):
        """Remove expired cache entries."""
        try:
            loop = asyncio.get_event_loop()
            removed_count = await loop.run_in_executor(
                None,
                self._clear_expired_sync
            )
            logger.info(f"Cleared {removed_count} expired cache entries")
        except Exception as e:
            logger.error(f"Error clearing expired cache: {e}")
    
    def _clear_expired_sync(self) -> int:
        """Remove expired cache entries (synchronous)."""
        removed_count = 0
        expiration_threshold = datetime.now() - timedelta(days=self.expiration_days)
        
        for cache_file in self.cache_dir.glob("*.json"):
            try:
                cache_data = self._read_cache_file(cache_file)
                if cache_data:
                    timestamp_str = cache_data.get('timestamp')
                    if timestamp_str:
                        timestamp = datetime.fromisoformat(timestamp_str)
                        if timestamp < expiration_threshold:
                            cache_file.unlink()
                            removed_count += 1
            except Exception as e:
                logger.warning(f"Error processing cache file {cache_file}: {e}")
        
        return removed_count
    
    async def clear_all(self):
        """Remove all cache entries."""
        try:
            loop = asyncio.get_event_loop()
            removed_count = await loop.run_in_executor(
                None,
                self._clear_all_sync
            )
            logger.info(f"Cleared all cache entries ({removed_count} files)")
        except Exception as e:
            logger.error(f"Error clearing cache: {e}")
    
    def _clear_all_sync(self) -> int:
        """Remove all cache entries (synchronous)."""
        removed_count = 0
        for cache_file in self.cache_dir.glob("*.json"):
            try:
                cache_file.unlink()
                removed_count += 1
            except Exception as e:
                logger.warning(f"Error deleting cache file {cache_file}: {e}")
        return removed_count
    
    def get_stats(self) -> Dict:
        """
        Return cache statistics.
        
        Returns:
            Dictionary with cache statistics
        """
        try:
            cache_files = list(self.cache_dir.glob("*.json"))
            total_size = sum(f.stat().st_size for f in cache_files)
            
            return {
                'entry_count': len(cache_files),
                'total_size_bytes': total_size,
                'total_size_mb': round(total_size / (1024 * 1024), 2),
                'cache_dir': str(self.cache_dir),
                'expiration_days': self.expiration_days
            }
        except Exception as e:
            logger.error(f"Error getting cache stats: {e}")
            return {
                'entry_count': 0,
                'total_size_bytes': 0,
                'total_size_mb': 0.0,
                'cache_dir': str(self.cache_dir),
                'expiration_days': self.expiration_days,
                'error': str(e)
            }

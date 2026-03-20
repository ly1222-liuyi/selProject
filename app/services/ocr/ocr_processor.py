"""
OCR Processor - Orchestrates the complete OCR workflow.

This module coordinates image downloading, caching, OCR processing,
and content merging for MediaContent objects.
"""

import asyncio
import logging
import time
from typing import Optional, List, Tuple
import httpx

from .ocr_engine import OCREngine, OCRResult
from .ocr_cache import OCRCache
from .ocr_components import OCRConfig, OCRMetrics, ContentMerger

logger = logging.getLogger(__name__)


class OCRProcessor:
    """
    Orchestrates OCR processing workflow.
    
    Workflow:
    1. Check if processing needed (text threshold, images present)
    2. Select images to process (max limit)
    3. For each image:
       - Check cache
       - Download if needed
       - Extract text with timeout
       - Store in cache
    4. Merge extracted text into content
    5. Update metrics
    """
    
    def __init__(
        self,
        engine: OCREngine,
        cache: OCRCache,
        config: OCRConfig
    ):
        """
        Initialize OCR processor.
        
        Args:
            engine: OCR engine instance
            cache: OCR cache instance
            config: OCR configuration
        """
        self.engine = engine
        self.cache = cache
        self.config = config
        self.metrics = OCRMetrics()
        
        logger.info(f"OCRProcessor initialized: engine={config.engine}, threshold={config.text_threshold}")
    
    async def should_process(self, content) -> bool:
        """
        Determine if OCR processing should be applied.
        
        Returns True if:
        - OCR is enabled in config
        - Content has images
        - Text content is below threshold
        
        Args:
            content: MediaContent object
            
        Returns:
            True if OCR should be applied, False otherwise
        """
        # Check if OCR is enabled
        if not self.config.enabled:
            return False
        
        # Check if content has images
        if not content.images or len(content.images) == 0:
            return False
        
        # Check if text content is below threshold
        text_length = len(content.content) if content.content else 0
        
        return text_length < self.config.text_threshold
    
    async def process_content(self, content):
        """
        Process a MediaContent object with OCR.
        
        Workflow:
        1. Check if processing needed
        2. Select images to process (max configured limit)
        3. For each image:
           - Check cache
           - Download if needed
           - Extract text
           - Store in cache
        4. Merge extracted text into content
        5. Update metrics
        
        Args:
            content: MediaContent object
            
        Returns:
            Updated MediaContent with extracted text
        """
        # Check if processing needed
        if not await self.should_process(content):
            logger.debug(f"Skipping OCR for content: {content.note_id}")
            return content
        
        logger.info(f"Starting OCR processing for content: {content.note_id}, images={len(content.images)}")
        
        # Select images to process (limit to max_images_per_post)
        images_to_process = content.images[:self.config.max_images_per_post]
        
        # Process each image
        extracted_texts: List[Tuple[int, str, float]] = []
        
        for idx, image_url in enumerate(images_to_process):
            try:
                # Check cache first
                cached_text = await self.cache.get(image_url)
                
                if cached_text is not None:
                    # Cache hit
                    logger.debug(f"Cache hit for image {idx}: {image_url[:50]}...")
                    self.metrics.record_success(0.0, from_cache=True)
                    extracted_texts.append((idx, cached_text, 1.0))  # Cached results have confidence 1.0
                    continue
                
                # Cache miss - process image
                logger.debug(f"Cache miss for image {idx}: {image_url[:50]}...")
                
                # Process with timeout
                start_time = time.time()
                result = await self._process_single_image(image_url, self.config.ocr_timeout)
                processing_time = time.time() - start_time
                
                if result and result.success and result.text.strip():
                    # Store in cache
                    await self.cache.set(image_url, result.text, result.confidence)
                    
                    # Record success
                    self.metrics.record_success(processing_time, from_cache=False)
                    extracted_texts.append((idx, result.text, result.confidence))
                    
                    logger.info(f"OCR success for image {idx}: {len(result.text)} chars, confidence={result.confidence:.2f}")
                else:
                    # Record failure
                    self.metrics.record_failure()
                    error_msg = result.error_message if result else "Unknown error"
                    logger.warning(f"OCR failed for image {idx}: {error_msg}")
                
            except Exception as e:
                # Error isolation - don't let one image failure affect others
                logger.error(f"Exception processing image {idx}: {e}")
                self.metrics.record_failure()
                continue
        
        # Merge extracted texts into content
        if extracted_texts:
            logger.info(f"Merging {len(extracted_texts)} OCR results into content")
            merged_content = ContentMerger.merge(content, extracted_texts)
            return merged_content
        else:
            logger.info("No OCR results to merge")
            return content
    
    async def _process_single_image(
        self,
        image_url: str,
        timeout: float
    ) -> Optional[OCRResult]:
        """
        Process a single image with timeout protection.
        
        Args:
            image_url: URL of image to process
            timeout: Timeout in seconds
            
        Returns:
            OCRResult or None if timeout/error
        """
        try:
            # Download image with timeout
            image_data = await asyncio.wait_for(
                self._download_image(image_url),
                timeout=timeout / 2  # Use half timeout for download
            )
            
            if image_data is None:
                return OCRResult(
                    text="",
                    confidence=0.0,
                    success=False,
                    error_message="Failed to download image"
                )
            
            # Extract text with timeout
            result = await asyncio.wait_for(
                self.engine.extract_text(image_data),
                timeout=timeout / 2  # Use half timeout for OCR
            )
            
            return result
            
        except asyncio.TimeoutError:
            logger.warning(f"Timeout processing image: {image_url[:50]}...")
            return OCRResult(
                text="",
                confidence=0.0,
                success=False,
                error_message="Processing timeout"
            )
        except Exception as e:
            logger.error(f"Error processing image: {e}")
            return OCRResult(
                text="",
                confidence=0.0,
                success=False,
                error_message=str(e)
            )
    
    async def _download_image(self, url: str) -> Optional[bytes]:
        """
        Download image from URL.
        
        Args:
            url: Image URL
            
        Returns:
            Image binary data or None on failure
        """
        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                response = await client.get(url)
                response.raise_for_status()
                return response.content
        except Exception as e:
            logger.error(f"Failed to download image from {url[:50]}...: {e}")
            return None
    
    def get_metrics(self) -> dict:
        """
        Get OCR processing metrics.
        
        Returns:
            Dictionary with metrics
        """
        return self.metrics.get_stats()
    
    def reset_metrics(self):
        """Reset OCR metrics."""
        self.metrics.reset()

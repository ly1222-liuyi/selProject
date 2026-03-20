# Design Document: MediaCrawler OCR Enhancement

## Overview

This design document describes the architecture and implementation approach for adding OCR (Optical Character Recognition) capabilities to the MediaCrawler service. The enhancement addresses the limitation where text content embedded in images from 小红书 posts is not extracted, resulting in incomplete content for indexing and search.

### Key Design Goals

1. **Non-invasive Integration**: OCR functionality integrates seamlessly with existing MediaCrawler architecture without breaking current functionality
2. **Performance Preservation**: Asynchronous processing ensures OCR does not block the main crawl flow
3. **High Chinese Text Accuracy**: PaddleOCR provides superior Chinese character recognition (>90% accuracy)
4. **Resource Efficiency**: Caching prevents redundant processing of identical images
5. **Graceful Degradation**: OCR failures do not impact core crawling functionality

### Design Approach

The design follows a modular architecture with three main components:

1. **OCREngine**: Abstraction layer supporting multiple OCR backends (PaddleOCR, Tesseract, Cloud APIs)
2. **OCRProcessor**: Orchestrates async image processing, caching, and content merging
3. **OCRCache**: Persistent storage for OCR results indexed by image URL hash

The integration point is the `MediaCrawlerService.search()` method, where OCR processing is triggered after initial content extraction when text content is below the threshold.

## Architecture

### Component Diagram

```mermaid
graph TB
    subgraph "MediaCrawler Service"
        MCS[MediaCrawlerService]
        MC[MediaContent]
    end
    
    subgraph "OCR Enhancement Layer"
        OCRP[OCRProcessor]
        OCRE[OCREngine]
        OCRC[OCRCache]
        CM[ContentMerger]
    end
    
    subgraph "OCR Backends"
        PADDLE[PaddleOCR]
        TESS[Tesseract]
        CLOUD[Cloud OCR APIs]
    end
    
    MCS -->|creates| MC
    MCS -->|triggers| OCRP
    OCRP -->|checks cache| OCRC
    OCRP -->|downloads images| IMG[Image Downloader]
    OCRP -->|processes| OCRE
    OCRP -->|merges text| CM
    CM -->|updates| MC
    OCRE -->|uses| PADDLE
    OCRE -->|fallback| TESS
    OCRE -->|fallback| CLOUD
    OCRP -->|stores results| OCRC
```

### Data Flow

```mermaid
sequenceDiagram
    participant MCS as MediaCrawlerService
    participant OCRP as OCRProcessor
    participant OCRC as OCRCache
    participant IMG as ImageDownloader
    participant OCRE as OCREngine
    participant CM as ContentMerger
    
    MCS->>MCS: Extract content from API
    MCS->>MCS: Check if desc length < threshold
    alt Text content insufficient
        MCS->>OCRP: process_content_async(MediaContent)
        OCRP->>OCRP: Select images (max 3)
        loop For each image
            OCRP->>OCRC: get_cached_result(image_url)
            alt Cache hit
                OCRC-->>OCRP: Return cached text
            else Cache miss
                OCRP->>IMG: download_image(url)
                IMG-->>OCRP: Image binary data
                OCRP->>OCRE: extract_text(image_data)
                OCRE-->>OCRP: Extracted text + confidence
                OCRP->>OCRC: store_result(url, text)
            end
        end
        OCRP->>CM: merge_extracted_text(content, texts)
        CM-->>OCRP: Updated MediaContent
        OCRP-->>MCS: Processing complete
    end
    MCS->>MCS: Continue with next content
```

### Integration Points

1. **MediaCrawlerService.search()**: After extracting MediaContent from API response, check text threshold and trigger OCR
2. **Configuration**: Load OCR settings from `app/config.py`
3. **Monitoring**: Report OCR metrics through existing monitoring service
4. **Logging**: Use existing logger for OCR events and errors

## Components and Interfaces

### 1. OCREngine (Abstract Base Class)

**Purpose**: Provides a unified interface for different OCR backends

**Interface**:
```python
from abc import ABC, abstractmethod
from typing import Optional, Tuple
from dataclasses import dataclass

@dataclass
class OCRResult:
    """OCR extraction result"""
    text: str
    confidence: float
    success: bool
    error_message: Optional[str] = None

class OCREngine(ABC):
    """Abstract base class for OCR engines"""
    
    @abstractmethod
    async def initialize(self) -> bool:
        """Initialize the OCR engine. Returns True if successful."""
        pass
    
    @abstractmethod
    async def extract_text(self, image_data: bytes) -> OCRResult:
        """
        Extract text from image binary data.
        
        Args:
            image_data: Image binary data (JPEG, PNG, etc.)
            
        Returns:
            OCRResult with extracted text and confidence score
        """
        pass
    
    @abstractmethod
    async def close(self):
        """Clean up resources"""
        pass
```

**Implementations**:

- **PaddleOCREngine**: Primary engine for Chinese text
  - Uses PaddleOCR library with Chinese language model
  - Supports both simplified and traditional Chinese
  - Handles mixed Chinese/English text
  - Configuration: `lang='ch'`, `use_angle_cls=True`, `use_gpu=False` (Windows compatibility)

- **TesseractOCREngine**: Fallback engine
  - Uses pytesseract wrapper for Tesseract OCR
  - Configuration: `lang='chi_sim+chi_tra+eng'`
  - Lower accuracy but more widely available

- **CloudOCREngine**: Cloud-based fallback (future enhancement)
  - Placeholder for cloud OCR services (Azure, Google Cloud Vision)
  - Used when local engines unavailable

### 2. OCRProcessor

**Purpose**: Orchestrates OCR processing workflow including caching, async execution, and content merging

**Interface**:
```python
from typing import List, Optional
import asyncio

class OCRProcessor:
    """Orchestrates OCR processing for MediaContent"""
    
    def __init__(
        self,
        engine: OCREngine,
        cache: 'OCRCache',
        config: 'OCRConfig'
    ):
        self.engine = engine
        self.cache = cache
        self.config = config
        self.metrics = OCRMetrics()
    
    async def should_process(self, content: MediaContent) -> bool:
        """
        Determine if OCR processing should be applied.
        
        Returns True if:
        - OCR is enabled in config
        - Content has images
        - Text content is below threshold
        """
        pass
    
    async def process_content(self, content: MediaContent) -> MediaContent:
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
        
        Returns updated MediaContent with extracted text
        """
        pass
    
    async def _process_single_image(
        self,
        image_url: str,
        timeout: float
    ) -> Optional[OCRResult]:
        """
        Process a single image with timeout protection.
        
        Returns OCRResult or None if timeout/error
        """
        pass
    
    async def _download_image(self, url: str) -> Optional[bytes]:
        """Download image from URL. Returns None on failure."""
        pass
```

**Key Behaviors**:

- **Selective Processing**: Only processes content where `len(content.content) < config.text_threshold`
- **Image Limit**: Processes maximum of `config.max_images_per_post` images (default: 3)
- **Timeout Protection**: Each image processing has `config.ocr_timeout` seconds timeout (default: 30s)
- **Error Isolation**: Exceptions in one image don't affect others
- **Async Execution**: All I/O operations (download, OCR) are async

### 3. OCRCache

**Purpose**: Persistent cache for OCR results to avoid redundant processing

**Interface**:
```python
import hashlib
import json
from pathlib import Path
from typing import Optional
from datetime import datetime, timedelta

class OCRCache:
    """Persistent cache for OCR results"""
    
    def __init__(self, cache_dir: Path, expiration_days: int = 30):
        self.cache_dir = cache_dir
        self.expiration_days = expiration_days
        self.cache_dir.mkdir(parents=True, exist_ok=True)
    
    def _get_cache_key(self, image_url: str) -> str:
        """Generate cache key from image URL using SHA256 hash"""
        return hashlib.sha256(image_url.encode()).hexdigest()
    
    async def get(self, image_url: str) -> Optional[str]:
        """
        Retrieve cached OCR result for image URL.
        
        Returns None if:
        - No cache entry exists
        - Cache entry is expired
        - Cache file is corrupted
        """
        pass
    
    async def set(self, image_url: str, text: str, confidence: float):
        """
        Store OCR result in cache.
        
        Cache entry format:
        {
            "url": "...",
            "text": "...",
            "confidence": 0.95,
            "timestamp": "2024-01-15T10:30:00",
            "version": "1.0"
        }
        """
        pass
    
    async def clear_expired(self):
        """Remove expired cache entries"""
        pass
    
    async def clear_all(self):
        """Remove all cache entries"""
        pass
    
    def get_stats(self) -> dict:
        """Return cache statistics (size, entry count, hit rate)"""
        pass
```

**Storage Structure**:
```
data/
  ocr_cache/
    <hash1>.json
    <hash2>.json
    ...
```

**Cache Entry Lifecycle**:
1. Image URL hashed to generate cache key
2. Check if cache file exists and is not expired
3. If valid, return cached text
4. If invalid/missing, perform OCR and store result
5. Periodic cleanup removes expired entries

### 4. ContentMerger

**Purpose**: Intelligently merge extracted text with existing MediaContent

**Interface**:
```python
class ContentMerger:
    """Merges OCR extracted text with MediaContent"""
    
    @staticmethod
    def merge(
        content: MediaContent,
        extracted_texts: List[Tuple[int, str, float]]
    ) -> MediaContent:
        """
        Merge extracted texts into MediaContent.
        
        Args:
            content: Original MediaContent
            extracted_texts: List of (image_index, text, confidence) tuples
        
        Returns:
            Updated MediaContent with merged text
        
        Merging strategy:
        1. Preserve original title and desc
        2. Append section header: "\n\n[图片文字内容]"
        3. For each extracted text:
           - Add label: "图片{index+1}文字: "
           - Add extracted text
           - Add confidence if < 0.8: " (置信度: {conf:.0%})"
        4. Ensure final content is not empty
        """
        pass
```

**Example Output**:
```
Original content: "这是一个简短的描述"

After OCR merge:
这是一个简短的描述

[图片文字内容]
图片1文字: 今日特价商品清单
1. 苹果 - 5元/斤
2. 香蕉 - 3元/斤
3. 橙子 - 4元/斤

图片2文字: 营业时间：9:00-21:00 (置信度: 75%)
```

### 5. OCRConfig

**Purpose**: Configuration management for OCR settings

**Interface**:
```python
from dataclasses import dataclass
from typing import Literal

@dataclass
class OCRConfig:
    """OCR configuration settings"""
    
    # Enable/disable OCR
    enabled: bool = True
    
    # OCR engine selection
    engine: Literal['paddleocr', 'tesseract', 'cloud'] = 'paddleocr'
    
    # Processing thresholds
    text_threshold: int = 20  # Min chars in desc to skip OCR
    max_images_per_post: int = 3  # Max images to process per post
    ocr_timeout: float = 30.0  # Timeout per image in seconds
    
    # Cache settings
    cache_enabled: bool = True
    cache_expiration_days: int = 30
    cache_dir: str = "data/ocr_cache"
    
    # PaddleOCR specific
    paddleocr_lang: str = 'ch'  # Chinese
    paddleocr_use_gpu: bool = False  # Windows compatibility
    paddleocr_use_angle_cls: bool = True  # Handle rotated text
    
    # Tesseract specific
    tesseract_lang: str = 'chi_sim+chi_tra+eng'
    tesseract_config: str = '--psm 6'  # Assume uniform block of text
    
    @classmethod
    def from_app_config(cls, app_config) -> 'OCRConfig':
        """Load OCR config from application config"""
        return cls(
            enabled=app_config.OCR_ENABLED,
            engine=app_config.OCR_ENGINE,
            text_threshold=app_config.OCR_TEXT_THRESHOLD,
            max_images_per_post=app_config.OCR_MAX_IMAGES,
            ocr_timeout=app_config.OCR_TIMEOUT,
            cache_enabled=app_config.OCR_CACHE_ENABLED,
            cache_expiration_days=app_config.OCR_CACHE_EXPIRATION_DAYS,
        )
```

**Configuration in app/config.py**:
```python
# OCR Settings
OCR_ENABLED: bool = os.getenv("OCR_ENABLED", "true").lower() == "true"
OCR_ENGINE: str = os.getenv("OCR_ENGINE", "paddleocr")
OCR_TEXT_THRESHOLD: int = int(os.getenv("OCR_TEXT_THRESHOLD", "20"))
OCR_MAX_IMAGES: int = int(os.getenv("OCR_MAX_IMAGES", "3"))
OCR_TIMEOUT: float = float(os.getenv("OCR_TIMEOUT", "30.0"))
OCR_CACHE_ENABLED: bool = os.getenv("OCR_CACHE_ENABLED", "true").lower() == "true"
OCR_CACHE_EXPIRATION_DAYS: int = int(os.getenv("OCR_CACHE_EXPIRATION_DAYS", "30"))
```

### 6. OCRMetrics

**Purpose**: Track OCR performance metrics for monitoring

**Interface**:
```python
from dataclasses import dataclass, field
from typing import List
import time

@dataclass
class OCRMetrics:
    """OCR performance metrics"""
    
    images_processed: int = 0
    images_cached: int = 0
    images_failed: int = 0
    total_processing_time: float = 0.0
    processing_times: List[float] = field(default_factory=list)
    
    def record_success(self, processing_time: float, from_cache: bool):
        """Record successful OCR processing"""
        self.images_processed += 1
        if from_cache:
            self.images_cached += 1
        else:
            self.total_processing_time += processing_time
            self.processing_times.append(processing_time)
    
    def record_failure(self):
        """Record OCR processing failure"""
        self.images_failed += 1
    
    def get_stats(self) -> dict:
        """
        Return statistics dictionary.
        
        Returns:
        {
            "images_processed": 150,
            "images_cached": 45,
            "images_failed": 5,
            "cache_hit_rate": 0.30,
            "success_rate": 0.967,
            "avg_processing_time": 2.5,
            "total_processing_time": 262.5
        }
        """
        total_attempts = self.images_processed + self.images_failed
        non_cached = self.images_processed - self.images_cached
        
        return {
            "images_processed": self.images_processed,
            "images_cached": self.images_cached,
            "images_failed": self.images_failed,
            "cache_hit_rate": self.images_cached / total_attempts if total_attempts > 0 else 0.0,
            "success_rate": self.images_processed / total_attempts if total_attempts > 0 else 0.0,
            "avg_processing_time": (
                self.total_processing_time / non_cached if non_cached > 0 else 0.0
            ),
            "total_processing_time": self.total_processing_time
        }
    
    def reset(self):
        """Reset all metrics"""
        self.images_processed = 0
        self.images_cached = 0
        self.images_failed = 0
        self.total_processing_time = 0.0
        self.processing_times.clear()
```

## Data Models

### MediaContent Enhancement

The existing `MediaContent` dataclass requires no structural changes. OCR extracted text is merged into the existing `content` field.

**Before OCR**:
```python
MediaContent(
    title="美食推荐",
    content="这是一个简短的描述",
    url="https://www.xiaohongshu.com/explore/123",
    platform="xiaohongshu",
    images=["https://image1.jpg", "https://image2.jpg"]
)
```

**After OCR**:
```python
MediaContent(
    title="美食推荐",
    content="""这是一个简短的描述

[图片文字内容]
图片1文字: 今日特价商品清单
1. 苹果 - 5元/斤
2. 香蕉 - 3元/斤

图片2文字: 营业时间：9:00-21:00""",
    url="https://www.xiaohongshu.com/explore/123",
    platform="xiaohongshu",
    images=["https://image1.jpg", "https://image2.jpg"]
)
```

### OCRResult

```python
@dataclass
class OCRResult:
    """Result from OCR processing"""
    text: str                      # Extracted text
    confidence: float              # Confidence score (0.0-1.0)
    success: bool                  # Whether extraction succeeded
    error_message: Optional[str]   # Error message if failed
```

### Cache Entry

```python
{
    "url": "https://image.example.com/photo.jpg",
    "text": "提取的文字内容",
    "confidence": 0.95,
    "timestamp": "2024-01-15T10:30:00",
    "version": "1.0"
}
```



## Correctness Properties

A property is a characteristic or behavior that should hold true across all valid executions of a system—essentially, a formal statement about what the system should do. Properties serve as the bridge between human-readable specifications and machine-verifiable correctness guarantees.

### Property 1: OCR Engine Input Acceptance and Error Handling

*For any* valid image data (either as URL string or binary bytes), the OCR engine should accept the input without raising exceptions, and return an OCRResult with a success flag indicating whether extraction succeeded.

**Validates: Requirements 1.4, 1.5, 1.6**

### Property 2: Selective OCR Processing Conditions

*For any* MediaContent object, OCR processing should be triggered if and only if: (1) the content has at least one image, AND (2) the desc field length is less than the configured text threshold. If either condition is false, OCR should be skipped.

**Validates: Requirements 2.1, 2.3, 2.4**

### Property 3: Image Processing Limit

*For any* MediaContent object with images, the number of images actually processed by OCR should never exceed the configured maximum (max_images_per_post), regardless of how many images are available.

**Validates: Requirements 2.5**

### Property 4: Content Update After OCR

*For any* MediaContent that undergoes OCR processing with successful text extraction, the content field in the returned MediaContent should contain the extracted text appended to the original content.

**Validates: Requirements 3.3**

### Property 5: Configuration-Driven Processing

*For any* MediaContent object, when OCR is disabled in the configuration, no OCR processing should occur and the MediaContent should be returned unchanged.

**Validates: Requirements 4.6**

### Property 6: Content Merging Structure

*For any* MediaContent with extracted text from OCR, the merged content should: (1) contain the section header "[图片文字内容]", (2) label each extracted text segment with "图片{N}文字:", and (3) preserve all extracted text in the final output.

**Validates: Requirements 5.1, 5.2, 5.3**

### Property 7: Title and Description Preservation

*For any* MediaContent that goes through OCR processing and content merging, the title and desc fields should remain identical to their original values (invariant property).

**Validates: Requirements 5.4**

### Property 8: Non-Empty Content Guarantee

*For any* MediaContent after OCR processing and merging, the content field should never be empty, even if OCR extraction fails for all images.

**Validates: Requirements 5.5**

### Property 9: Error Isolation in Multi-Image Processing

*For any* MediaContent with multiple images, if OCR processing fails for one image (download failure or processing exception), the system should continue processing the remaining images and not propagate the exception to the caller.

**Validates: Requirements 6.2, 6.3, 6.5**

### Property 10: Cache Lookup Before Processing

*For any* image URL that has been processed before and has a valid cache entry, the system should return the cached text without performing OCR again.

**Validates: Requirements 7.2, 7.3**

### Property 11: Cache Persistence Round-Trip

*For any* image URL and extracted text stored in the cache, after restarting the application, retrieving the cache entry for that URL should return the same extracted text.

**Validates: Requirements 7.4**

### Property 12: Multi-Language Text Support

*For any* image containing Chinese text (simplified or traditional) or mixed Chinese-English text, the OCR engine should extract text from both languages without errors.

**Validates: Requirements 9.2, 9.3**

### Property 13: Multi-Line Layout Preservation

*For any* image containing multi-line text, the extracted text should preserve line breaks, maintaining the relative order of text lines from the original image.

**Validates: Requirements 9.4**

### Property 14: Low-Confidence Marking

*For any* OCR result with a confidence score below 0.6, the merged content should include a confidence indicator (e.g., "(置信度: XX%)") next to the extracted text.

**Validates: Requirements 9.5**

### Property 15: Windows Path Compatibility

*For any* cache operation on Windows platform, the cache file paths should use Windows-compatible path separators and be accessible without path-related errors.

**Validates: Requirements 10.2**

## Error Handling

### Error Categories and Strategies

1. **OCR Engine Initialization Errors**
   - **Cause**: Missing dependencies, incompatible versions, insufficient permissions
   - **Strategy**: Log error, disable OCR for the session, continue crawling without OCR
   - **User Impact**: Crawling continues normally, but image text is not extracted
   - **Recovery**: User installs missing dependencies and restarts application

2. **Image Download Errors**
   - **Cause**: Network timeout, invalid URL, 404 not found, access denied
   - **Strategy**: Log error with URL, skip this image, continue with remaining images
   - **User Impact**: Text from failed image is not extracted, other images processed normally
   - **Recovery**: Automatic retry on next crawl if image URL is encountered again

3. **OCR Processing Errors**
   - **Cause**: Corrupted image data, unsupported format, OCR library exception
   - **Strategy**: Catch exception, log error details, return empty OCRResult, continue processing
   - **User Impact**: Text from failed image is not extracted
   - **Recovery**: Automatic retry on next crawl (cache miss will trigger re-processing)

4. **Timeout Errors**
   - **Cause**: OCR processing exceeds configured timeout (e.g., very large image)
   - **Strategy**: Cancel async task, log timeout, continue with next image
   - **User Impact**: Text from timed-out image is not extracted
   - **Recovery**: User can increase timeout in configuration

5. **Cache Errors**
   - **Cause**: Disk full, permission denied, corrupted cache file
   - **Strategy**: Log error, skip cache for this operation, perform OCR directly
   - **User Impact**: Slight performance degradation (no cache benefit)
   - **Recovery**: Automatic recovery on next operation if disk space freed

6. **Content Merging Errors**
   - **Cause**: Unexpected data structure, encoding issues
   - **Strategy**: Log error, return original MediaContent unchanged
   - **User Impact**: Original content preserved, extracted text not added
   - **Recovery**: Automatic retry on next crawl

### Error Logging Format

All OCR errors are logged with structured information for debugging:

```python
logger.error(
    "OCR processing failed",
    extra={
        "component": "OCRProcessor",
        "operation": "process_single_image",
        "image_url": image_url,
        "error_type": type(e).__name__,
        "error_message": str(e),
        "note_id": content.note_id,
        "platform": content.platform
    }
)
```

### Graceful Degradation

The OCR enhancement is designed to degrade gracefully:

1. **OCR Disabled**: System functions identically to pre-OCR version
2. **OCR Engine Unavailable**: Crawling continues, only image URLs are captured
3. **Partial OCR Failure**: Successfully extracted text from some images is still merged
4. **Complete OCR Failure**: Original content is preserved unchanged

### Exception Hierarchy

```python
class OCRException(Exception):
    """Base exception for OCR-related errors"""
    pass

class OCREngineInitError(OCRException):
    """OCR engine failed to initialize"""
    pass

class OCRProcessingError(OCRException):
    """OCR processing failed for an image"""
    pass

class OCRTimeoutError(OCRException):
    """OCR processing exceeded timeout"""
    pass

class OCRCacheError(OCRException):
    """Cache operation failed"""
    pass
```

## Testing Strategy

### Dual Testing Approach

The testing strategy employs both unit tests and property-based tests to ensure comprehensive coverage:

- **Unit Tests**: Verify specific examples, edge cases, and error conditions
- **Property Tests**: Verify universal properties across all inputs using randomized test data

Both approaches are complementary and necessary. Unit tests catch concrete bugs in specific scenarios, while property tests verify general correctness across a wide range of inputs.

### Property-Based Testing Configuration

**Library Selection**: Use `hypothesis` for Python property-based testing

**Test Configuration**:
- Minimum 100 iterations per property test (due to randomization)
- Each property test references its design document property
- Tag format: `# Feature: media-crawler-ocr-enhancement, Property {N}: {property_text}`

**Example Property Test Structure**:
```python
from hypothesis import given, strategies as st
import pytest

# Feature: media-crawler-ocr-enhancement, Property 2: Selective OCR Processing Conditions
@given(
    desc_length=st.integers(min_value=0, max_value=100),
    num_images=st.integers(min_value=0, max_value=10),
    threshold=st.integers(min_value=10, max_value=50)
)
@pytest.mark.property_test
def test_selective_ocr_processing(desc_length, num_images, threshold):
    """
    Property: OCR should be triggered iff content has images AND desc < threshold
    """
    content = create_media_content(desc_length=desc_length, num_images=num_images)
    processor = OCRProcessor(config=OCRConfig(text_threshold=threshold))
    
    should_process = await processor.should_process(content)
    
    expected = (num_images > 0) and (desc_length < threshold)
    assert should_process == expected
```

### Unit Testing Focus Areas

Unit tests should focus on:

1. **Specific Examples**:
   - OCR engine initialization with valid/invalid config
   - Processing a single image with known text
   - Cache hit/miss scenarios
   - Content merging with 1, 2, 3 images

2. **Edge Cases**:
   - Empty image list
   - Desc exactly at threshold
   - Image URL with special characters
   - Very long extracted text
   - Unicode and emoji in extracted text

3. **Error Conditions**:
   - Network timeout during image download
   - Corrupted image data
   - OCR library not installed
   - Disk full during cache write
   - Invalid cache file format

4. **Integration Points**:
   - MediaCrawlerService integration
   - Configuration loading
   - Metrics reporting
   - Logging output

### Test Data Generators

For property-based tests, define custom generators:

```python
from hypothesis import strategies as st

# Generate MediaContent with controlled properties
@st.composite
def media_content_strategy(draw):
    desc_length = draw(st.integers(min_value=0, max_value=200))
    num_images = draw(st.integers(min_value=0, max_value=10))
    
    return MediaContent(
        title=draw(st.text(min_size=1, max_size=50)),
        content=draw(st.text(min_size=desc_length, max_size=desc_length)),
        url=draw(st.text(min_size=10, max_size=100)),
        platform="xiaohongshu",
        images=[f"https://image{i}.jpg" for i in range(num_images)]
    )

# Generate OCR results with controlled confidence
@st.composite
def ocr_result_strategy(draw):
    return OCRResult(
        text=draw(st.text(min_size=0, max_size=500)),
        confidence=draw(st.floats(min_value=0.0, max_value=1.0)),
        success=draw(st.booleans()),
        error_message=draw(st.one_of(st.none(), st.text(min_size=1, max_size=100)))
    )
```

### Test Coverage Goals

- **Line Coverage**: Minimum 85% for OCR-related code
- **Branch Coverage**: Minimum 80% for conditional logic
- **Property Tests**: All 15 correctness properties implemented
- **Unit Tests**: Minimum 30 unit tests covering examples and edge cases

### Continuous Integration

All tests run automatically on:
- Pull request creation
- Commit to main branch
- Nightly builds (for longer-running property tests with more iterations)

### Performance Testing

While not part of property-based testing, performance benchmarks should be established:

- **OCR Processing Time**: < 5 seconds per image (average)
- **Cache Lookup Time**: < 10ms
- **Content Merging Time**: < 1ms
- **Memory Usage**: < 500MB additional for OCR engine

### Manual Testing Checklist

Before release, manually verify:

1. ✓ PaddleOCR installs successfully on Windows 10/11
2. ✓ OCR extracts Chinese text from sample 小红书 images
3. ✓ Cache persists across application restarts
4. ✓ Configuration changes take effect
5. ✓ Metrics appear in monitoring dashboard
6. ✓ Error logs are informative and actionable
7. ✓ Crawling performance is not significantly degraded

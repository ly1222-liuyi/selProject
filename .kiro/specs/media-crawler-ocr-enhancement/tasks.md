# Implementation Plan: MediaCrawler OCR Enhancement

## Overview

This implementation plan breaks down the OCR enhancement feature into discrete, incremental coding tasks. Each task builds on previous work, with testing integrated throughout to validate functionality early. The implementation follows a bottom-up approach: core OCR components first, then integration with MediaCrawler, and finally configuration and monitoring.

## Tasks

- [x] 1. Set up OCR infrastructure and base classes
  - Create `app/services/ocr/` directory structure
  - Define OCRResult dataclass with text, confidence, success, and error_message fields
  - Define OCREngine abstract base class with initialize(), extract_text(), and close() methods
  - Define OCRException hierarchy (OCREngineInitError, OCRProcessingError, OCRTimeoutError, OCRCacheError)
  - _Requirements: 1.4, 1.5, 1.6_

- [x] 1.1 Write property test for OCR engine input acceptance
  - **Property 1: OCR Engine Input Acceptance and Error Handling**
  - **Validates: Requirements 1.4, 1.5, 1.6**

- [x] 2. Implement PaddleOCR engine
  - [x] 2.1 Create PaddleOCREngine class implementing OCREngine interface
    - Implement initialize() to load PaddleOCR with Chinese language model
    - Configure for Windows compatibility (use_gpu=False, use_angle_cls=True)
    - Implement extract_text() to process image bytes and return OCRResult
    - Handle PaddleOCR exceptions and convert to OCRResult with success=False
    - _Requirements: 1.1, 1.3, 1.5, 1.6_

  - [x] 2.2 Write unit tests for PaddleOCREngine
    - Test initialization with valid configuration
    - Test text extraction from sample Chinese text image
    - Test error handling for corrupted image data
    - Test mixed Chinese-English text extraction
    - _Requirements: 1.1, 9.2, 9.3_

- [x] 3. Implement Tesseract OCR fallback engine
  - [x] 3.1 Create TesseractOCREngine class implementing OCREngine interface
    - Implement initialize() to verify Tesseract installation
    - Configure for Chinese language support (chi_sim+chi_tra+eng)
    - Implement extract_text() using pytesseract wrapper
    - Handle Tesseract exceptions gracefully
    - _Requirements: 1.2, 1.3_

  - [x] 3.2 Write unit test for fallback behavior
    - Test that TesseractOCREngine is used when PaddleOCR unavailable
    - _Requirements: 1.2_

- [x] 4. Implement OCR cache system
  - [x] 4.1 Create OCRCache class with disk-based persistence
    - Implement _get_cache_key() using SHA256 hash of image URL
    - Implement get() to retrieve cached results with expiration check
    - Implement set() to store OCR results as JSON files
    - Implement clear_expired() to remove old cache entries
    - Implement clear_all() to remove all cache entries
    - Implement get_stats() to return cache statistics
    - Use pathlib for Windows-compatible path handling
    - _Requirements: 7.1, 7.2, 7.3, 7.4, 7.5, 7.6, 10.2_

  - [x] 4.2 Write property test for cache lookup behavior
    - **Property 10: Cache Lookup Before Processing**
    - **Validates: Requirements 7.2, 7.3**

  - [x] 4.3 Write property test for cache persistence
    - **Property 11: Cache Persistence Round-Trip**
    - **Validates: Requirements 7.4**

  - [x] 4.4 Write property test for Windows path compatibility
    - **Property 15: Windows Path Compatibility**
    - **Validates: Requirements 10.2**

  - [x] 4.5 Write unit tests for cache edge cases
    - Test cache with expired entries
    - Test cache with corrupted JSON files
    - Test clear_all() functionality
    - _Requirements: 7.5, 7.6_

- [x] 5. Checkpoint - Ensure core OCR components work
  - Ensure all tests pass, ask the user if questions arise.

- [x] 6. Implement content merger
  - [x] 6.1 Create ContentMerger class with merge() static method
    - Accept MediaContent and list of (image_index, text, confidence) tuples
    - Preserve original title and desc fields
    - Append section header "\n\n[图片文字内容]"
    - Label each extracted text with "图片{N}文字: "
    - Add confidence indicator for low-confidence results (< 0.6)
    - Ensure final content is never empty
    - _Requirements: 5.1, 5.2, 5.3, 5.4, 5.5, 9.5_

  - [x] 6.2 Write property test for content merging structure
    - **Property 6: Content Merging Structure**
    - **Validates: Requirements 5.1, 5.2, 5.3**

  - [x] 6.3 Write property test for title and description preservation
    - **Property 7: Title and Description Preservation**
    - **Validates: Requirements 5.4**

  - [x] 6.4 Write property test for non-empty content guarantee
    - **Property 8: Non-Empty Content Guarantee**
    - **Validates: Requirements 5.5**

  - [x] 6.5 Write property test for low-confidence marking
    - **Property 14: Low-Confidence Marking**
    - **Validates: Requirements 9.5**

  - [x] 6.6 Write unit tests for content merger edge cases
    - Test merging with no extracted text
    - Test merging with very long extracted text
    - Test merging with Unicode and emoji characters
    - _Requirements: 5.5_

- [x] 7. Implement OCR configuration management
  - [x] 7.1 Create OCRConfig dataclass with all configuration fields
    - Define fields: enabled, engine, text_threshold, max_images_per_post, ocr_timeout
    - Define cache fields: cache_enabled, cache_expiration_days, cache_dir
    - Define PaddleOCR fields: paddleocr_lang, paddleocr_use_gpu, paddleocr_use_angle_cls
    - Define Tesseract fields: tesseract_lang, tesseract_config
    - Implement from_app_config() class method to load from application config
    - _Requirements: 4.1, 4.2, 4.3, 4.4, 4.5, 4.7_

  - [x] 7.2 Add OCR configuration to app/config.py
    - Add OCR_ENABLED environment variable (default: true)
    - Add OCR_ENGINE environment variable (default: paddleocr)
    - Add OCR_TEXT_THRESHOLD environment variable (default: 20)
    - Add OCR_MAX_IMAGES environment variable (default: 3)
    - Add OCR_TIMEOUT environment variable (default: 30.0)
    - Add OCR_CACHE_ENABLED environment variable (default: true)
    - Add OCR_CACHE_EXPIRATION_DAYS environment variable (default: 30)
    - _Requirements: 4.1, 4.2, 4.3, 4.4, 4.5, 4.7_

  - [x] 7.3 Write unit test for configuration loading
    - Test OCRConfig.from_app_config() with various settings
    - _Requirements: 4.7_

- [x] 8. Implement OCR metrics tracking
  - [x] 8.1 Create OCRMetrics class with performance tracking
    - Define fields: images_processed, images_cached, images_failed, total_processing_time
    - Implement record_success() to track successful processing
    - Implement record_failure() to track failures
    - Implement get_stats() to return statistics dictionary with cache hit rate and success rate
    - Implement reset() to clear all metrics
    - _Requirements: 8.1, 8.2, 8.3, 8.4_

  - [x] 8.2 Write unit tests for metrics tracking
    - Test metrics calculation with various scenarios
    - Test cache hit rate calculation
    - Test success rate calculation
    - _Requirements: 8.1, 8.2, 8.3, 8.4_

- [x] 9. Implement OCR processor orchestration
  - [x] 9.1 Create OCRProcessor class with async processing workflow
    - Initialize with OCREngine, OCRCache, and OCRConfig
    - Implement should_process() to check if OCR should be applied
    - Implement _download_image() to fetch image from URL with error handling
    - Implement _process_single_image() with timeout protection using asyncio.wait_for()
    - Implement process_content() to orchestrate full workflow
    - Integrate OCRMetrics tracking throughout
    - _Requirements: 2.1, 2.3, 2.4, 2.5, 3.1, 3.3, 3.4, 3.5, 4.6, 6.1, 6.2, 6.3, 6.5_

  - [x] 9.2 Write property test for selective processing conditions
    - **Property 2: Selective OCR Processing Conditions**
    - **Validates: Requirements 2.1, 2.3, 2.4**

  - [x] 9.3 Write property test for image processing limit
    - **Property 3: Image Processing Limit**
    - **Validates: Requirements 2.5**

  - [x] 9.4 Write property test for content update after OCR
    - **Property 4: Content Update After OCR**
    - **Validates: Requirements 3.3**

  - [x] 9.5 Write property test for configuration-driven processing
    - **Property 5: Configuration-Driven Processing**
    - **Validates: Requirements 4.6**

  - [x] 9.6 Write property test for error isolation
    - **Property 9: Error Isolation in Multi-Image Processing**
    - **Validates: Requirements 6.2, 6.3, 6.5**

  - [x] 9.7 Write unit tests for OCR processor edge cases
    - Test timeout handling for slow OCR processing
    - Test image download failure handling
    - Test processing with empty image list
    - Test processing with desc exactly at threshold
    - _Requirements: 3.5, 6.2_

- [x] 10. Checkpoint - Ensure OCR processor works end-to-end
  - Ensure all tests pass, ask the user if questions arise.

- [x] 11. Integrate OCR with MediaCrawler service
  - [x] 11.1 Modify MediaCrawlerService to integrate OCR processing
    - Import OCR components (OCRProcessor, OCREngine, OCRCache, OCRConfig)
    - Initialize OCR components in __init__ or initialize() method
    - Add OCR processing after content extraction in search() method
    - Check text threshold for each MediaContent
    - Call OCRProcessor.process_content() for eligible content
    - Handle OCR initialization failures gracefully (log and continue without OCR)
    - Ensure Windows async event loop policy is set
    - _Requirements: 2.1, 2.2, 2.3, 2.4, 3.1, 3.2, 6.1, 10.3_

  - [x] 11.2 Write integration test for MediaCrawler with OCR
    - Test full crawl flow with OCR enabled
    - Test crawl flow with OCR disabled
    - Test crawl flow when OCR engine initialization fails
    - _Requirements: 4.6, 6.1_

- [ ] 12. Add OCR metrics to monitoring API
  - [ ] 12.1 Expose OCR metrics through monitoring service
    - Add get_ocr_metrics() endpoint to monitoring API
    - Return OCR statistics from OCRMetrics.get_stats()
    - Include metrics in periodic logging
    - _Requirements: 8.5, 8.6_

  - [ ] 12.2 Write unit test for metrics API endpoint
    - Test metrics endpoint returns correct format
    - _Requirements: 8.5_

- [ ] 13. Add property tests for multi-language support
  - [ ] 13.1 Write property test for multi-language text support
    - **Property 12: Multi-Language Text Support**
    - **Validates: Requirements 9.2, 9.3**

  - [ ] 13.2 Write property test for multi-line layout preservation
    - **Property 13: Multi-Line Layout Preservation**
    - **Validates: Requirements 9.4**

- [ ] 14. Create installation and setup documentation
  - [ ] 14.1 Write OCR setup guide for Windows
    - Document PaddleOCR installation steps for Windows 10/11
    - Document Tesseract installation as fallback option
    - Document environment variable configuration
    - Document troubleshooting common issues
    - Add example configuration for different use cases
    - _Requirements: 10.1, 10.4_

  - [ ] 14.2 Update requirements.txt with OCR dependencies
    - Add paddleocr>=2.7.0
    - Add paddlepaddle>=2.5.0 (CPU version for Windows)
    - Add pytesseract>=0.3.10 (optional fallback)
    - Add Pillow>=10.0.0 (image processing)
    - _Requirements: 1.1, 1.2, 10.1_

- [ ] 15. Final integration and testing
  - [ ] 15.1 Run full test suite and verify all tests pass
    - Run all property tests with 100+ iterations
    - Run all unit tests
    - Run integration tests
    - Verify test coverage meets goals (85% line coverage)
    - _Requirements: All_

  - [ ] 15.2 Manual testing with real 小红书 content
    - Test with image-based posts (desc < 20 chars)
    - Test with text-based posts (desc > 20 chars)
    - Test with mixed content posts
    - Verify Chinese text extraction accuracy
    - Verify cache persistence across restarts
    - Verify metrics are tracked correctly
    - _Requirements: 9.1, 9.2, 9.3_

- [ ] 16. Final checkpoint - Ensure complete system works
  - Ensure all tests pass, ask the user if questions arise.

## Notes

- All tasks are required for comprehensive implementation with full test coverage
- Each task references specific requirements for traceability
- Checkpoints ensure incremental validation at key milestones
- Property tests validate universal correctness properties with randomized inputs (minimum 100 iterations)
- Unit tests validate specific examples and edge cases
- The implementation follows a bottom-up approach: core components → orchestration → integration
- All OCR functionality is designed to degrade gracefully without breaking existing crawl functionality

# Requirements Document

## Introduction

This document specifies the requirements for enhancing the MediaCrawler service with OCR (Optical Character Recognition) capabilities. The enhancement addresses a critical limitation where text content embedded in images from 小红书 (Xiaohongshu) posts is not extracted, resulting in incomplete content indexing and reduced search effectiveness.

The OCR enhancement will enable automatic text extraction from images when textual content is minimal or absent, particularly targeting image-based posts common on 小红书 where the main content is embedded within images rather than in the `desc` field.

## Glossary

- **OCR_Engine**: The optical character recognition system that extracts text from images
- **MediaCrawler**: The existing service that crawls content from 小红书 and other media platforms
- **MediaContent**: The data structure representing crawled content including title, description, images, and metadata
- **Image_Based_Post**: A 小红书 post where the primary content is text embedded in images rather than in the desc field
- **Text_Threshold**: The minimum character count in the desc field below which OCR processing is triggered
- **OCR_Cache**: A storage mechanism that prevents re-processing of previously analyzed images
- **Extracted_Text**: Text content obtained from images through OCR processing
- **Content_Merger**: The component that intelligently combines extracted text with existing content fields

## Requirements

### Requirement 1: OCR Engine Integration

**User Story:** As a system administrator, I want to integrate OCR capabilities into the MediaCrawler service, so that text content can be extracted from images in media posts.

#### Acceptance Criteria

1. THE OCR_Engine SHALL support PaddleOCR as the primary OCR library for Chinese text recognition
2. WHERE PaddleOCR is unavailable, THE OCR_Engine SHALL support fallback options including Tesseract OCR and cloud-based OCR services
3. WHEN initializing the OCR_Engine, THE System SHALL verify the availability of the selected OCR library
4. THE OCR_Engine SHALL accept image URLs or image binary data as input
5. WHEN processing an image, THE OCR_Engine SHALL return extracted text with confidence scores
6. IF OCR processing fails, THEN THE OCR_Engine SHALL return an empty result without raising exceptions

### Requirement 2: Selective OCR Processing

**User Story:** As a system operator, I want OCR to be applied selectively based on content characteristics, so that processing resources are used efficiently and crawl performance is maintained.

#### Acceptance Criteria

1. WHEN a MediaContent has a desc field with fewer characters than Text_Threshold, THE System SHALL trigger OCR processing
2. THE System SHALL define Text_Threshold as a configurable value with a default of 20 characters
3. WHEN a MediaContent has no images, THE System SHALL skip OCR processing
4. WHEN a MediaContent has sufficient text content (desc length >= Text_Threshold), THE System SHALL skip OCR processing
5. THE System SHALL process a maximum of 3 images per MediaContent to limit processing time

### Requirement 3: Asynchronous Image Processing

**User Story:** As a system operator, I want image OCR processing to occur asynchronously, so that the main crawl flow is not blocked and system responsiveness is maintained.

#### Acceptance Criteria

1. WHEN OCR processing is triggered, THE System SHALL execute it in a separate async task
2. THE System SHALL continue crawling additional content while OCR processing is in progress
3. WHEN OCR processing completes, THE System SHALL update the MediaContent with extracted text
4. THE System SHALL implement a timeout of 30 seconds per image for OCR processing
5. IF OCR processing exceeds the timeout, THEN THE System SHALL cancel the task and continue without the extracted text

### Requirement 4: Configuration Management

**User Story:** As a system administrator, I want to configure OCR settings, so that I can enable/disable OCR and adjust processing parameters based on system requirements.

#### Acceptance Criteria

1. THE System SHALL provide a configuration option to enable or disable OCR processing
2. THE System SHALL provide configuration options for Text_Threshold value
3. THE System SHALL provide configuration options for maximum images to process per post
4. THE System SHALL provide configuration options for OCR timeout duration
5. THE System SHALL provide configuration options for selecting the OCR engine (PaddleOCR, Tesseract, Cloud)
6. WHEN OCR is disabled in configuration, THE System SHALL skip all OCR processing
7. THE System SHALL load OCR configuration from the application config file

### Requirement 5: Content Merging Strategy

**User Story:** As a content consumer, I want extracted text to be intelligently merged with existing content, so that the final content is coherent and properly structured.

#### Acceptance Criteria

1. WHEN Extracted_Text is available, THE Content_Merger SHALL append it to the existing content field
2. THE Content_Merger SHALL add a section header "[图片文字内容]" before appended extracted text
3. WHEN multiple images are processed, THE Content_Merger SHALL label each extracted text segment with its source image number
4. THE Content_Merger SHALL preserve the original title and desc fields unchanged
5. THE Content_Merger SHALL ensure the final content field is not empty even if OCR extraction fails

### Requirement 6: Error Handling and Resilience

**User Story:** As a system operator, I want OCR failures to be handled gracefully, so that crawl operations continue successfully even when OCR encounters errors.

#### Acceptance Criteria

1. IF an OCR_Engine initialization fails, THEN THE System SHALL log the error and continue crawling without OCR
2. IF image download fails during OCR processing, THEN THE System SHALL log the error and skip that image
3. IF OCR processing raises an exception, THEN THE System SHALL catch the exception and continue processing remaining images
4. WHEN OCR errors occur, THE System SHALL log detailed error information for debugging
5. THE System SHALL not propagate OCR exceptions to the main crawl flow

### Requirement 7: OCR Result Caching

**User Story:** As a system operator, I want OCR results to be cached, so that identical images are not re-processed and system resources are conserved.

#### Acceptance Criteria

1. THE OCR_Cache SHALL store extracted text indexed by image URL hash
2. WHEN processing an image, THE System SHALL check the OCR_Cache before performing OCR
3. IF cached results exist for an image, THEN THE System SHALL use the cached text instead of re-processing
4. THE OCR_Cache SHALL persist results to disk for reuse across application restarts
5. THE System SHALL provide a cache expiration mechanism with a default of 30 days
6. THE System SHALL provide an option to clear the OCR_Cache

### Requirement 8: Performance Monitoring

**User Story:** As a system administrator, I want to monitor OCR performance metrics, so that I can assess the impact on system performance and optimize settings.

#### Acceptance Criteria

1. THE System SHALL track the number of images processed by OCR
2. THE System SHALL track the average OCR processing time per image
3. THE System SHALL track the OCR success rate (successful extractions / total attempts)
4. THE System SHALL track the cache hit rate for OCR results
5. THE System SHALL expose OCR metrics through the monitoring API
6. THE System SHALL log OCR performance statistics periodically

### Requirement 9: Chinese Text Recognition Quality

**User Story:** As a content consumer, I want high-quality Chinese text recognition, so that extracted content is accurate and useful for search and indexing.

#### Acceptance Criteria

1. THE OCR_Engine SHALL achieve a minimum 90% character accuracy for clear Chinese text in images
2. THE OCR_Engine SHALL support both simplified and traditional Chinese characters
3. THE OCR_Engine SHALL handle mixed Chinese and English text in images
4. THE OCR_Engine SHALL preserve text layout information when extracting multi-line content
5. WHEN OCR confidence scores are below 60%, THE System SHALL mark the extracted text as low-confidence

### Requirement 10: Windows Platform Compatibility

**User Story:** As a Windows user, I want the OCR enhancement to work seamlessly on Windows, so that I can use the feature without platform-specific issues.

#### Acceptance Criteria

1. THE OCR_Engine SHALL install and run successfully on Windows 10 and Windows 11
2. THE System SHALL handle Windows-specific path separators correctly for cache storage
3. THE System SHALL use Windows-compatible async event loop policies
4. THE System SHALL provide clear installation instructions for OCR dependencies on Windows
5. IF platform-specific OCR libraries are unavailable on Windows, THEN THE System SHALL use cross-platform alternatives

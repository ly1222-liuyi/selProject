"""
OCR-related exception classes.

Defines the exception hierarchy for OCR operations, allowing for
granular error handling and graceful degradation.
"""


class OCRException(Exception):
    """Base exception for OCR-related errors."""
    pass


class OCREngineInitError(OCRException):
    """OCR engine failed to initialize."""
    pass


class OCRProcessingError(OCRException):
    """OCR processing failed for an image."""
    pass


class OCRTimeoutError(OCRException):
    """OCR processing exceeded timeout."""
    pass


class OCRCacheError(OCRException):
    """Cache operation failed."""
    pass

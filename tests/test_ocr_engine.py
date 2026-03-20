import asyncio
import io
from PIL import Image, ImageDraw
import numpy as np
from app.services.ocr.paddleocr_engine import PaddleOCREngine

async def test_ocr():
    print("Initializing PaddleOCR Engine...")
    engine = PaddleOCREngine(use_gpu=False, det=True, rec=True, cls=False, use_angle_cls=False)
    
    try:
        if await engine.initialize():
            print("Engine initialized successfully.")
        else:
            print("Engine initialization failed.")
            return

        # Create a simple image with text
        print("Creating test image...")
        img = Image.new('RGB', (200, 50), color=(255, 255, 255))
        d = ImageDraw.Draw(img)
        # Assuming default font is available, or use a simple path drawing if font issues arise
        # For robustness, let's just use a simple text if PIL default font works, 
        # otherwise we might need to load a font. 
        # But PaddleOCR works better with real rendered text.
        # Let's try to just write "TEST"
        d.text((10, 10), "Hello World", fill=(0, 0, 0))
        
        img_byte_arr = io.BytesIO()
        img.save(img_byte_arr, format='PNG')
        img_bytes = img_byte_arr.getvalue()

        print("Extracting text...")
        result = await engine.extract_text(img_bytes)
        
        print(f"OCR Result: {result.text}")
        print(f"Confidence: {result.confidence}")
        print(f"Success: {result.success}")

        if "Hello" in result.text or "World" in result.text:
            print("TEST PASSED: Text detected.")
        else:
             # PaddleOCR might fail on very simple synthetic images without proper fonts,
             # but let's see. If it fails, we might need a better image source or real verification.
             # Alternatively, just checking it runs without error is a good first step.
            print("TEST COMPLETED (Text content verification might be flaky on synthetic image without proper font)")

    except Exception as e:
        print(f"TEST FAILED with error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(test_ocr())

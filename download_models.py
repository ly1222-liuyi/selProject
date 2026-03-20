
import os
import requests
import tarfile
from pathlib import Path

# Define URLs and paths
MODELS = {
    "det": {
        "url": "https://paddleocr.bj.bcebos.com/PP-OCRv4/chinese/ch_PP-OCRv4_det_infer.tar",
        "path": "whl/det/ch/ch_PP-OCRv4_det_infer",
        "name": "ch_PP-OCRv4_det_infer"
    },
    "rec": {
        "url": "https://paddleocr.bj.bcebos.com/PP-OCRv4/chinese/ch_PP-OCRv4_rec_infer.tar",
        "path": "whl/rec/ch/ch_PP-OCRv4_rec_infer",
        "name": "ch_PP-OCRv4_rec_infer"
    },
    "cls": {
        "url": "https://paddleocr.bj.bcebos.com/dygraph_v2.0/ch/ch_ppocr_mobile_v2.0_cls_infer.tar",
        "path": "whl/cls/ch/ch_ppocr_mobile_v2.0_cls_infer",
        "name": "ch_ppocr_mobile_v2.0_cls_infer"
    }
}

USER_HOME = Path.home()
BASE_DIR = USER_HOME / ".paddleocr"

def download_and_extract(model_key):
    info = MODELS[model_key]
    url = info["url"]
    # PaddleOCR expects the directory to contain the model files directly, 
    # but the tar usually contains a folder.
    # We need to ensure the final path matches what PaddleOCR looks for.
    
    # Typically PaddleOCR looks in ~/.paddleocr/whl/det/ch/ch_PP-OCRv4_det_infer/inference.pdmodel
    
    target_dir = BASE_DIR / info["path"]
    
    print(f"Processing {model_key}...")
    print(f"Target: {target_dir}")
    
    # Create directory
    target_dir.mkdir(parents=True, exist_ok=True)
    
    # Download
    tar_path = target_dir / f"{info['name']}.tar"
    print(f"Downloading {url}...")
    
    try:
        response = requests.get(url, stream=True)
        response.raise_for_status()
        
        with open(tar_path, "wb") as f:
            for chunk in response.iter_content(chunk_size=8192):
                f.write(chunk)
        print("Download complete.")
        
        # Extract
        print("Extracting...")
        with tarfile.open(tar_path) as tar:
            # The tar file usually contains a top-level directory e.g., 'ch_PP-OCRv4_det_infer/'
            # We want to extract it here.
            tar.extractall(path=target_dir.parent) 
            
        # Cleanup
        os.remove(tar_path)
        print(f"Successfully installed {model_key}")
        
    except Exception as e:
        print(f"Failed to download/install {model_key}: {e}")

if __name__ == "__main__":
    print(f"Setting up PaddleOCR models in {BASE_DIR}")
    
    # Download essential models
    download_and_extract("det")
    download_and_extract("rec")
    download_and_extract("cls")
    
    print("All done.")

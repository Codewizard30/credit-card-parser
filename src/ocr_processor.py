import pytesseract
from pdf2image import convert_from_path
from PIL import Image
import os

class OCRProcessor:
    """
    Handles OCR processing for scanned PDF statements
    """
    
    def __init__(self, tesseract_path: str = None):
        if tesseract_path:
            pytesseract.pytesseract.tesseract_cmd = tesseract_path
        else:
            # Try to auto-detect common Windows paths
            common_paths = [
                r'C:\Program Files\Tesseract-OCR\tesseract.exe',
                r'C:\Program Files (x86)\Tesseract-OCR\tesseract.exe'
            ]
            for path in common_paths:
                if os.path.exists(path):
                    pytesseract.pytesseract.tesseract_cmd = path
                    break
    
    def pdf_to_text(self, pdf_path: str) -> str:
        """
        Convert PDF to text using OCR
        """
        try:
            print(f"Performing OCR on: {pdf_path}")
            
            # Convert PDF to images - FIXED: dpo to dpi
            images = convert_from_path(pdf_path, dpi=200)
            
            full_text = ""
            
            for i, image in enumerate(images):
                print(f"Processing page {i+1}/{len(images)}")
                
                # Convert to grayscale for better OCR
                if image.mode != 'L':
                    image = image.convert('L')
                
                # Perform OCR
                text = pytesseract.image_to_string(image, config='--psm 6')
                full_text += text + "\n"
            
            print(f"✓ OCR completed. Extracted {len(full_text)} characters.")
            return full_text
            
        except Exception as e:
            raise Exception(f"OCR processing failed: {str(e)}")
    
    def is_ocr_available(self) -> bool:
        """
        Check if OCR functionality is available
        """
        try:
            pytesseract.get_tesseract_version()
            return True
        except:
            return False
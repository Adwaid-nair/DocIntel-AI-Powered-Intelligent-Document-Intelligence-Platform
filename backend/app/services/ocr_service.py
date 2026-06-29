import cv2
import numpy as np
import easyocr
import pytesseract
from PIL import Image
import io

class OCRService:
    def __init__(self):
        # Initialize EasyOCR reader (this will download models if not present, ideally done on startup)
        # Using English by default
        self.reader = easyocr.Reader(['en'], gpu=False) # Set gpu=True if CUDA is available

    def preprocess_image(self, image_bytes: bytes) -> np.ndarray:
        # Convert bytes to numpy array
        nparr = np.frombuffer(image_bytes, np.uint8)
        img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        
        # Convert to grayscale
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        
        # Apply thresholding for better contrast
        # Using Otsu's thresholding
        _, thresh = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
        return thresh

    def extract_text(self, image_bytes: bytes) -> str:
        # Preprocess the image
        processed_img = self.preprocess_image(image_bytes)
        
        # Strategy 1: Try EasyOCR first
        results = self.reader.readtext(processed_img)
        
        # Calculate average confidence
        total_confidence = 0
        extracted_text = []
        
        for (bbox, text, prob) in results:
            total_confidence += prob
            extracted_text.append(text)
            
        avg_confidence = total_confidence / len(results) if results else 0
        
        # Strategy 2: If EasyOCR confidence is low or no text found, fallback to Tesseract
        if avg_confidence < 0.6 or not extracted_text:
            # Convert processed numpy array back to PIL Image for Tesseract
            pil_img = Image.fromarray(processed_img)
            tesseract_text = pytesseract.image_to_string(pil_img)
            if tesseract_text.strip():
                return tesseract_text.strip()
                
        return " ".join(extracted_text)

ocr_service = OCRService()

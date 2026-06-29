import google.generativeai as genai
from app.config import settings
from PIL import Image
import io

class VisionService:
    def __init__(self):
        if settings.GEMINI_API_KEY:
            genai.configure(api_key=settings.GEMINI_API_KEY)
            # Use the recommended model for multimodal tasks
            self.model = genai.GenerativeModel('gemini-2.0-flash')
        else:
            self.model = None

    def analyze_image(self, image_bytes: bytes, prompt: str = "Describe this image in detail.") -> str:
        if not self.model:
            return "Gemini API key not configured."
            
        try:
            img = Image.open(io.BytesIO(image_bytes))
            response = self.model.generate_content([prompt, img])
            return response.text
        except Exception as e:
            return f"Error analyzing image: {str(e)}"

    def extract_table_from_image(self, image_bytes: bytes) -> str:
        prompt = """
        Extract the table from this image. 
        Format the output as a Markdown table.
        Ensure all columns and rows are correctly aligned.
        If there is no table, simply output 'No table found'.
        """
        return self.analyze_image(image_bytes, prompt)

vision_service = VisionService()

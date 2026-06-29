import google.generativeai as genai
from app.config import settings
import json
import re
import time
import logging

logger = logging.getLogger(__name__)

class EntityExtractorService:
    def __init__(self):
        if settings.GEMINI_API_KEY:
            genai.configure(api_key=settings.GEMINI_API_KEY)
            self.model = genai.GenerativeModel('gemini-2.5-flash')
        else:
            self.model = None

    def extract_entities(self, text: str, max_retries: int = 3) -> dict:
        if not self.model:
            return {"error": "Entity extraction model not configured."}
            
        if not text.strip():
            return {}

        safe_text = text[:15000]
        
        prompt = f"""
        Extract the key entities from the following text.
        Return the result STRICTLY as a JSON object with the following structure. Do not use Markdown blocks (e.g. ```json). Just return the raw JSON object.
        {{
            "people": ["list of person names"],
            "organizations": ["list of companies, institutions"],
            "dates": ["list of dates mentioned"],
            "money": ["list of monetary amounts"],
            "locations": ["list of physical locations or addresses"]
        }}
        
        Document Text:
        {safe_text}
        """
        
        for attempt in range(max_retries):
            try:
                response = self.model.generate_content(prompt)
                # Clean up potential markdown formatting from LLM response
                json_text = response.text.strip()
                if json_text.startswith("```json"):
                    json_text = json_text[7:]
                if json_text.endswith("```"):
                    json_text = json_text[:-3]
                    
                entities = json.loads(json_text)
                return entities
            except json.JSONDecodeError:
                return {"error": "Failed to parse entities as JSON", "raw_response": response.text}
            except Exception as e:
                error_str = str(e)
                if "429" in error_str or "rate" in error_str.lower() or "quota" in error_str.lower():
                    wait_time = (attempt + 1) * 15
                    logger.warning(f"Rate limited on attempt {attempt + 1}. Waiting {wait_time}s...")
                    time.sleep(wait_time)
                else:
                    return {"error": f"Error extracting entities: {error_str}"}
        
        return {"error": "Rate limit exceeded after retries. Please try again later."}

entity_extractor = EntityExtractorService()

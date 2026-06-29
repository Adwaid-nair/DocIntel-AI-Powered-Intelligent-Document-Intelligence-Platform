import google.generativeai as genai
from app.config import settings
import json
import time
import logging

logger = logging.getLogger(__name__)

class AnomalyDetectorService:
    def __init__(self):
        if settings.GEMINI_API_KEY:
            genai.configure(api_key=settings.GEMINI_API_KEY)
            self.model = genai.GenerativeModel('gemini-2.5-flash')
        else:
            self.model = None

    def detect_anomalies(self, text: str, max_retries: int = 3) -> dict:
        if not self.model:
            return {"error": "Anomaly detection model not configured."}
            
        safe_text = text[:15000]
        
        prompt = f"""
        Analyze the following document for anomalies. 
        Anomalies include: missing standard fields (if it looks like a standard form like an invoice), contradictory statements, unusually high/low values, or suspicious clauses.
        Return the result STRICTLY as a JSON object. Do not use Markdown blocks.
        {{
            "anomalies_found": true/false,
            "anomaly_list": [
                {{
                    "type": "format/content/consistency",
                    "description": "Description of the anomaly",
                    "severity": "high/medium/low"
                }}
            ]
        }}
        
        Document Text:
        {safe_text}
        """
        
        for attempt in range(max_retries):
            try:
                response = self.model.generate_content(prompt)
                json_text = response.text.strip()
                if json_text.startswith("```json"):
                    json_text = json_text[7:]
                if json_text.endswith("```"):
                    json_text = json_text[:-3]
                    
                anomalies = json.loads(json_text)
                return anomalies
            except Exception as e:
                error_str = str(e)
                if "429" in error_str or "rate" in error_str.lower() or "quota" in error_str.lower():
                    wait_time = (attempt + 1) * 15
                    logger.warning(f"Rate limited on attempt {attempt + 1}. Waiting {wait_time}s...")
                    time.sleep(wait_time)
                else:
                    return {"error": f"Error detecting anomalies: {error_str}"}
        
        return {"error": "Rate limit exceeded after retries. Please try again later."}

anomaly_detector = AnomalyDetectorService()

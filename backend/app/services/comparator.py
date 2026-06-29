import google.generativeai as genai
from app.config import settings
import json
import numpy as np

class ComparatorService:
    def __init__(self):
        if settings.GEMINI_API_KEY:
            genai.configure(api_key=settings.GEMINI_API_KEY)
            self.model = genai.GenerativeModel('gemini-2.0-flash')
        else:
            self.model = None

    def compare_documents(self, doc1_text: str, doc2_text: str) -> dict:
        if not self.model:
            return {"error": "Comparison model not configured."}
            
        # Basic jaccard similarity for a quick numeric score on tokens
        tokens1 = set(doc1_text.lower().split())
        tokens2 = set(doc2_text.lower().split())
        
        intersection = tokens1.intersection(tokens2)
        union = tokens1.union(tokens2)
        jaccard_score = len(intersection) / len(union) if union else 0.0

        # LLM based deep structural comparison
        safe_doc1 = doc1_text[:10000]
        safe_doc2 = doc2_text[:10000]
        
        prompt = f"""
        Compare the following two documents. 
        Identify the key differences between them.
        Return the result STRICTLY as a JSON object with the following structure. Do not use Markdown blocks (e.g. ```json).
        {{
            "summary_of_differences": "A short paragraph summarizing what changed.",
            "added_info": ["List of things present in Doc 2 but missing in Doc 1"],
            "removed_info": ["List of things present in Doc 1 but missing in Doc 2"],
            "changed_info": ["List of things that were modified"]
        }}
        
        Document 1:
        {safe_doc1}
        
        Document 2:
        {safe_doc2}
        """
        
        try:
            response = self.model.generate_content(prompt)
            json_text = response.text.strip()
            if json_text.startswith("```json"):
                json_text = json_text[7:]
            if json_text.endswith("```"):
                json_text = json_text[:-3]
                
            differences = json.loads(json_text)
            
            return {
                "similarity_score": round(jaccard_score, 2),
                "differences": differences,
                "summary": differences.get("summary_of_differences", "")
            }
        except Exception as e:
            return {"error": f"Error comparing documents: {str(e)}"}

comparator_service = ComparatorService()

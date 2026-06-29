from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from app.config import settings
import logging
import time

logger = logging.getLogger(__name__)

class SummarizerService:
    def __init__(self):
        try:
            if settings.GEMINI_API_KEY:
                self.model = ChatGoogleGenerativeAI(
                    model="gemini-2.5-flash",
                    google_api_key=settings.GEMINI_API_KEY,
                    temperature=0.2
                )
                logger.info("Initialized Summarizer with Gemini 2.5 Flash")
            else:
                self.model = None
                logger.warning("GEMINI_API_KEY not set. Summarizer disabled.")
        except Exception as e:
            logger.error(f"Failed to initialize Gemini for Summarizer: {e}")
            self.model = None

    def summarize_text(self, text: str, max_retries: int = 3) -> str:
        if not self.model:
            return "Summarization model not configured."
            
        if not text.strip():
            return "No text available to summarize."

        # Truncate text if it's exceptionally long (e.g., > 30000 chars) to prevent context limit errors
        safe_text = text[:30000] 
        
        prompt_template = """
        Please provide a comprehensive summary of the following document.
        Structure the summary as follows:
        1. A brief 2-3 sentence overview.
        2. Key Points (bullet list).
        
        Document Text:
        {text}
        """
        
        prompt = ChatPromptTemplate.from_template(prompt_template)
        chain = prompt | self.model | StrOutputParser()
        
        for attempt in range(max_retries):
            try:
                return chain.invoke({"text": safe_text})
            except Exception as e:
                error_str = str(e)
                if "429" in error_str or "rate" in error_str.lower() or "quota" in error_str.lower():
                    wait_time = (attempt + 1) * 15  # 15s, 30s, 45s
                    logger.warning(f"Rate limited on attempt {attempt + 1}. Waiting {wait_time}s...")
                    time.sleep(wait_time)
                else:
                    return f"Error generating summary: {error_str}"
        
        return "Error generating summary: Rate limit exceeded after retries. Please try again later."

summarizer_service = SummarizerService()

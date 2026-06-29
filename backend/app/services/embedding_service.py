from langchain_google_genai import GoogleGenerativeAIEmbeddings
from app.config import settings
import logging

logger = logging.getLogger(__name__)

class EmbeddingService:
    def __init__(self):
        if settings.GEMINI_API_KEY:
            self.embeddings = GoogleGenerativeAIEmbeddings(
                model="models/gemini-embedding-001",
                google_api_key=settings.GEMINI_API_KEY
            )
        else:
            logger.warning("GEMINI_API_KEY not configured. Embeddings will fail.")
            self.embeddings = None

    def get_embeddings_model(self):
        return self.embeddings

embedding_service = EmbeddingService()

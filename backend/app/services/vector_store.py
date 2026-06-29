from langchain_community.vectorstores import Chroma
from app.config import settings
from app.services.embedding_service import embedding_service
from typing import List
from langchain.schema import Document

class VectorStoreService:
    def __init__(self):
        self.embeddings = embedding_service.get_embeddings_model()
        self.persist_directory = settings.CHROMA_PERSIST_DIR
        
        # We use a single global collection for Chroma, filtering by user_id
        if self.embeddings:
            self.vector_store = Chroma(
                collection_name="docintel_collection",
                embedding_function=self.embeddings,
                persist_directory=self.persist_directory
            )
        else:
            self.vector_store = None

    def add_documents(self, documents: List[Document], user_id: str, document_id: str):
        if self.vector_store is None:
            raise ValueError("Vector store not initialized")
            
        # Ensure all documents have user_id and document_id in metadata
        for doc in documents:
            doc.metadata["user_id"] = str(user_id)
            doc.metadata["document_id"] = str(document_id)
            
        self.vector_store.add_documents(documents)
        # In recent Chroma versions, persistence is automatic.
        # But we can call persist if it's available and needed.
        if hasattr(self.vector_store, 'persist'):
            self.vector_store.persist()

    def delete_document_vectors(self, document_id: str):
        if self.vector_store is None:
            return
            
        # Delete by document_id in metadata
        # Chroma supports deletion by metadata filter in its native client
        collection = self.vector_store._collection
        collection.delete(where={"document_id": str(document_id)})

    def get_retriever(self, user_id: str, document_id: str = None):
        if self.vector_store is None:
            raise ValueError("Vector store not initialized")
            
        filter_dict = {"user_id": str(user_id)}
        if document_id:
            # We want both conditions to be true
            filter_dict = {
                "$and": [
                    {"user_id": str(user_id)},
                    {"document_id": str(document_id)}
                ]
            }
            
        return self.vector_store.as_retriever(
            search_type="similarity",
            search_kwargs={
                "k": 5,
                "filter": filter_dict
            }
        )

vector_store_service = VectorStoreService()

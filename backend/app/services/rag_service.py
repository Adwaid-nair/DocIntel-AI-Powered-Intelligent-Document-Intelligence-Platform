from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain.schema import Document
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import RunnablePassthrough
from app.config import settings
from app.services.vector_store import vector_store_service
from typing import List, Dict, Any

class RAGService:
    def __init__(self):
        if settings.GEMINI_API_KEY:
            self.llm = ChatGoogleGenerativeAI(
                model="gemini-2.5-flash",
                google_api_key=settings.GEMINI_API_KEY,
                temperature=0.2
            )
        else:
            self.llm = None
            
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=1000,
            chunk_overlap=200,
            separators=["\n\n", "\n", ".", " ", ""]
        )

    def process_and_store(self, text: str, user_id: str, document_id: str):
        """Splits text and stores it into the vector database."""
        # Create a basic Document
        docs = [Document(page_content=text)]
        
        # Split documents
        split_docs = self.text_splitter.split_documents(docs)
        
        # Store them in vector db
        vector_store_service.add_documents(split_docs, user_id, document_id)

    def query(self, question: str, user_id: str, document_id: str = None) -> Dict[str, Any]:
        """Queries the vector database using RAG, strictly isolated to the user."""
        if not self.llm:
            return {"answer": "LLM not configured.", "sources": []}
            
        retriever = vector_store_service.get_retriever(user_id=user_id, document_id=document_id)
        
        # Retrieve context manually to return sources
        retrieved_docs = retriever.invoke(question)
        context = "\n\n".join([doc.page_content for doc in retrieved_docs])
        
        prompt_template = """
        You are an intelligent document assistant. Use the following pieces of retrieved context to answer the question. 
        If you don't know the answer based on the context, just say that you don't know. 
        Keep the answer concise but thorough.

        Context:
        {context}

        Question: {question}

        Answer:
        """
        prompt = ChatPromptTemplate.from_template(prompt_template)
        
        chain = (
            {"context": lambda x: context, "question": RunnablePassthrough()}
            | prompt
            | self.llm
            | StrOutputParser()
        )
        
        answer = chain.invoke(question)
        
        # Format sources
        sources = [{"content": doc.page_content, "metadata": doc.metadata} for doc in retrieved_docs]
        
        return {
            "answer": answer,
            "sources": sources
        }

rag_service = RAGService()

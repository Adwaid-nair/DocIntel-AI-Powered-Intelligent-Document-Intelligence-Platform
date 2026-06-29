import pdfplumber
import io
import json
from app.services.storage_service import storage_service
from app.services.ocr_service import ocr_service
from app.services.vision_service import vision_service
from pdf2image import convert_from_bytes

class DocumentProcessor:
    async def process_document(self, storage_path: str, file_type: str) -> dict:
        """
        Orchestrates the extraction of text and metadata from a document.
        Returns a dictionary with 'extracted_text', 'tables', and 'metadata'.
        """
        # 1. Download file from storage
        file_bytes = await storage_service.download_file(storage_path)
        
        extracted_text = ""
        tables_data = []
        metadata = {"pages": 0, "type": file_type}
        
        if file_type == "application/pdf":
            # Process PDF
            try:
                with pdfplumber.open(io.BytesIO(file_bytes)) as pdf:
                    metadata["pages"] = len(pdf.pages)
                    for page in pdf.pages:
                        # Extract text
                        text = page.extract_text()
                        if text:
                            extracted_text += text + "\n\n"
                        
                        # Extract tables (native)
                        tables = page.extract_tables()
                        for table in tables:
                            # Convert table lists to markdown or JSON string
                            # Here we just keep the raw list of lists
                            tables_data.append(table)
                
                # If native extraction yielded very little text, it might be a scanned PDF
                if len(extracted_text.strip()) < 50:
                    extracted_text = self._process_scanned_pdf(file_bytes)
            except Exception as e:
                # Fallback to OCR if pdfplumber fails
                extracted_text = self._process_scanned_pdf(file_bytes)

        elif file_type.startswith("image/"):
            # Process Image
            extracted_text = ocr_service.extract_text(file_bytes)
            # Optionally use Vision API for tables if it's an image of a document
            table_markdown = vision_service.extract_table_from_image(file_bytes)
            if table_markdown and "No table found" not in table_markdown:
                metadata["vision_tables"] = table_markdown
                
        else:
            # Handle other types like DOCX here in the future
            extracted_text = "Unsupported file type for direct extraction."
            
        return {
            "extracted_text": extracted_text.strip(),
            "tables": tables_data,
            "metadata": metadata
        }

    def _process_scanned_pdf(self, pdf_bytes: bytes) -> str:
        """Convert PDF pages to images and run OCR."""
        text = ""
        try:
            # Convert PDF to images (300 DPI for good OCR quality)
            images = convert_from_bytes(pdf_bytes, dpi=300)
            for img in images:
                # Convert PIL image to bytes
                img_byte_arr = io.BytesIO()
                img.save(img_byte_arr, format='PNG')
                img_bytes = img_byte_arr.getvalue()
                
                # Run OCR
                page_text = ocr_service.extract_text(img_bytes)
                text += page_text + "\n\n"
        except Exception as e:
            text += f"[Error processing scanned PDF: {str(e)}]"
        return text

document_processor = DocumentProcessor()

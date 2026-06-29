import json
from io import BytesIO
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet

class ReportGeneratorService:
    
    def generate_json_report(self, document_data: dict) -> str:
        return json.dumps(document_data, indent=4)
        
    def generate_markdown_report(self, document_data: dict) -> str:
        md = f"# Document Analysis Report\n\n"
        md += f"**Filename:** {document_data.get('filename', 'Unknown')}\n"
        md += f"**Status:** {document_data.get('status', 'Unknown')}\n\n"
        
        if document_data.get('summary'):
            md += f"## Summary\n{document_data['summary']}\n\n"
            
        if document_data.get('entities'):
            md += f"## Entities Extracted\n```json\n{json.dumps(document_data['entities'], indent=2)}\n```\n\n"
            
        if document_data.get('anomalies'):
            md += f"## Anomalies Detected\n```json\n{json.dumps(document_data['anomalies'], indent=2)}\n```\n\n"
            
        return md

    def generate_pdf_report(self, document_data: dict) -> bytes:
        buffer = BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=letter)
        styles = getSampleStyleSheet()
        Story = []
        
        Story.append(Paragraph(f"Document Analysis Report: {document_data.get('filename', 'Unknown')}", styles['Title']))
        Story.append(Spacer(1, 12))
        
        Story.append(Paragraph(f"Status: {document_data.get('status', 'Unknown')}", styles['Normal']))
        Story.append(Spacer(1, 12))
        
        if document_data.get('summary'):
            Story.append(Paragraph("Summary", styles['Heading2']))
            # Replace newlines with <br/> for ReportLab
            summary_text = str(document_data['summary']).replace('\n', '<br/>')
            Story.append(Paragraph(summary_text, styles['Normal']))
            Story.append(Spacer(1, 12))
            
        if document_data.get('entities'):
            Story.append(Paragraph("Entities Extracted", styles['Heading2']))
            entities_text = json.dumps(document_data['entities'], indent=2).replace('\n', '<br/>').replace(' ', '&nbsp;')
            Story.append(Paragraph(entities_text, styles['Code']))
            Story.append(Spacer(1, 12))

        doc.build(Story)
        pdf_bytes = buffer.getvalue()
        buffer.close()
        
        return pdf_bytes

report_generator = ReportGeneratorService()

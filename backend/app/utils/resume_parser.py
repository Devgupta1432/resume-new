"""Resume parsing utilities."""
import io
from typing import Optional
from PyPDF2 import PdfReader
from app.models import ResumeData
from uuid import uuid4


class ResumeParser:
    """Parse resume files (PDF, text, DOCX)."""
    
    @staticmethod
    def extract_text_from_pdf(file_content: bytes) -> str:
        """Extract text from PDF file."""
        try:
            pdf_file = io.BytesIO(file_content)
            reader = PdfReader(pdf_file)
            text = ""
            for page in reader.pages:
                text += page.extract_text() + "\n"
            return text
        except Exception as e:
            raise ValueError(f"Failed to parse PDF: {str(e)}")
    
    @staticmethod
    def extract_text_from_txt(file_content: bytes) -> str:
        """Extract text from text file."""
        try:
            return file_content.decode('utf-8')
        except Exception as e:
            raise ValueError(f"Failed to parse text file: {str(e)}")
    
    @classmethod
    def parse_resume(cls, file_content: bytes, filename: str) -> ResumeData:
        """
        Parse resume from file content.
        
        Args:
            file_content: Binary content of the file
            filename: Name of the file
            
        Returns:
            Parsed ResumeData
        """
        # Extract text based on file type
        if filename.lower().endswith('.pdf'):
            raw_text = cls.extract_text_from_pdf(file_content)
        elif filename.lower().endswith('.txt'):
            raw_text = cls.extract_text_from_txt(file_content)
        else:
            raise ValueError(f"Unsupported file format: {filename}")
        
        # Create resume data with extracted text
        resume = ResumeData(
            id=str(uuid4()),
            name="Candidate",  # Will be extracted by LLM later
            raw_text=raw_text,
        )
        
        return resume
    
    @staticmethod
    def extract_structured_data(raw_text: str) -> dict:
        """
        Extract structured data from raw resume text.
        This would typically be done by the Resume Parsing Agent using LLM.
        
        Args:
            raw_text: Raw text from resume
            
        Returns:
            Dictionary with extracted fields
        """
        return {
            "raw_text": raw_text,
            "extraction_status": "pending",
        }

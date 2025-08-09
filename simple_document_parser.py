#!/usr/bin/env python3
"""
Simplified Document Parser for Meeting Assistant
Extracts text from uploaded files and provides context.
"""

import PyPDF2
import pdfplumber
import docx
from pathlib import Path
from typing import Optional
import logging

logger = logging.getLogger(__name__)

class SimpleDocumentParser:
    """Simple document parser for extracting text from files."""
    
    def parse_file(self, file_path: str) -> Optional[str]:
        """Parse a file and extract text content."""
        try:
            path = Path(file_path)
            extension = path.suffix.lower()
            
            if extension == '.pdf':
                return self._parse_pdf(file_path)
            elif extension == '.docx':
                return self._parse_docx(file_path)
            elif extension == '.txt':
                return self._parse_txt(file_path)
            else:
                logger.warning(f"Unsupported file type: {extension}")
                return None
                
        except Exception as e:
            logger.error(f"Error parsing file {file_path}: {e}")
            return None
    
    def _parse_pdf(self, file_path: str) -> str:
        """Extract text from PDF file."""
        text = ""
        
        # Try pdfplumber first (better for complex layouts)
        try:
            with pdfplumber.open(file_path) as pdf:
                for page in pdf.pages:
                    page_text = page.extract_text()
                    if page_text:
                        text += page_text + "\n"
        except:
            # Fallback to PyPDF2
            try:
                with open(file_path, 'rb') as file:
                    pdf_reader = PyPDF2.PdfReader(file)
                    for page in pdf_reader.pages:
                        text += page.extract_text() + "\n"
            except Exception as e:
                logger.error(f"Error parsing PDF: {e}")
        
        return text.strip()
    
    def _parse_docx(self, file_path: str) -> str:
        """Extract text from DOCX file."""
        try:
            doc = docx.Document(file_path)
            text = ""
            for paragraph in doc.paragraphs:
                text += paragraph.text + "\n"
            return text.strip()
        except Exception as e:
            logger.error(f"Error parsing DOCX: {e}")
            return ""
    
    def _parse_txt(self, file_path: str) -> str:
        """Read text file."""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                return f.read().strip()
        except Exception as e:
            logger.error(f"Error reading text file: {e}")
            return ""

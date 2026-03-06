import os
import pdfplumber
import docx

def extract_text(file_path: str) -> str:
    """
    Extract text content from a given file based on its extension.
    Supports .pdf, .docx, and .txt formats.
    """
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"File not found: {file_path}")
        
    ext = os.path.splitext(file_path)[1].lower()
    text = ""
    
    try:
        if ext == '.pdf':
            with pdfplumber.open(file_path) as pdf:
                text = " ".join(
                    page.extract_text() or "" for page in pdf.pages
                )
        elif ext == '.docx':
            doc = docx.Document(file_path)
            text = " ".join(
                para.text for para in doc.paragraphs
            )
        elif ext == '.txt':
            with open(file_path, 'r', encoding='utf-8') as f:
                text = f.read()
        else:
            raise ValueError(f"Unsupported file extension: {ext}")
            
        # Clean text by removing extra spaces and newlines
        cleaned_text = " ".join(text.split())
        return cleaned_text
        
    except Exception as e:
        raise RuntimeError(f"Error extracting text from {file_path}: {str(e)}")

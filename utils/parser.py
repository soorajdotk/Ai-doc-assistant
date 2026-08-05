import os
import fitz  # PyMuPDF

def parse_pdf(file_path: str) -> list[dict]:
    """Parses a PDF document page by page and returns a list of page dictionaries."""
    documents = []
    file_name = os.path.basename(file_path)
    
    doc = fitz.open(file_path)
    try:
        for page_num, page in enumerate(doc, start=1):
            text = page.get_text()
            documents.append({
                "source": file_name,
                "page": page_num,
                "text": text
            })
    finally:
        doc.close()
        
    return documents

def parse_text_file(file_path: str) -> list[dict]:
    """Parses a TXT or MD document as a single page."""
    file_name = os.path.basename(file_path)
    
    with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
        text = f.read()
        
    return [{
        "source": file_name,
        "page": 1,
        "text": text
    }]

def parse_document(file_path: str) -> list[dict]:
    """Routes the file to the appropriate parser based on its extension."""
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"File not found: {file_path}")
        
    ext = os.path.splitext(file_path)[1].lower()
    
    if ext == ".pdf":
        return parse_pdf(file_path)
    elif ext in [".txt", ".md"]:
        return parse_text_file(file_path)
    else:
        raise ValueError(f"Unsupported file extension: {ext}")

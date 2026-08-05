try:
    from langchain_text_splitters import RecursiveCharacterTextSplitter
except ImportError:
    from langchain.text_splitter import RecursiveCharacterTextSplitter

def chunk_documents(parsed_documents: list[dict], chunk_size: int = 700, chunk_overlap: int = 100) -> list[dict]:
    """Chunks the parsed documents' text using RecursiveCharacterTextSplitter, preserving metadata."""
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap
    )
    
    chunked_docs = []
    for doc in parsed_documents:
        text_content = doc.get("text", "")
        if not text_content.strip():
            continue
            
        chunks = splitter.split_text(text_content)
        for chunk in chunks:
            if chunk.strip():
                chunked_docs.append({
                    "source": doc["source"],
                    "page": doc["page"],
                    "text": chunk
                })
                
    return chunked_docs

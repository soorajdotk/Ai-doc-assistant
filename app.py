import streamlit as st
import os
from utils.parser import parse_document
from utils.chunker import chunk_documents
from utils.vector_store import VectorStore
from utils.rag import generate_answer

# Set page config for a premium layout
st.set_page_config(
    page_title="AI Document Assistant",
    page_icon="📄",
    layout="wide",
    initial_sidebar_state="expanded"
)

# App branding and styles
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@300;400;500;600;700&display=swap');
    
    /* Global styling */
    html, body, [class*="css"], .stApp {
        font-family: 'Plus Jakarta Sans', sans-serif;
    }
    
    /* Header Gradient & Modern Styling */
    .title-container {
        padding: 1.5rem 0 0.5rem 0;
        background: linear-gradient(135deg, #4f46e5 0%, #7c3aed 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 0.5rem;
    }
    
    .title-text {
        font-size: 2.75rem;
        font-weight: 800;
        letter-spacing: -0.025em;
        margin: 0;
    }
    
    .subtitle-text {
        font-size: 1.1rem;
        color: #6b7280;
        font-weight: 400;
        margin-top: 0.25rem;
        margin-bottom: 2rem;
    }
    
    /* Card Container */
    .file-card {
        background-color: var(--secondary-background-color);
        border: 1px solid rgba(128, 128, 128, 0.15);
        border-radius: 16px;
        padding: 1rem 1.5rem;
        margin-bottom: 0.75rem;
        display: flex;
        align-items: center;
        justify-content: space-between;
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.05), 0 2px 4px -1px rgba(0, 0, 0, 0.03);
        transition: all 0.2s cubic-bezier(0.4, 0, 0.2, 1);
    }
    
    .file-card:hover {
        transform: translateY(-2px);
        box-shadow: 0 10px 15px -3px rgba(0, 0, 0, 0.1);
        border-color: #6366f1;
    }
    
    /* File Name & Icon Info */
    .file-info {
        display: flex;
        align-items: center;
        gap: 1rem;
    }
    
    .file-icon {
        font-size: 1.5rem;
        background: rgba(99, 102, 241, 0.1);
        padding: 0.5rem;
        border-radius: 12px;
        color: #6366f1;
        display: flex;
        align-items: center;
        justify-content: center;
        width: 42px;
        height: 42px;
    }
    
    .file-name-text {
        font-weight: 600;
        font-size: 1.05rem;
        color: var(--text-color);
    }
    
    .file-meta {
        font-size: 0.8rem;
        color: #9ca3af;
        margin-top: 0.15rem;
    }
    
    /* Badge styling */
    .ready-badge {
        background: linear-gradient(135deg, #10b981 0%, #059669 100%);
        color: white;
        padding: 0.35rem 0.85rem;
        border-radius: 9999px;
        font-size: 0.85rem;
        font-weight: 700;
        display: flex;
        align-items: center;
        gap: 0.25rem;
        box-shadow: 0 4px 10px rgba(16, 185, 129, 0.2);
    }
    
    /* Section Headings */
    .section-title {
        font-size: 1.35rem;
        font-weight: 700;
        margin-top: 2rem;
        margin-bottom: 1rem;
        color: var(--text-color);
        border-bottom: 2px solid rgba(128, 128, 128, 0.15);
        padding-bottom: 0.5rem;
    }

    /* Result Card Styling */
    .result-card {
        background-color: var(--secondary-background-color);
        border: 1px solid rgba(128, 128, 128, 0.15);
        border-radius: 12px;
        padding: 1.25rem;
        margin-bottom: 1rem;
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.05);
        transition: transform 0.2s, border-color 0.2s;
    }
    .result-card:hover {
        transform: translateY(-2px);
        border-color: #6366f1;
        box-shadow: 0 6px 12px rgba(0,0,0,0.1);
    }
    .result-header {
        display: flex;
        justify-content: space-between;
        align-items: center;
        border-bottom: 1px solid rgba(128, 128, 128, 0.15);
        padding-bottom: 0.5rem;
        margin-bottom: 0.75rem;
    }
    .result-source {
        font-weight: 700;
        color: #6366f1;
        font-size: 0.95rem;
        display: flex;
        align-items: center;
        gap: 0.5rem;
    }
    .score-badge {
        background-color: rgba(99, 102, 241, 0.1);
        color: #6366f1;
        padding: 0.2rem 0.6rem;
        border-radius: 6px;
        font-size: 0.8rem;
        font-weight: 700;
    }
    .result-text {
        font-size: 0.95rem;
        color: var(--text-color);
        line-height: 1.6;
        white-space: pre-wrap;
    }
</style>
""", unsafe_allow_html=True)

# Main header container
st.markdown("""
<div class='title-container'>
    <h1 class='title-text'>AI Document Assistant</h1>
</div>
""", unsafe_allow_html=True)

st.markdown("<p class='subtitle-text'>Upload your contract documents, guides, or markdown files to get instant answers and insights.</p>", unsafe_allow_html=True)

# Navigation / Info & API Key input in Sidebar
st.sidebar.markdown("## Navigation")
st.sidebar.info("Upload documents here to begin. Once uploaded, the documents are processed for analysis.")

st.sidebar.markdown("## API Configuration")
api_key = st.sidebar.text_input(
    "Gemini API Key:",
    type="password",
    value=os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY") or "",
    help="Enter your Gemini API key. Prefilled from environment/.env if available."
)

# File upload section
st.markdown("<h2 class='section-title'>Upload Documents</h2>", unsafe_allow_html=True)

uploaded_files = st.file_uploader(
    "Choose PDF, TXT, or Markdown documents to upload",
    type=["pdf", "txt", "md"],
    accept_multiple_files=True,
    label_visibility="collapsed"
)

# Upload directory setup
UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

def save_uploaded_file(uploaded_file):
    file_path = os.path.join(UPLOAD_DIR, uploaded_file.name)
    with open(file_path, "wb") as f:
        f.write(uploaded_file.getbuffer())
    return file_path

# Track indexed files and session-state vector store
if "indexed_files" not in st.session_state:
    st.session_state.indexed_files = []
if "vector_store" not in st.session_state:
    st.session_state.vector_store = None

# Scan the uploads folder for pre-existing files to enable instant start
existing_files = []
if os.path.exists(UPLOAD_DIR):
    existing_files = [f for f in os.listdir(UPLOAD_DIR) if os.path.isfile(os.path.join(UPLOAD_DIR, f)) and os.path.splitext(f)[1].lower() in [".pdf", ".txt", ".md"]]

# Determine active files list
files_to_process = []
file_sources = []

if uploaded_files:
    for uploaded_file in uploaded_files:
        file_path = save_uploaded_file(uploaded_file)
        files_to_process.append(file_path)
        file_sources.append(uploaded_file.name)
elif existing_files:
    for filename in existing_files:
        files_to_process.append(os.path.join(UPLOAD_DIR, filename))
        file_sources.append(filename)

# Re-index if the active set of files changed
if files_to_process and (st.session_state.indexed_files != file_sources):
    with st.spinner("Processing and indexing documents..."):
        all_chunks = []
        for file_path in files_to_process:
            parsed_docs = parse_document(file_path)
            chunks = chunk_documents(parsed_docs)
            all_chunks.extend(chunks)
            
        vs = VectorStore()
        vs.add_documents(all_chunks)
        st.session_state.vector_store = vs
        st.session_state.indexed_files = file_sources
elif not files_to_process:
    st.session_state.vector_store = None
    st.session_state.indexed_files = []

# Display files and status
if files_to_process:
    st.markdown("<h2 class='section-title'>Uploaded Documents</h2>", unsafe_allow_html=True)
    
    for file_path in files_to_process:
        filename = os.path.basename(file_path)
        size_bytes = os.path.getsize(file_path)
        if size_bytes < 1024 * 1024:
            size_str = f"{size_bytes / 1024:.1f} KB"
        else:
            size_str = f"{size_bytes / (1024 * 1024):.1f} MB"
            
        # Determine file type icon
        ext = os.path.splitext(filename)[1].lower()
        if ext == ".pdf":
            icon = "📕"
        elif ext == ".md":
            icon = "📘"
        else:
            icon = "📝"
            
        # Styled Card HTML for visual confirmation of "✓ Ready"
        st.markdown(f"""
        <div class="file-card">
            <div class="file-info">
                <div class="file-icon">{icon}</div>
                <div>
                    <div class="file-name-text">{filename}</div>
                    <div class="file-meta">{size_str} • Ready to query</div>
                </div>
            </div>
            <div class="ready-badge">
                <span>✓ Ready</span>
            </div>
        </div>
        """, unsafe_allow_html=True)

# Question / Query Section
if st.session_state.vector_store is not None:
    st.markdown("<h2 class='section-title'>Ask a Question</h2>", unsafe_allow_html=True)
    
    query = st.text_input(
        "Enter your question:",
        placeholder="e.g., What is the refund period?",
        label_visibility="collapsed"
    )
    
    if query:
        with st.spinner("Searching matching document chunks..."):
            results = st.session_state.vector_store.similarity_search(query, k=5)
            
        if results:
            # Generate answer using LLM
            with st.spinner("Generating answer from LLM..."):
                answer = generate_answer(query, results, api_key=api_key)
                
            # Styled Answer UI
            st.markdown("<h2 class='section-title'>AI Answer</h2>", unsafe_allow_html=True)
            st.markdown(f"""
            <div style="background-color: var(--secondary-background-color); border-left: 5px solid #6366f1; border-radius: 8px; padding: 1.5rem; margin-bottom: 2rem; box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.05);">
                <div style="font-size: 1.05rem; line-height: 1.6; color: var(--text-color);">{answer}</div>
            </div>
            """, unsafe_allow_html=True)
            
            # Display matching chunks below
            st.markdown("<h3 style='margin-top: 1.5rem; margin-bottom: 1rem; font-size: 1.15rem; font-weight: 700;'>Matching Sources Used</h3>", unsafe_allow_html=True)
            for idx, res in enumerate(results, 1):
                # Determine file type icon
                ext = os.path.splitext(res["source"])[1].lower()
                if ext == ".pdf":
                    doc_icon = "📕"
                elif ext == ".md":
                    doc_icon = "📘"
                else:
                    doc_icon = "📝"
                    
                st.markdown(f"""
                <div class="result-card">
                    <div class="result-header">
                        <span class="result-source">{doc_icon} {res['source']} (Page {res['page']})</span>
                        <span class="score-badge">Rank #{idx}</span>
                    </div>
                    <div class="result-text">{res['text']}</div>
                </div>
                """, unsafe_allow_html=True)
        else:
            st.warning("No matching document chunks found.")

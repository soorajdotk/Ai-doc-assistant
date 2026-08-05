import streamlit as st
import os
from utils.parser import parse_document
from utils.chunker import chunk_documents
from utils.vector_store import VectorStore
from utils.rag import generate_answer, rewrite_question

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

# Track chat history memory in session state
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

if st.session_state.chat_history:
    if st.sidebar.button("🧹 Clear Chat History"):
        st.session_state.chat_history = []
        st.sidebar.success("Chat history cleared!")
        st.rerun()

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
        failed_files = []
        for file_path in files_to_process:
            try:
                # Check for empty files
                if not os.path.exists(file_path) or os.path.getsize(file_path) == 0:
                    raise ValueError("File is empty (0 bytes) or does not exist.")
                parsed_docs = parse_document(file_path)
                chunks = chunk_documents(parsed_docs)
                all_chunks.extend(chunks)
            except Exception as e:
                failed_files.append((os.path.basename(file_path), str(e)))
                # Purge invalid file from directory to avoid endless retries
                if os.path.exists(file_path):
                    try:
                        os.remove(file_path)
                    except:
                        pass

        # Print detailed warning cards for any ingestion errors
        for name, err in failed_files:
            st.error(f"⚠️ Error processing '{name}': {err}. Please ensure it is a valid format and try again.")

        if all_chunks:
            vs = VectorStore()
            vs.add_documents(all_chunks)
            st.session_state.vector_store = vs
            # Keep only the successfully indexed files in state
            success_names = [os.path.basename(f) for f in files_to_process if os.path.basename(f) not in [fn for fn, _ in failed_files]]
            st.session_state.indexed_files = success_names
        else:
            st.session_state.vector_store = None
            st.session_state.indexed_files = []
elif not files_to_process:
    st.session_state.vector_store = None
    st.session_state.indexed_files = []


# Display files and status with delete buttons to remove them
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
        icon = "📕" if ext == ".pdf" else ("📘" if ext == ".md" else "📝")
            
        col1, col2 = st.columns([5, 1])
        with col1:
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
        with col2:
            st.markdown("<div style='height: 10px;'></div>", unsafe_allow_html=True)
            if st.button("🗑️ Remove", key=f"del_{filename}"):
                if os.path.exists(file_path):
                    os.remove(file_path)
                if filename in st.session_state.indexed_files:
                    st.session_state.indexed_files.remove(filename)
                st.rerun()

# Question / Query Section
if st.session_state.vector_store is not None:
    st.markdown("<h2 class='section-title'>Ask a Question</h2>", unsafe_allow_html=True)
    
    # Document Filter & Search Row
    cols_search = st.columns([2, 5])
    with cols_search[0]:
        sources = ["All Documents"] + list(set(chunk["source"] for chunk in st.session_state.vector_store.metadata))
        selected_source = st.selectbox("Search Filter:", sources)
        if selected_source == "All Documents":
            selected_source = None
            
    with cols_search[1]:
        query = st.text_input(
            "Enter your question:",
            placeholder="e.g., What is the refund period?",
            key="user_query_input"
        )
    
    if query:
        if len(query.strip()) < 3:
            st.warning("⚠️ Please ask a complete, meaningful question (at least 3 characters).")
        else:
            # 1. Conversation rewrite for follow-up questions using memory

        with st.spinner("Analyzing conversation history..."):
            rewritten_query = rewrite_question(query, st.session_state.chat_history, api_key=api_key)
            
        # 2. Similarity search with optional source filter
        with st.spinner("Searching matching document chunks..."):
            results = st.session_state.vector_store.similarity_search(rewritten_query, k=5, source_filter=selected_source)
            
        if results:
            # 3. Generate answer using LLM
            with st.spinner("Generating answer from LLM..."):
                answer, confidence = generate_answer(rewritten_query, results, api_key=api_key)
                
            # 4. Save to chat history memory
            # Avoid appending duplicates if user submits same query
            if not st.session_state.chat_history or st.session_state.chat_history[-1][0] != query:
                st.session_state.chat_history.append((query, answer))
                
            # Styled Answer UI
            st.markdown("<h2 class='section-title'>AI Answer</h2>", unsafe_allow_html=True)
            
            # Confidence Indicator rendering
            conf_color = "#10b981" if confidence == "High" else ("#f59e0b" if confidence == "Medium" else "#ef4444")
            
            st.markdown(f"""
            <div style="background-color: var(--secondary-background-color); border-left: 5px solid #6366f1; border-radius: 8px; padding: 1.5rem; margin-bottom: 2rem; box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.05);">
                <div style="display: flex; align-items: center; gap: 0.5rem; margin-bottom: 0.75rem;">
                    <span style="font-weight: 700; font-size: 0.85rem; text-transform: uppercase; color: #9ca3af;">Confidence:</span>
                    <span style="background-color: {conf_color}22; color: {conf_color}; padding: 0.15rem 0.6rem; border-radius: 4px; font-size: 0.8rem; font-weight: 700;">{confidence}</span>
                </div>
                <div style="font-size: 1.05rem; line-height: 1.6; color: var(--text-color); font-weight: 500; white-space: pre-wrap;">{answer}</div>
            </div>
            """, unsafe_allow_html=True)
            
            # Display matching chunks for source attribution
            st.markdown("<h3 style='margin-top: 1.5rem; margin-bottom: 1rem; font-size: 1.15rem; font-weight: 700;'>Source Attribution</h3>", unsafe_allow_html=True)
            for idx, res in enumerate(results, 1):
                ext = os.path.splitext(res["source"])[1].lower()
                doc_icon = "📕" if ext == ".pdf" else ("📘" if ext == ".md" else "📝")
                
                st.markdown(f"""
                <div class="result-card">
                    <div class="result-header">
                        <span class="result-source">{doc_icon} {res['source']} (Page {res['page']})</span>
                        <span class="score-badge">Chunk Reference #{idx}</span>
                    </div>
                    <div class="result-text">"{res['text'].strip()}"</div>
                </div>
                """, unsafe_allow_html=True)
        else:
            # Better "Information not found." requirement
            st.markdown("<h2 class='section-title'>AI Answer</h2>", unsafe_allow_html=True)
            st.markdown("""
            <div style="background-color: var(--secondary-background-color); border-left: 5px solid #ef4444; border-radius: 8px; padding: 1.5rem; margin-bottom: 2rem; box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.05);">
                <div style="display: flex; align-items: center; gap: 0.5rem; margin-bottom: 0.75rem;">
                    <span style="font-weight: 700; font-size: 0.85rem; text-transform: uppercase; color: #9ca3af;">Confidence:</span>
                    <span style="background-color: #ef444422; color: #ef4444; padding: 0.15rem 0.6rem; border-radius: 4px; font-size: 0.8rem; font-weight: 700;">Low</span>
                </div>
                <div style="font-size: 1.05rem; line-height: 1.6; color: var(--text-color); font-weight: 500;">Information not found.</div>
            </div>
            """, unsafe_allow_html=True)
            
# Conversation History Log at bottom
if len(st.session_state.chat_history) > 1:
    st.markdown("<h2 class='section-title'>Chat History</h2>", unsafe_allow_html=True)
    for q, a in st.session_state.chat_history[:-1]:
        st.markdown(f"**Q:** {q}")
        st.markdown(f"**A:** {a}")
        st.markdown("---")
else:
    st.info("👋 Welcome! Please upload one or more documents (PDF, TXT, or MD) to get started.")


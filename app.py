import streamlit as st
import os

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
</style>
""", unsafe_allow_html=True)

# Main header container
st.markdown("""
<div class='title-container'>
    <h1 class='title-text'>AI Document Assistant</h1>
</div>
""", unsafe_allow_html=True)

st.markdown("<p class='subtitle-text'>Upload your contract documents, guides, or markdown files to get instant answers and insights.</p>", unsafe_allow_html=True)

# Navigation / Info in Sidebar
st.sidebar.markdown("## Navigation")
st.sidebar.info("Upload documents here to begin. Once uploaded, the documents are processed for analysis.")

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

# Display files and status
if uploaded_files:
    st.markdown("<h2 class='section-title'>Uploaded</h2>", unsafe_allow_html=True)
    
    for uploaded_file in uploaded_files:
        # Save to disk
        file_path = save_uploaded_file(uploaded_file)
        
        # Get file size
        size_bytes = uploaded_file.size
        if size_bytes < 1024 * 1024:
            size_str = f"{size_bytes / 1024:.1f} KB"
        else:
            size_str = f"{size_bytes / (1024 * 1024):.1f} MB"
            
        # Determine file type icon
        ext = os.path.splitext(uploaded_file.name)[1].lower()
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
                    <div class="file-name-text">{uploaded_file.name}</div>
                    <div class="file-meta">{size_str} • Ready to query</div>
                </div>
            </div>
            <div class="ready-badge">
                <span>✓ Ready</span>
            </div>
        </div>
        """, unsafe_allow_html=True)

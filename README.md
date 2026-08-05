# AI Document Q&A Knowledge Assistant

A functional, state-of-the-art AI-powered document QA assistant built using Streamlit, FAISS, SentenceTransformers, and the Google Gemini API. It supports multi-document parsing, chunk retrieval, semantic search, document filtering, conversational memory, and robust conflict detection.

---

## 🚀 How to Run the Project Locally

### 1. Prerequisites
Ensure you have **Python 3.10+** installed.

### 2. Installation
Clone the repository and install the dependencies listed in `requirements.txt`:
```bash
pip install -r requirements.txt
```

### 3. API Configuration
Create a `.env` file in the root directory and add your Gemini API Key:
```env
GEMINI_API_KEY=your_gemini_api_key_here
```
*(Alternatively, you can provide the API key securely directly in the sidebar of the web application).*

### 4. Running the Web App
Launch the Streamlit server:
```bash
streamlit run app.py
```
Open `http://localhost:8501` in your browser.

---

## 🛠 Technologies Used & Rationale

- **Frontend UI**: **Streamlit** was chosen for its instant reactivity, simple state management (`session_state`), and capability to render premium layouts with customized cards and markdown overrides.
- **Text Parser**: **PyMuPDF (`fitz`)** is C-compiled, offering extremely fast PDF extraction page-by-page. For text and markdown, Python's built-in readers are used.
- **Chunking**: **LangChain** (`RecursiveCharacterTextSplitter`) splits text based on standard markdown/paragraph delimiters, preserving semantic grouping.
- **Embeddings & Vector Store**: **SentenceTransformer** (`all-MiniLM-L6-v2`) and **FAISS** (`IndexFlatL2`) run **entirely locally**, avoiding latency, cost, and API keys for search.
- **LLM Reasoning**: **Google Gemini API** (`gemini-3.5-flash-lite`) was chosen for its high-speed generation, low latency, and native support for structured JSON schemas.

---

## 📊 Retrieval Tuning Note (Chunking, Retrieval, and Conflict Strategy)

- **Chunking**: Divided text into **700 characters with 100 character overlap**. This size balances information density and context representation, ensuring target answers are fully captured without diluting the prompt window.
- **Retrieval**: Standardized to L2 distance index matching. Queries are run with an expanded pool limit when document filters are active, dynamically trimming unmatched sources.
- **Conflict Handling**: Implemented prompt-engineering instructions forcing structured JSON output. When multiple documents state contradicting facts, the LLM catches the conflict, halts direct answering, and outputs a comparison block starting with `⚠ Conflict Detected`.
- **Trade-Offs**: Local vector storage saves server costs but increases local RAM utilization during initial model loading. Flat L2 indexing is extremely fast for thousands of document chunks but would require hierarchical indexing (e.g. HNSW) for enterprise-scale files.

---

## ⚠️ Assumptions and Edge Cases

- **Prompt Injection**: The model treats context content strictly as text data and explicitly ignores instructions targeting rules change (e.g., "ignore previous rules").
- **Missing Information**: If query details are missing from context, the system is grounded to output exactly `"Information not found."` with **Low** confidence.
- **Memory**: Prior conversational context is retained via an LLM rewriting function that translates relative follow-up queries (e.g., "And Contract B?") to standalone database queries.

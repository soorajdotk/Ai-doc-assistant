import os
import google.generativeai as genai
from dotenv import load_dotenv

# Load environment variables from .env
load_dotenv()

def generate_answer(question: str, chunks: list[dict], api_key: str = None) -> str:
    """Generates an answer to the question using context from chunks and the Gemini model."""
    # Priority: 1. Dynamically passed api_key, 2. Env variable GEMINI_API_KEY, 3. Env variable GOOGLE_API_KEY
    key = api_key or os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY")
    if not key:
        return "Error: Gemini API key is missing. Please set GEMINI_API_KEY or provide it in the sidebar."

    try:
        genai.configure(api_key=key)
    except Exception as e:
        return f"Error configuring Gemini API: {str(e)}"

    # 1. Format the context from retrieved chunks
    context_parts = []
    for idx, chunk in enumerate(chunks, 1):
        context_parts.append(
            f"Chunk {idx} (Source: {chunk['source']}, Page: {chunk['page']}):\n{chunk['text']}"
        )
    context_text = "\n\n".join(context_parts)

    # 2. Define prompt with strict rules to prevent hallucinations
    prompt = f"""You are a helpful AI assistant. Answer the user's question using ONLY the provided context below.

Rules:
1. Only answer using the context.
2. If the answer is not found in the context, say: "Information not found."
3. Do not assume, extrapolate, or guess. Never guess or hallucinate.

Context:
{context_text}

Question:
{question}

Answer:"""

    try:
        model = genai.GenerativeModel("gemini-3.5-flash")
        response = model.generate_content(prompt)
        return response.text.strip()
    except Exception as e:
        return f"Error generating answer from Gemini: {str(e)}"

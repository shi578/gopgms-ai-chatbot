# # rag_backend.py
# import os
# import traceback
# from langchain_community.vectorstores import Chroma
# from langchain_community.embeddings import HuggingFaceEmbeddings
# from langchain_community.document_loaders import PyPDFLoader
# from langchain_text_splitters import RecursiveCharacterTextSplitter
# import google.generativeai as genai

# # === Configuration ===
# GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY", "YOUR_GOOGLE_API_KEY")
# genai.configure(api_key=GOOGLE_API_KEY)

# EMBED_MODEL = "sentence-transformers/all-MiniLM-L6-v2"
# DB_DIR = "./chroma_db_nccn"

# embedding_function = HuggingFaceEmbeddings(model_name=EMBED_MODEL, model_kwargs={"device": "cpu"})

# # === Ingestion ===
# def ingest_pdf(pdf_path):
#     try:
#         loader = PyPDFLoader(pdf_path)
#         docs = loader.load()

#         splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)
#         docs = splitter.split_documents(docs)

#         vectorstore = Chroma.from_documents(docs, embedding=embedding_function, persist_directory=DB_DIR)
#         vectorstore.persist()
#         return True, f"PDF ingested successfully with {len(docs)} chunks."
#     except Exception as e:
#         tb = traceback.format_exc()
#         print("[ingest_pdf] Exception:\n", tb)
#         return False, f"Ingestion failed: {str(e)}"

# # === Retrieval ===
# def get_relevant_context(query, k=2):
#     try:
#         if not os.path.exists(DB_DIR):
#             return False, "Vector DB not found. Please upload a PDF first."
#         vector_db = Chroma(persist_directory=DB_DIR, embedding_function=embedding_function)
#         results = vector_db.similarity_search(query, k=k)
#         context = "\n".join([r.page_content for r in results])
#         return True, context
#     except Exception as e:
#         tb = traceback.format_exc()
#         print("[get_relevant_context] Exception:\n", tb)
#         return False, f"Retrieval failed: {str(e)}"

# # === Prompt builder ===
# def generate_rag_prompt(query, context):
#     return f"""You are a helpful assistant. Answer using ONLY the context below.
# If answer not in context, say "I don't know".

# Context:
# {context}

# Question:
# {query}

# Answer:"""

# # === Generate answer ===
# def generate_answer_from_gemini(prompt):
#     try:
#         model = genai.GenerativeModel("gemini-2.0-flash")
#         resp = model.generate_content(prompt)
#         text = getattr(resp, "text", None) or str(resp)
#         return True, text.strip()
#     except Exception as e:
#         tb = traceback.format_exc()
#         print("[generate_answer_from_gemini] Exception:\n", tb)
#         return False, f"Gemini failed: {str(e)}"

# # === Full pipeline ===
# def answer_query_safe(question):
#     try:
#         ok, context_or_err = get_relevant_context(question)
#         if not ok:
#             return False, context_or_err

#         prompt = generate_rag_prompt(question, context_or_err or " ")
#         ok2, answer_or_err = generate_answer_from_gemini(prompt)
#         if not ok2:
#             return False, answer_or_err
#         return True, answer_or_err
#     except Exception as e:
#         tb = traceback.format_exc()
#         print("[answer_query_safe] Exception:\n", tb)
#         return False, f"Unexpected error: {str(e)}"
import os
import pdfplumber
import google.generativeai as genai
from langchain_community.vectorstores import Chroma
from langchain_community.embeddings import HuggingFaceEmbeddings
from dotenv import load_dotenv

load_dotenv()

GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")
if not GOOGLE_API_KEY:
    raise ValueError("❌ GOOGLE_API_KEY not found in .env file")

genai.configure(api_key=GOOGLE_API_KEY)

# Folder to store embeddings
CHROMA_DB_DIR = "./chroma_db"
os.makedirs(CHROMA_DB_DIR, exist_ok=True)


# ===============================================================
# ================ PDF INGESTION / INDEXING =====================
# ===============================================================
def extract_text_from_pdf(pdf_path):
    """Extracts all text from a PDF file."""
    text = []
    with pdfplumber.open(pdf_path) as pdf:
        for page in pdf.pages:
            page_text = page.extract_text()
            if page_text:
                text.append(page_text)
    return "\n".join(text)


def chunk_text(text, chunk_size=1000, overlap=200):
    """Split long text into overlapping chunks."""
    chunks = []
    start = 0
    while start < len(text):
        end = min(len(text), start + chunk_size)
        chunks.append(text[start:end])
        start += chunk_size - overlap
    return chunks


def ingest_pdf(pdf_path):
    """Extract text, split into chunks, and store embeddings in Chroma."""
    try:
        text = extract_text_from_pdf(pdf_path)
        if not text.strip():
            return False, "PDF has no readable text."

        chunks = chunk_text(text)
        embedding_fn = HuggingFaceEmbeddings(
            model_name="sentence-transformers/all-MiniLM-L6-v2",
            model_kwargs={"device": "cpu"}
        )

        db = Chroma.from_texts(chunks, embedding_fn, persist_directory=CHROMA_DB_DIR)
        db.persist()
        return True, f"✅ Successfully processed {len(chunks)} chunks from PDF."
    except Exception as e:
        return False, f"Error during PDF ingestion: {e}"


# ===============================================================
# ==================== QUERY HANDLING (RAG) =====================
# ===============================================================
def generate_rag_prompt(query, context):
    return f"""
You are a helpful assistant. Use only the information below to answer.
If the answer is not found, say "I don't know."

Context:
{context}

Question: {query}

Answer:
""".strip()


def get_relevant_context(query):
    """Retrieve top matching chunks from vector store."""
    embedding_fn = HuggingFaceEmbeddings(
        model_name="sentence-transformers/all-MiniLM-L6-v2",
        model_kwargs={"device": "cpu"}
    )
    db = Chroma(persist_directory=CHROMA_DB_DIR, embedding_function=embedding_fn)
    results = db.similarity_search(query, k=3)
    context = "\n\n".join([doc.page_content for doc in results])
    return context


def answer_query_safe(query):
    """Safely handle query using Gemini with RAG."""
    try:
        context = get_relevant_context(query)
        if not context:
            return True, "I couldn't find relevant information in the PDF."

        prompt = generate_rag_prompt(query, context)

        model = genai.GenerativeModel("gemini-2.0-flash")
        response = model.generate_content(prompt)

        return True, response.text
    except Exception as e:
        return False, f"Error answering query: {e}"

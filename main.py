
# import os
# from dotenv import load_dotenv
# from flask import Flask, request, jsonify, render_template
# from PyPDF2 import PdfReader
# import google.generativeai as genai


# # Load environment variables

# load_dotenv()
# api_key = os.getenv("GOOGLE_API_KEY")
# if not api_key:
#     raise ValueError("GOOGLE_API_KEY not found in .env")
# genai.configure(api_key=api_key)


# # Flask App

# app = Flask(__name__)

# # PDF path 

# PDF_PATH = "C:/Users/DELL/Desktop/WorkStation/Gopgms_AI/gopgms.pdf"
# if not os.path.exists(PDF_PATH):
#     raise FileNotFoundError(f"PDF not found at {PDF_PATH}")


# # Extract text from a PDF

# def extract_text_from_pdf(pdf_path):
#     reader = PdfReader(pdf_path)
#     text = ""
#     for i, page in enumerate(reader.pages):
#         content = page.extract_text()
#         if content:
#             text += content + "\n"
#         else:
#             print(f"⚠️ Page {i+1} has no extractable text")
#     print(f"✅ Extracted {len(text)} characters from PDF")
#     return text

# # Use Gemini to answer

# def chat_about_pdf(pdf_path, user_query):
#     pdf_text = extract_text_from_pdf(pdf_path)
#     if not pdf_text.strip():
#         return "We couldn't find the required information. Please contact support at gopgms9@gmail.com or call +91  80109 42551."

#     prompt = f"""
#     # The following text is from a PDF document:

#     # {pdf_text[:10000]}

#     # Question: {user_query}
#     # Answer ONLY using the PDF content. If not found, say:
#     # 'We couldn't find the required information. Please contact support at gopgms9@gmail.com or call +91 80109 42551.'
#     You are an assistant that answers questions strictly using the content of the PDF text below.

#     --- PDF CONTENT START ---
#     {pdf_text[:10000]}
#     --- PDF CONTENT END ---

#     Rules:
#     1. All information MUST come ONLY from the PDF. Do not add or invent any details.
#     2. If the PDF has only short lines about a topic, you may expand or explain them,
#     but ONLY by rephrasing, summarizing, or elaborating on what is already present.
#     3. You may NOT introduce any new facts that are not in the PDF.
#     4. If the answer is present in the PDF, give a clear, well-explained response
#     (3–6 lines allowed for "explain" questions).
#     5. If the PDF does NOT contain the information, respond exactly with:
#     "We couldn't find the required information. Please contact support at gopgms9@gmail.com or call +91 80109 42551."

#     User question: {user_query}

#     Provide your response below using ONLY PDF content:
#     """

#     model = genai.GenerativeModel("gemini-2.0-flash")
#     response = model.generate_content(prompt)
#     return response.text

# # Routes

# @app.route("/")
# def index():
#     return render_template("index.html")

# @app.route("/ask", methods=["POST"])
# def ask_question():
#     data = request.get_json()
#     question = data.get("query", "").strip()

#     if not question:
#         return jsonify({"error": "Please ask a question."}), 400

#     answer = chat_about_pdf(PDF_PATH, question)
#     return jsonify({"answer": answer})

# # Start server

# if __name__ == "__main__":
#     app.run(debug=True)
  
  

# import os
# import re
# from dotenv import load_dotenv
# from flask import Flask, request, jsonify, render_template
# import pdfplumber
# import google.generativeai as genai
# from typing import List, Tuple

# # Load environment variables
# load_dotenv()
# api_key = os.getenv("GOOGLE_API_KEY")
# if not api_key:
#     raise ValueError("GOOGLE_API_KEY not found in .env")
# genai.configure(api_key=api_key)

# # Flask App
# app = Flask(__name__)

# # List of PDFs
# PDF_PATHS = [
#     r"C:\Users\DELL\Desktop\WorkStation\Gopgms_AI\GoPGMS.pdf",
#     r"C:\Users\DELL\Desktop\WorkStation\Gopgms_AI\Other.pdf"  # optional
# ]

# FALLBACK_MSG = ("We couldn't find the required information. "
#                 "Please contact support at gopgms9@gmail.com or call +91 80109 42551.")

# # ---------- Extract text from multiple PDFs ----------
# def extract_text_from_pdfs(pdf_paths: List[str]) -> str:
#     all_text = []
#     for pdf_path in pdf_paths:
#         if not os.path.exists(pdf_path):
#             print(f"⚠️ PDF not found: {pdf_path}")
#             continue
#         with pdfplumber.open(pdf_path) as pdf:
#             for i, page in enumerate(pdf.pages):
#                 content = page.extract_text()
#                 if content:
#                     all_text.append(content)
#                 else:
#                     print(f"⚠️ Page {i+1} in {os.path.basename(pdf_path)} has no text")
#     full_text = "\n".join(all_text)
#     print(f"✅ Extracted {len(full_text)} characters from {len(pdf_paths)} PDF(s)")
#     return full_text

# PDF_TEXT = extract_text_from_pdfs(PDF_PATHS)

# # ---------- Chunking ----------
# def chunk_text(text: str, size: int = 1200, overlap: int = 200) -> List[str]:
#     sentences = re.split(r'(?<=[\.\?\!])\s+', text)
#     chunks = []
#     current = ""
#     for s in sentences:
#         if len(current) + len(s) + 1 <= size:
#             current += s + " "
#         else:
#             if current:
#                 chunks.append(current.strip())
#             if len(s) > size:
#                 for i in range(0, len(s), size - overlap):
#                     chunks.append(s[i:i+size].strip())
#                 current = ""
#             else:
#                 current = s + " "
#     if current:
#         chunks.append(current.strip())
#     # Add overlap
#     if overlap and len(chunks) > 1:
#         merged = []
#         for i in range(len(chunks)):
#             chunk = chunks[i]
#             if i > 0:
#                 prev = chunks[i-1]
#                 overlap_text = prev[-overlap:] if len(prev) > overlap else prev
#                 chunk = overlap_text + " " + chunk
#             merged.append(chunk)
#         return merged
#     return chunks

# PDF_CHUNKS = chunk_text(PDF_TEXT)
# print(f"PDF split into {len(PDF_CHUNKS)} chunks (~1200 chars each)")

# # ---------- Scoring ----------
# def score_chunks(chunks: List[str], query: str) -> List[Tuple[int, float, str]]:
#     q = re.findall(r'\w+', query.lower())
#     qset = [w for w in q if len(w) > 1]
#     scores = []
#     for i, c in enumerate(chunks):
#         lower = c.lower()
#         score = sum(lower.count(w) for w in qset)
#         scores.append((i, float(score), c))
#     scores.sort(key=lambda x: x[1], reverse=True)
#     return scores

# # ---------- Chat ----------
# def chat_about_pdf(user_query: str) -> str:
#     user_query = (user_query or "").strip()
#     if not user_query:
#         return "Please ask a question."

#     scored = score_chunks(PDF_CHUNKS, user_query)
#     top = [c for c in scored if c[1] > 0][:4]

#     if not top:
#         return FALLBACK_MSG

#     context_pieces = [f"[CHUNK {idx} | score={int(score)}]\n{chunk}\n" for idx, score, chunk in top]

#     explain_triggers = ["explain", "elaborate", "detail", "clarify"]
#     wants_explain = any(t in user_query.lower() for t in explain_triggers)

#     system_instruction = (
#         "You are an AI assistant. Answer using ONLY the PDF excerpts provided below. "
#         f"If the answer cannot be found, respond exactly: '{FALLBACK_MSG}'. "
#         "Quote excerpts when relevant. "
#     )
#     if wants_explain:
#         system_instruction += "User asked for an explanation: explain clearly based only on the excerpts."

#     prompt = system_instruction + "\n\nPDF EXCERPTS:\n\n" + "\n---\n".join(context_pieces) + \
#              "\n\nQUESTION: " + user_query + "\n\nAnswer:"

#     model = genai.GenerativeModel("gemini-2.0-flash")
#     response = model.generate_content(prompt)
#     answer_text = response.text.strip()

#     # Extra check for unrelated response
#     if answer_text and answer_text != FALLBACK_MSG:
#         tokens = set(re.findall(r'\w+', user_query.lower()))
#         top_text = " ".join([c for _, _, c in top]).lower()
#         if not any(t in top_text for t in tokens if len(t) > 2):
#             return FALLBACK_MSG

#     return answer_text

# # ---------- Flask Routes ----------
# @app.route("/")
# def index():
#     return render_template("index.html")

# @app.route("/ask", methods=["POST"])
# def ask_question():
#     data = request.get_json() or {}
#     question = data.get("query") or ""
#     question = question.strip()
#     if not question:
#         return jsonify({"answer": "Please ask a question."}), 400

#     answer = chat_about_pdf(question)
#     return jsonify({"answer": answer})

# # ---------- Run ----------
# if __name__ == "__main__":
#     app.run(debug=True)




import os
import re
from datetime import datetime
from dotenv import load_dotenv
from flask import Flask, request, jsonify, render_template
import pdfplumber
import fitz  # PyMuPDF
from langchain_community.vectorstores import Chroma
from langchain_community.embeddings import HuggingFaceEmbeddings
import google.generativeai as genai
from typing import List, Tuple
from pdfminer.high_level import extract_text as pdfminer_extract

# ---------- CONFIG ----------
load_dotenv()
API_KEY = os.getenv("GOOGLE_API_KEY")
if not API_KEY:
    raise ValueError("GOOGLE_API_KEY not found in .env")
genai.configure(api_key=API_KEY)

app = Flask(__name__)

PDF_PATHS = [
    r"C:\Users\DELL\Desktop\WorkStation\Gopgms_AI\GoPGMS.pdf",
    r"C:\Users\DELL\Desktop\WorkStation\Gopgms_AI\GoPGMS Knowledge Base.pdf"
]

FALLBACK_MSG = (
    "We couldn't find the required information. "
    "Please contact support at gopgms9@gmail.com or call +91 80109 42551."
)

# ---------- UNIQUE VECTOR DB PATH ----------
timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
VECTOR_DB_PATH = f"./chroma_db_{timestamp}"
os.makedirs(VECTOR_DB_PATH, exist_ok=True)

# ---------- PDF EXTRACTION ----------
def extract_text_from_pdfs(pdf_paths: List[str]) -> List[Tuple[str, str]]:
    all_pages = []
    for pdf_path in pdf_paths:
        if not os.path.exists(pdf_path):
            print(f"⚠️ PDF not found: {pdf_path}")
            continue
        pdf_name = os.path.basename(pdf_path)
        pdf_text = ""

        # Try pdfplumber first
        try:
            with pdfplumber.open(pdf_path) as pdf:
                for page in pdf.pages:
                    content = page.extract_text()
                    if content and content.strip():
                        pdf_text += content.strip() + "\n"
        except Exception as e:
            print(f"⚠️ pdfplumber failed for {pdf_name}: {e}")

        # Fallback to pdfminer if no text
        if not pdf_text.strip():
            try:
                pdf_text = pdfminer_extract(pdf_path).strip()
            except Exception as e:
                print(f"❌ pdfminer failed for {pdf_name}: {e}")

        # Fallback to PyMuPDF (fitz)
        if not pdf_text.strip():
            try:
                doc = fitz.open(pdf_path)
                for page in doc:
                    pdf_text += page.get_text().strip() + "\n"
            except Exception as e:
                print(f"❌ PyMuPDF failed for {pdf_name}: {e}")

        if pdf_text.strip():
            all_pages.append((pdf_name, pdf_text.strip()))
            print(f"✅ Extracted {len(pdf_text)} characters from {pdf_name}")
        else:
            print(f"❌ No text could be extracted from {pdf_name}")

    print(f"📄 Total PDFs extracted: {len(all_pages)}")
    return all_pages

PDF_PAGES = extract_text_from_pdfs(PDF_PATHS)

# ---------- CHUNKING ----------
def chunk_text(text: str, size: int = 1200, overlap: int = 200) -> List[str]:
    sentences = re.split(r'(?<=[\.\?\!])\s+', text)
    chunks = []
    current = ""
    for s in sentences:
        if len(current) + len(s) + 1 <= size:
            current += s + " "
        else:
            if current:
                chunks.append(current.strip())
            if len(s) > size:
                for i in range(0, len(s), size - overlap):
                    chunks.append(s[i:i+size].strip())
                current = ""
            else:
                current = s + " "
    if current:
        chunks.append(current.strip())

    # Add overlap
    if overlap and len(chunks) > 1:
        merged = []
        for i in range(len(chunks)):
            chunk = chunks[i]
            if i > 0:
                prev = chunks[i-1]
                overlap_text = prev[-overlap:] if len(prev) > overlap else prev
                chunk = overlap_text + " " + chunk
            merged.append(chunk)
        return merged
    return chunks

# ---------- VECTOR DB ----------
embedding_function = HuggingFaceEmbeddings(
    model_name="sentence-transformers/all-MiniLM-L6-v2",
    model_kwargs={"device": "cpu"}
)

vector_db = Chroma(
    persist_directory=VECTOR_DB_PATH,
    embedding_function=embedding_function
)

# ---------- INGEST PDFs ----------
for pdf_name, page_text in PDF_PAGES:
    chunks = chunk_text(page_text)
    if not chunks:
        print(f"❌ No chunks generated for {pdf_name}")
        continue
    print(f"📄 {pdf_name} -> {len(chunks)} chunks")
    try:
        vector_db.add_texts(chunks, metadatas=[{"source": pdf_name}] * len(chunks))
        vector_db.persist()
    except Exception as e:
        print(f"❌ Failed to add chunks from {pdf_name}: {e}")

print(f"✅ Vector DB prepared with multiple PDFs at {VECTOR_DB_PATH}")

# ---------- DEBUG RETRIEVAL ----------
def debug_retrieval(test_query: str):
    print("\n🔎 Debugging retrieval for query:", test_query)
    results = vector_db.similarity_search(test_query, k=6)
    if not results:
        print("❌ No results found")
        return
    for i, r in enumerate(results, 1):
        source = r.metadata.get("source", "unknown")
        snippet = r.page_content[:200].replace("\n", " ")
        print(f"{i}. Source: {source} | Snippet: {snippet}...")

# ---------- CHAT ----------
def chat_about_pdf(user_query: str) -> str:
    user_query = user_query.strip()
    if not user_query:
        return "Please ask a question."

    results = vector_db.similarity_search(user_query, k=4)
    if not results:
        return FALLBACK_MSG

    context_pieces = []
    for r in results:
        source = r.metadata.get("source", "unknown")
        context_pieces.append(f"[{source}]\n{r.page_content.strip()}\n")

    system_instruction = (
        f"You are an AI assistant. Answer using ONLY the PDF excerpts provided below. "
        f"If the answer cannot be found, respond exactly: '{FALLBACK_MSG}'. "
        "Preserve bullet points and formatting."
    )

    prompt = system_instruction + "\n\nPDF EXCERPTS:\n\n" + "\n---\n".join(context_pieces) + \
             "\n\nQUESTION: " + user_query + "\n\nAnswer:"

    try:
        model = genai.GenerativeModel("gemini-2.0-flash")
        response = model.generate_content(prompt)
        answer_text = response.text.strip()
        if not answer_text:
            return FALLBACK_MSG
        return answer_text
    except Exception as e:
        print(f"❌ LLM generation failed: {e}")
        return FALLBACK_MSG

# ---------- FLASK ROUTES ----------
@app.route("/")
def index():
    return render_template("index.html")

@app.route("/ask", methods=["POST"])
def ask_question():
    data = request.get_json() or {}
    question = data.get("query", "").strip()
    if not question:
        return jsonify({"answer": "Please ask a question."}), 400

    answer = chat_about_pdf(question)
    return jsonify({"answer": answer})

# ---------- START SERVER ----------
debug_retrieval("who can use gopgms")   # debug query

if __name__ == "__main__":
    app.run(debug=True)


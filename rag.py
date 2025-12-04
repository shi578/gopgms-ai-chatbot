
# import os
# import signal
# import sys
# from xml.parsers.expat import model
# from langchain_community.vectorstores import Chroma
# from langchain_community.embeddings import HuggingFaceEmbeddings
# import google.generativeai as genai

# GOOGLE_API_KEY="AIzaSyAnAioSjOfU1GUUGJ-qLrIZJWU1LFMJ00Y"


# def signal_handler(sig, frame):
#     print('Thanks for using Gemini')
#     sys.exit(0)

# signal.signal(signal.SIGINT, signal_handler)

# def generate_rag_prompt(query, context):
#     escape_context = context.replace("\n", " ").replace('"', '\\"').replace("'", "\\'")
#     prompt = (f"""
#             You are a helpful and informative bot that answers questions using ONLY the text from the PDF context below.
#             Do NOT invent anything not in the PDF.
#             If the answer is not present, respond exactly with:
#             "We couldn't find the required information. Please contact support at gopgms9@gmail.com or call +91 80109 42551."

#             RULES:
#             1. Every bullet must start with '●' and appear on its own line.
#             2. NEVER put multiple '●' bullets in one line.
#             3. ALWAYS output bullets line-by-line, one below another.
#             4. If the PDF uses bullets like "-", "*", "•", convert ALL of them into '●'.

#             Update the following text so that each field appears on its own line, one after another, without bullets:

#             "The fields in Outpass are: ● Guest Name ● Reason for Outpass ● Date & Time of Exit ● Expected Return Date/Time ● Actual Return Timestamp ● Status ● Approved By (if enabled)"
                        
#             Question: Explain the features in Expenses?
#             Answer:
#             ● Add an expense with fields such as category, amount, vendor, date, and notes. This ensures proper recording and tracking.
#             ● Upload receipts if enabled. Maintains proof for audits.
#             ● Edit or delete expenses. Allows corrections and transparency.
#             ● Filter expenses by date range, category, staff, or branch. Helps quickly locate required info.
#             ● Export expense reports to PDF/Excel if available. Ensures convenient record keeping.

# PDF CONTENT:
# Context:  {context}

# Question: {query}

#                 YOUR TASK:
#                 Answer based ONLY on the PDF, and if the answer contains bullet points,
#                 FORMAT THEM EXACTLY LIKE THIS EXAMPLE:

#                 ● First point
#                 ● Second point
#                 ● Third point

#                 NO inline bullets.
#                 NO combined bullets.
#                 Each goes on its own line ONLY.

#                 Now provide the answer:
#     """).format(query=query, context=context)
#     response = model.generate(prompt)
    

    
# def get_relavent_content_from_db(query):
#     context = ""
#     embedding_function = HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2",model_kwargs={"device": "cpu"})   
#     vector_db = Chroma(persist_directory="./chroma_db_nccn", embedding_function=embedding_function)
#     search_results = vector_db.similarity_search(query, k=1)
#     for result in search_results:
#         context += result.page_content + "\n"
#     return context

# def generate_answer(prompt):
#     genai.configure(api_key=GOOGLE_API_KEY)
#     model = genai.GenerativeModel(model_name="gemini-2.0-flash")
#     answer = model.generate_content(prompt)
#     return answer.text

# welcome_text = generate_answer("Welcome to Gemini RAG Chatbot! Press Ctrl+C to exit.")

# print(welcome_text)

# while True:
#     print("--------------------------------------------------------------------------------")
#     print("what would you like to ask?")
#     query = input("Query: ")
#     context = get_relavent_content_from_db(query)
#     prompt = generate_rag_prompt(query = query, context = context)
#     answer = generate_answer(prompt)
#     print("Generated Prompt: ", prompt)
#     print("Generated Answer: ", answer)
    


# import os
# import signal
# import sys
# from langchain_community.vectorstores import Chroma
# from langchain_community.embeddings import HuggingFaceEmbeddings
# import google.generativeai as genai
# import re

# GOOGLE_API_KEY = "AIzaSyAnAioSjOfU1GUUGJ-qLrIZJWU1LFMJ00Y"


# def signal_handler(sig, frame):
#     print('Thanks for using Gemini')
#     sys.exit(0)

# signal.signal(signal.SIGINT, signal_handler)



# #  FIXED RAG PROMPT (STRICT BULLET LINE-BY-LINE RULE)

# def generate_rag_prompt(query, context):

#     # Clean context safely
#     context = context.replace("\n", " ")

#     prompt = f"""
#             You are an AI assistant that answers ONLY using the provided PDF text.

#             If the information cannot be found in the PDF, reply exactly with:
#             "We couldn't find the required information. Please contact support at gopgms9@gmail.com or call +91 80109 42551."

#             MANDATORY FORMAT RULES:
#             1. Every bullet must start with '●'
#             2. Each bullet must be on its OWN LINE only.
#             3. No multiple bullets on one line.
#             4. Convert all '*', '-', '•' into '●'
#             5. Do NOT use outside knowledge.

#             PDF CONTENT:
#             {context}

#             QUESTION:
#             {query}

#             ANSWER (follow formatting rules strictly):
#             """
#     return prompt


# # VECTOR DB SEARCH

# def get_relavent_content_from_db(query):
#     context = ""
#     embedding_function = HuggingFaceEmbeddings(
#         model_name="sentence-transformers/all-MiniLM-L6-v2",
#         model_kwargs={"device": "cpu"}
#     )

#     vector_db = Chroma(
#         persist_directory=DB_PATH,
#         embedding_function=embedding_function
#     )

#     search_results = vector_db.similarity_search(query, k=3)

#     for result in search_results:
#         context += result.page_content + "\n"

#     return context

# # GENERATE AI ANSWER

# def generate_answer(prompt):
#     genai.configure(api_key=GOOGLE_API_KEY)
#     model = genai.GenerativeModel("gemini-2.0-flash")
#     response = model.generate_content(prompt)
#     return response.text

# # BULLET CLEANER (INCLUDES NUMBERS)

# def enforce_bullet_rules(answer):
#     if not answer:
#         return answer

#     # Remove known prefixes like "The fields in the Outpass module are:"
#     if "The fields in the Outpass module are:" in answer:
#         answer = answer.split("The fields in the Outpass module are:")[1].strip()

#     # Convert all bullet types to "●"
#     answer = answer.replace("* ", "● ")
#     answer = answer.replace("- ", "● ")
#     answer = answer.replace("• ", "● ")

#     # Convert numbered lists (1. 2. 3. ...) to bullets
#     answer = re.sub(r'\d+\.\s+', '● ', answer)

#     # Ensure each bullet is on its own line
#     answer = answer.replace("● ", "\n● ")
#     answer = answer.lstrip()

#     return answer

# # MAIN LOOP

# welcome_text = generate_answer("Welcome to GoPGMS Gemini RAG Chatbot! Press Ctrl+C to exit.")
# print(welcome_text)

# while True:
#     print("-------------------------------------------------------------")
#     query = input("Query: ")

#     context = get_relavent_content_from_db(query)
#     prompt = generate_rag_prompt(query=query, context=context)
#     raw_answer = generate_answer(prompt)
#     final_answer = enforce_bullet_rules(raw_answer)

#     print("\n Generated Prompt:\n", prompt)
#     print("\n Final Answer:\n", final_answer)


# # GOOGLE_API_KEY = "AIzaSyAnAioSjOfU1GUUGJ-qLrIZJWU1LFMJ00Y*"

import os
import signal
import sys
import re
from flask import Flask, request, jsonify, render_template
from langchain_community.vectorstores import Chroma
from langchain_community.embeddings import HuggingFaceEmbeddings
import openai  # GPT integration

# ====== CONFIG ======
DB_PATH = "./chroma_db"

FALLBACK_MSG = ("We couldn't find the required information. "
                "Please contact support at gopgms9@gmail.com or call +91 80109 42551.")
GOOGLE_API_KEY = "AIzaSyAnAioSjOfU1GUUGJ-qLrIZJWU1LFMJ00Y*"
if not GOOGLE_API_KEY:
    raise ValueError("GOOGLE_API_KEY not found in environment variables")

openai.api_key = GOOGLE_API_KEY

# ====== SIGNAL HANDLER ======
def signal_handler(sig, frame):
    print("\nExiting GoPGMS PDF AI Chatbot")
    sys.exit(0)

signal.signal(signal.SIGINT, signal_handler)

# ====== VECTOR DB RETRIEVAL ======
def get_relevant_content(query: str):
    """Fetch top 3 relevant PDF chunks from Chroma DB"""
    embedding_function = HuggingFaceEmbeddings(
        model_name="sentence-transformers/all-MiniLM-L6-v2",
        model_kwargs={"device": "cpu"}
    )
    vector_db = Chroma(
        persist_directory=DB_PATH,
        embedding_function=embedding_function
    )
    results = vector_db.similarity_search(query, k=3)
    if not results:
        return ""
    return "\n".join([r.page_content.strip() for r in results])

# ====== AI EXPLAINER ======
def explain_pdf_content(query: str, context: str) -> str:
    """Ask GPT to explain or summarize PDF content, without hallucination"""
    if not context.strip():
        return FALLBACK_MSG

    prompt = f"""
You are a PDF assistant. Use ONLY the PDF content below to answer the user query.
Do NOT invent information. Do NOT repeat content unnecessarily.

PDF CONTENT:
{context}

USER QUESTION:
{query}

Provide a clear explanation or summary if needed, preserving bullets exactly.
Return line-by-line bullets as in PDF when present.
"""
    response = openai.ChatCompletion.create(
        model="gpt-4o-mini",
        messages=[{"role": "system", "content": prompt}],
        temperature=0  # deterministic
    )
    answer = response.choices[0].message.content.strip()
    return answer

# ====== LINE-BY-LINE BULLET SPLITTER ======
def split_line_by_line_bullets(text: str) -> str:
    if not text.strip():
        return text
    bullets = ["●", "*", "-", "•"]
    bullet_pattern = "|".join(re.escape(b) for b in bullets)
    text = re.sub(f"({bullet_pattern})(?=[^\s{''.join(bullets)}])", r"\1 ", text)
    parts = re.split(f"(?=({bullet_pattern}))", text)
    lines = []
    for p in parts:
        p = p.strip()
        if not p:
            continue
        if not any(p.startswith(b) for b in bullets):
            p = "● " + p
        lines.append(p)
    return "\n".join(lines)

# ====== FLASK APP ======
app = Flask(__name__)

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/ask", methods=["POST"])
def ask_question():
    data = request.get_json() or {}
    query = (data.get("query") or "").strip()
    if not query:
        return jsonify({"answer": "Please ask a question."}), 400

    context = get_relevant_content(query)
    raw_answer = explain_pdf_content(query, context)
    final_answer = split_line_by_line_bullets(raw_answer)

    return jsonify({"answer": final_answer})

# ====== RUN SERVER ======
if __name__ == "__main__":
    app.run(debug=True)






















































# import os
# import signal
# import sys
# import re
# import pdfplumber
# from langchain_community.vectorstores import Chroma
# from langchain_community.embeddings import HuggingFaceEmbeddings

# # ====== CONFIG ======
# DB_PATH = "./chroma_db"  # Chroma vector DB path
# FALLBACK_MSG = ("We couldn't find the required information. "
#                 "Please contact support at gopgms9@gmail.com or call +91 80109 42551.")

# # ====== SIGNAL HANDLER ======
# def signal_handler(sig, frame):
#     print("\nExiting GoPGMS PDF Chatbot")
#     sys.exit(0)

# signal.signal(signal.SIGINT, signal_handler)

# # ====== PDF EXTRACTION ======
# def extract_pdf_lines(pdf_path: str):
#     """
#     Extracts lines from PDF using pdfplumber.
#     Returns a list of clean lines.
#     """
#     if not os.path.exists(pdf_path):
#         raise FileNotFoundError(f"PDF not found at {pdf_path}")

#     lines = []
#     with pdfplumber.open(pdf_path) as pdf:
#         for i, page in enumerate(pdf.pages):
#             text = page.extract_text()
#             if not text:
#                 continue
#             page_lines = [line.strip() for line in text.split("\n") if line.strip()]
#             lines.extend(page_lines)
#     return lines

# # ====== VECTOR DB RETRIEVAL ======
# def get_relevant_content_from_db(query: str):
#     """
#     Uses Chroma vector DB to get top 3 relevant chunks.
#     Returns combined text as one string.
#     """
#     embedding_function = HuggingFaceEmbeddings(
#         model_name="sentence-transformers/all-MiniLM-L6-v2",
#         model_kwargs={"device": "cpu"}
#     )
#     vector_db = Chroma(
#         persist_directory=DB_PATH,
#         embedding_function=embedding_function
#     )

#     results = vector_db.similarity_search(query, k=3)
#     if not results:
#         return ""

#     return "\n".join([r.page_content.strip() for r in results])

# # ====== BULLET SPLITTER ======
# def split_line_by_line_bullets(text: str) -> str:
#     """
#     Splits inline or messy bullets into proper line-by-line bullets.
#     Handles bullets concatenated in one line or separated by spaces.
#     """
#     if not text or not text.strip():
#         return ""

#     bullets = ["●", "*", "-", "•"]
#     bullet_pattern = "|".join(re.escape(b) for b in bullets)

#     # Add space after bullet if missing
#     text = re.sub(f"({bullet_pattern})(?=[^\s{''.join(bullets)}])", r"\1 ", text)

#     # Split at each bullet, keep bullet
#     parts = re.split(f"(?=({bullet_pattern}))", text)

#     # Clean and filter
#     lines = []
#     for p in parts:
#         p = p.strip()
#         if not p:
#             continue
#         # Ensure it starts with a bullet
#         if not any(p.startswith(b) for b in bullets):
#             p = "● " + p
#         lines.append(p)

#     return "\n".join(lines)

# # ====== MAIN CHAT LOOP ======
# PDF_PATH = "C:\Users\DELL\Desktop\WorkStation\Gopgms_AI\GoPGMS.pdf"  # Your PDF path
# print("Loading PDF...")
# pdf_lines = extract_pdf_lines(PDF_PATH)
# print(f"✅ Loaded {len(pdf_lines)} lines from PDF")

# print("\nWelcome to GoPGMS PDF Chatbot! Press Ctrl+C to exit.")

# while True:
#     print("-------------------------------------------------------------")
#     query = input("Query: ").strip()
#     if not query:
#         print("Error: Empty query.")
#         continue

#     # Retrieve relevant content from DB
#     context = get_relevant_content_from_db(query)

#     # If DB returned nothing, fallback
#     if not context.strip():
#         print("\nFINAL Answer:\n", FALLBACK_MSG)
#         continue

#     # Split bullets properly
#     final = split_line_by_line_bullets(context)

#     print("\nFINAL Answer:\n", final)

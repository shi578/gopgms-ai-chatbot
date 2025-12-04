# from flask import Flask, render_template, request, jsonify
# from dotenv import load_dotenv
# import google.generativeai as genai
# import os
# from uuid import uuid4

# # ---- Windows-safe LangChain Imports ----
# from langchain_community.document_loaders.pdf import PyPDFLoader
# from langchain_text_splitters import RecursiveCharacterTextSplitter
# from langchain_community.embeddings import HuggingFaceEmbeddings
# from langchain_community.vectorstores import Chroma

# # Load environment variables
# load_dotenv()
# genai.configure(api_key=os.getenv("GOOGLE_API_KEY"))

# app = Flask(__name__)

# # CONSTANTS
# PDF_PATH = "GoPGMS.pdf"
# CHROMA_PATH = "chroma_db_web"
# COLLECTION_NAME = "gopgms_collection"

# # ---- Load PDF and split ----
# loader = PyPDFLoader(PDF_PATH)
# documents = loader.load()

# splitter = RecursiveCharacterTextSplitter(chunk_size=300, chunk_overlap=80)
# chunks = splitter.split_documents(documents)

# # ---- Vector DB ----
# embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")
# vector_store = Chroma(
#     collection_name=COLLECTION_NAME,
#     embedding_function=embeddings,
#     persist_directory=CHROMA_PATH
# )

# # Add chunks if DB empty
# if len(vector_store.get()["ids"]) == 0:
#     ids = [str(uuid4()) for _ in chunks]
#     vector_store.add_documents(chunks, ids=ids)

# # ---- Gemini model ----
# model = genai.GenerativeModel("gemini-2.5-flash")


# def pdf_prompt(query, context):
#     return f"""
# You are an AI assistant. Use only the following context to answer the question.

# Context:
# {context}

# Question: {query}

# If the answer is not in the context, reply exactly: "NO_CONTEXT".
# """


# @app.route("/")
# def index():
#     return render_template("index.html")


# @app.route("/ask", methods=["POST"])
# def ask():
#     try:
#         data = request.get_json()
#         query = data.get("question", "")

#         # search top 3 chunks
#         results = vector_store.similarity_search_with_score(query, k=3)
#         context = "\n".join([doc.page_content for doc, score in results])

#         # ==== PDF ANSWER MODE ====
#         prompt = pdf_prompt(query, context)
#         pdf_response = model.generate_content(prompt).text.strip()

#         # If PDF does NOT have answer → general mode
#         if pdf_response == "NO_CONTEXT" or context.strip() == "":
#             general_response = model.generate_content(query).text
#             return jsonify({"answer": general_response})

#         # If PDF answer found
#         return jsonify({"answer": pdf_response})

#     except Exception as e:
#         return jsonify({"error": str(e)}), 500


# if __name__ == "__main__":
#     app.run(debug=True)
from flask import Flask, render_template, request, jsonify
from dotenv import load_dotenv
import google.generativeai as genai
import os
from uuid import uuid4

# LangChain imports (Windows-safe)
from langchain_community.document_loaders.pdf import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_community.vectorstores import Chroma

# Load environment variables
load_dotenv()
genai.configure(api_key=os.getenv("GOOGLE_API_KEY"))

app = Flask(__name__)

# ---------------- Constants ----------------
PDF_PATH = r"C:\Users\DELL\Desktop\WorkStation\Gopgms_AI\GoPGMS.pdf"
CHROMA_PATH = "chroma_db_web"
COLLECTION_NAME = "gopgms_collection"

# ---------------- Load PDF ----------------
loader = PyPDFLoader(PDF_PATH)
documents = loader.load()

splitter = RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=50)
chunks = splitter.split_documents(documents)

# ---------------- Vector DB ----------------
embeddings = HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L12-v2")
vector_store = Chroma(
    collection_name=COLLECTION_NAME,
    embedding_function=embeddings,
    persist_directory=CHROMA_PATH
)

# Add chunks if DB empty
if len(vector_store.get()["ids"]) == 0:
    ids = [str(uuid4()) for _ in chunks]
    vector_store.add_documents(chunks, ids=ids)
    vector_store.persist()

# ---------------- Gemini Model ----------------
model = genai.GenerativeModel("gemini-2.5-flash")


# ---------------- Helper Functions ----------------
def build_pdf_prompt(query, context):
    return f"""
You are a highly intelligent assistant. Use ONLY the context below to answer the question.
Do NOT make up answers. If the answer is not in the context, say "I don't know".

Context:
{context}

Question:
{query}
"""


# ---------------- Routes ----------------
@app.route("/")
def index():
    return render_template("index.html")


@app.route("/ask", methods=["POST"])
def ask():
    try:
        data = request.get_json()
        query = data.get("question", "").strip()
        if not query:
            return jsonify({"answer": "Please ask a question."})

        # ---------------- PDF Similarity Search ----------------
        results = vector_store.similarity_search_with_score(query, k=5)
        results.sort(key=lambda x: x[1], reverse=True)

        # Combine top chunks for context
        context_chunks = [doc.page_content for doc, score in results if score > 0.0]
        context_text = "\n".join(context_chunks).strip()

        # ---------------- Decide Answer Source ----------------
        if context_text:
            # PDF-based answer
            prompt = build_pdf_prompt(query, context_text)
            pdf_response = model.generate_content(prompt).text.strip()
            if pdf_response.lower() != "i don't know":
                return jsonify({"answer": pdf_response, "source": "PDF"})

        # Fallback to general Gemini answer
        general_response = model.generate_content(query).text.strip()
        return jsonify({"answer": general_response, "source": "Gemini"})

    except Exception as e:
        return jsonify({"error": str(e)}), 500


# ---------------- Run Server ----------------
if __name__ == "__main__":
    app.run(debug=True, threaded=True)














# import os
# import google.generativeai as genai
# from dotenv import load_dotenv

# load_dotenv()

# try:
#     genai.configure(api_key=os.getenv("GOOGLE_API_KEY"))
# except AttributeError:
#     print("Error! The GOOGLE_API_KEY was not found")
#     exit()

# model = genai.GenerativeModel("gemini-2.0-flash")

# chat = model.start_chat(history=[])

# print("Gemini Chatbot is ready! we are using 2.0 flash version! Type 'quit' to exit.")
# print("="*50)

# while True:
#     user_input = input("You: ")
#     if not user_input.strip():
#         print("Gemini needs something to work with.")
#         continue
#     if user_input.lower() == "quit":
#         print("Exiting Gemini Chatbot. Goodbye!")
#         break
    
#     try:
#         response = chat.send_message(user_input, stream=True)
#         print("Gemini: ", end="")
#         for chunk in response:
#             print(chunk.text, end="")
#         print("\n")
#     except Exception as e:   
#         print(f"Error during chat: {str(e)}") 

# # app.py
# from flask import Flask, render_template, request, jsonify
# import os

# from rag_backend import answer_query_safe, ingest_pdf
# # from rag_backend import ingest_pdf, answer_query_safe

# app = Flask(__name__, template_folder="templates")
# UPLOAD_FOLDER = "uploads"
# os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# @app.route("/")
# def index():
#     return render_template("index.html")

# @app.route("/upload", methods=["POST"])
# def upload_pdf():
#     try:
#         if "pdf" not in request.files:
#             return jsonify({"error": "No file uploaded"}), 400
#         file = request.files["pdf"]
#         if file.filename == "":
#             return jsonify({"error": "No file selected"}), 400

#         file_path = os.path.join(UPLOAD_FOLDER, file.filename)
#         file.save(file_path)

#         success, msg = ingest_pdf(file_path)
#         if success:
#             return jsonify({"message": msg})
#         else:
#             return jsonify({"error": msg}), 500
#     except Exception as e:
#         import traceback
#         tb = traceback.format_exc()
#         print("[/upload] Exception:\n", tb)
#         return jsonify({"error": str(e)}), 500

# @app.route("/ask", methods=["POST"])
# def ask():
#     try:
#         data = request.get_json(force=True)
#         question = data.get("question", "").strip()
#         if not question:
#             return jsonify({"error": "Empty question"}), 400

#         success, result = answer_query_safe(question)
#         if success:
#             return jsonify({"answer": result})
#         else:
#             return jsonify({"error": result}), 500
#     except Exception as e:
#         import traceback
#         tb = traceback.format_exc()
#         print("[/ask] Exception:\n", tb)
#         return jsonify({"error": f"Server error: {str(e)}"}), 500

# if __name__ == "__main__":
#     app.run(debug=True)
from flask import Flask, render_template, request, jsonify
import os
from rag_backend import ingest_pdf, answer_query_safe

# -----------------------------
# Flask App Setup
# -----------------------------
app = Flask(__name__, template_folder="templates")

# Folder to save uploaded PDFs
UPLOAD_FOLDER = "uploads"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# -----------------------------
# Routes
# -----------------------------

@app.route("/")
def index():
    """Homepage with upload and chat UI."""
    return render_template("index.html")

@app.route("/upload", methods=["POST"])
def upload_pdf():
    """Handle PDF upload and embedding ingestion."""
    try:
        if "pdf" not in request.files:
            return jsonify({"error": "No file uploaded"}), 400

        file = request.files["pdf"]
        if file.filename == "":
            return jsonify({"error": "No file selected"}), 400

        # Save the uploaded PDF to local folder
        file_path = os.path.join(UPLOAD_FOLDER, file.filename)
        file.save(file_path)

        # Ingest and embed the PDF content
        success, msg = ingest_pdf(file_path)
        if success:
            return jsonify({"message": f"✅ {msg} | File saved at: {file_path}"})
        else:
            return jsonify({"error": f"❌ {msg}"}), 500

    except Exception as e:
        return jsonify({"error": f"Server error during upload: {str(e)}"}), 500


@app.route("/ask", methods=["POST"])
def ask():
    """Handle user queries."""
    try:
        data = request.get_json(force=True)
        question = data.get("question", "").strip()

        if not question:
            return jsonify({"error": "Please enter a question."}), 400

        success, result = answer_query_safe(question)
        if success:
            return jsonify({"answer": result})
        else:
            return jsonify({"error": result}), 500

    except Exception as e:
        return jsonify({"error": f"Server error: {str(e)}"}), 500


# -----------------------------
# Main Entry
# -----------------------------
if __name__ == "__main__":
    print("🚀 Starting Gemini RAG Flask Server...")
    print(f"📂 Upload Folder: {os.path.abspath(UPLOAD_FOLDER)}")
    app.run(host="0.0.0.0", port=5000, debug=True)

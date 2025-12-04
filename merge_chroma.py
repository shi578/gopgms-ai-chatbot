import os
from langchain_community.vectorstores import Chroma
from langchain_community.embeddings import HuggingFaceEmbeddings

# Use the same embedding function as your app
embedding_function = HuggingFaceEmbeddings(
    model_name="sentence-transformers/all-MiniLM-L6-v2",
    model_kwargs={"device": "cpu"}
)

# Paths to your existing DBs
db_paths = [
    "./chroma_db",
    "./chroma_db_free",
    "./chroma_db_nccn",
    "./chroma_db_web"
]

# Path for the new unified DB
UNIFIED_DB_PATH = "./chroma_db_unified"

# Create empty unified DB
unified_db = Chroma(persist_directory=UNIFIED_DB_PATH, embedding_function=embedding_function)
for path in db_paths:
    if os.path.exists(path):
        print(f"🔎 Loading DB from {path}")
        db = Chroma(persist_directory=path, embedding_function=embedding_function)
        docs = db.get()  # fetch all stored docs
        texts = docs["documents"]
        metadatas = docs["metadatas"]
        embeddings = docs["embeddings"]

        if not texts or not embeddings:
            print(f"⚠️ Skipping {path} because it has no embeddings or is empty")
            continue

        unified_db.add_texts(texts, metadatas=metadatas)
        print(f"✅ Merged {len(texts)} docs from {path}")
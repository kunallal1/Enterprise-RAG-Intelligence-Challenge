"""
vector_store.py — FAISS Vector Store Builder
=============================================
Loads the unified LangChain Document list from documents.pkl,
embeds every document using BAAI/bge-small-en-v1.5 via HuggingFace,
builds a FAISS index, persists it to disk, and runs a sanity-check
retrieval query.

Usage:
    python vector_store.py
"""

import os
import pickle
import time

from langchain_community.vectorstores import FAISS
from langchain_huggingface import HuggingFaceEmbeddings

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PICKLE_PATH = os.path.join(BASE_DIR, "documents.pkl")
FAISS_INDEX_DIR = os.path.join(BASE_DIR, "faiss_index")
EMBEDDING_MODEL = "BAAI/bge-small-en-v1.5"
TEST_QUERY = "What is the annual leave policy?"
TOP_K = 5  # number of results to retrieve for the test query


# ---------------------------------------------------------------------------
# Main pipeline
# ---------------------------------------------------------------------------

def main():
    print("=" * 60)
    print("  FAISS Vector Store Builder")
    print("=" * 60)

    # ------------------------------------------------------------------
    # 1. Load documents from pickle
    # ------------------------------------------------------------------
    print("\n[1/4] Loading documents from documents.pkl ...")

    if not os.path.exists(PICKLE_PATH):
        print(f"  [FAIL] File not found: '{PICKLE_PATH}'")
        print("  Run  python ingest.py  first to generate documents.pkl.")
        return

    try:
        with open(PICKLE_PATH, "rb") as f:
            all_docs = pickle.load(f)
        print(f"  Loaded {len(all_docs)} documents.")
    except Exception as e:
        print(f"  [FAIL] Error loading pickle: {e}")
        return

    # ------------------------------------------------------------------
    # 2. Initialise HuggingFace embeddings
    # ------------------------------------------------------------------
    print(f"\n[2/4] Initialising embedding model: {EMBEDDING_MODEL} ...")

    try:
        embeddings = HuggingFaceEmbeddings(
            model_name=EMBEDDING_MODEL,
            model_kwargs={"device": "cpu"},
            encode_kwargs={"normalize_embeddings": True},  # bge models recommend normalisation
        )
        # Probe the embedding dimension with a dummy query
        sample_vector = embeddings.embed_query("hello")
        embed_dim = len(sample_vector)
        print(f"  Model loaded. Embedding dimension: {embed_dim}")
    except Exception as e:
        print(f"  [FAIL] Error loading embedding model: {e}")
        return

    # ------------------------------------------------------------------
    # 3. Build FAISS vector store
    # ------------------------------------------------------------------
    print(f"\n[3/4] Building FAISS index over {len(all_docs)} documents ...")

    try:
        start_time = time.time()
        vector_store = FAISS.from_documents(all_docs, embeddings)
        elapsed = time.time() - start_time
        print(f"  FAISS index built in {elapsed:.2f}s.")
    except Exception as e:
        print(f"  [FAIL] Error building FAISS index: {e}")
        return

    # ------------------------------------------------------------------
    # 4. Save FAISS index to disk
    # ------------------------------------------------------------------
    print(f"\n[4/4] Saving FAISS index to '{FAISS_INDEX_DIR}' ...")

    try:
        vector_store.save_local(FAISS_INDEX_DIR)
        print(f"  [OK] Index saved successfully.")
    except Exception as e:
        print(f"  [FAIL] Error saving index: {e}")
        return

    # ------------------------------------------------------------------
    # Summary
    # ------------------------------------------------------------------
    print("\n" + "=" * 60)
    print("  Indexing Summary")
    print("=" * 60)
    print(f"\n  Total documents indexed : {len(all_docs)}")
    print(f"  Embedding dimension     : {embed_dim}")
    print(f"  Index location          : {FAISS_INDEX_DIR}")

    # ------------------------------------------------------------------
    # Test query
    # ------------------------------------------------------------------
    print("\n" + "=" * 60)
    print("  Test Query")
    print("=" * 60)
    print(f"\n  Query: \"{TEST_QUERY}\"")
    print(f"  Top-{TOP_K} results:\n")

    try:
        results = vector_store.similarity_search(TEST_QUERY, k=TOP_K)
        for i, doc in enumerate(results, 1):
            source = doc.metadata.get("source", "N/A")
            roles = doc.metadata.get("roles", [])
            # Truncate long text for display
            text_preview = doc.page_content[:300].replace("\n", " ")
            if len(doc.page_content) > 300:
                text_preview += " ..."

            print(f"  --- Result {i} ---")
            print(f"  Source : {source}")
            print(f"  Roles  : {roles}")
            print(f"  Text   : {text_preview}")
            print()
    except Exception as e:
        print(f"  [FAIL] Error during test query: {e}")

    print("=" * 60)
    print("  Done.")
    print("=" * 60)


if __name__ == "__main__":
    main()

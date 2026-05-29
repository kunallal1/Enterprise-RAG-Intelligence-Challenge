"""
query.py — Role-Based Access Control Semantic Search
======================================================
Loads the FAISS index and HuggingFace embedding model.
Prompts the user for their role and a question.
Retrieves the top 5 relevant documents authorized for that role.
Uses the Gemini API to generate an answer based ONLY on the retrieved context.

Usage:
    set GEMINI_API_KEY=<your_api_key>
    python query.py
"""

import os
import sys

from langchain_community.vectorstores import FAISS
from langchain_huggingface import HuggingFaceEmbeddings
from google import genai

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
FAISS_INDEX_DIR = os.path.join(BASE_DIR, "faiss_index")
EMBEDDING_MODEL = "BAAI/bge-small-en-v1.5"

VALID_ROLES = {
    "HR_MANAGER",
    "FINANCE_MANAGER",
    "IT_ADMIN",
    "SECURITY_MANAGER",
    "COMPLIANCE_MANAGER",
}

# ---------------------------------------------------------------------------
# Main Application
# ---------------------------------------------------------------------------

def main():
    # 1. Ask user for role and question
    print("=" * 60)
    print("  Enterprise RBAC Query System")
    print("=" * 60)
    
    role = input("\nEnter role: ").strip()
    if role not in VALID_ROLES:
        print(f"\n[FAIL] Invalid role. Valid roles are: {', '.join(VALID_ROLES)}")
        sys.exit(1)
        
    question = input("Enter question: ").strip()
    if not question:
        print("\n[FAIL] Question cannot be empty.")
        sys.exit(1)

    # 2. Check Gemini API key
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        print("\n[FAIL] GEMINI_API_KEY environment variable not set.")
        print("Please set it before running this script.")
        sys.exit(1)
        
    client = genai.Client()

    # 3. Load embedding model & FAISS index
    print("\nLoading embeddings and FAISS index...")
    try:
        embeddings = HuggingFaceEmbeddings(
            model_name=EMBEDDING_MODEL,
            model_kwargs={"device": "cpu"},
            encode_kwargs={"normalize_embeddings": True},
        )
        
        vector_store = FAISS.load_local(
            FAISS_INDEX_DIR, 
            embeddings,
            allow_dangerous_deserialization=True  # Required for trusted local files in LangChain FAISS
        )
    except Exception as e:
        print(f"[FAIL] Error loading index or embeddings: {e}")
        sys.exit(1)

    # 4. Implement RBAC filtering & retrieve top 5 documents
    # In LangChain's FAISS, filter can be a callable that takes the metadata dictionary
    def rbac_filter(metadata: dict) -> bool:
        return role in metadata.get("roles", [])

    print(f"\nSearching for authorized documents for role: {role} ...")
    try:
        retrieved_docs = vector_store.similarity_search(
            question, 
            k=5, 
            filter=rbac_filter
        )
    except Exception as e:
        print(f"[FAIL] Error during similarity search: {e}")
        sys.exit(1)

    if not retrieved_docs:
        print("\nAccess denied or no authorized information available.")
        sys.exit(0)

    # 5. Display retrieved documents
    print("\n" + "-" * 40)
    print("  Retrieved Context")
    print("-" * 40)
    
    context_texts = []
    sources_set = set()
    
    for i, doc in enumerate(retrieved_docs, 1):
        source = doc.metadata.get("source", "Unknown")
        allowed_roles = doc.metadata.get("roles", [])
        content = doc.page_content.strip()
        
        sources_set.add(source)
        context_texts.append(f"Document {i} [Source: {source}]:\n{content}")
        
        print(f"\n[Document {i}]")
        print(f"Source: {source}")
        print(f"Allowed Roles: {allowed_roles}")
        
        # Print a preview of the content
        content_preview = content[:200].replace("\n", " ") + ("..." if len(content) > 200 else "")
        print(f"Retrieved Context: {content_preview}")

    # 6. Generate answer using Gemini API
    print("\n" + "-" * 40)
    print("  Generating Answer with Gemini")
    print("-" * 40)
    
    # Combine context
    full_context = "\n\n".join(context_texts)
    
    prompt = f"""You are an enterprise assistant.

Answer ONLY using retrieved context.
If information is unavailable say:
"I could not find authorized evidence."
Always provide sources.

Output format:
Answer:
...

Sources:
...

--- RETRIEVED CONTEXT ---
{full_context}

--- QUESTION ---
{question}
"""

    try:
        # Using gemini-2.5-flash which is the modern fast QA model
        response = client.models.generate_content(
            model='gemini-2.5-flash',
            contents=prompt,
        )
        
        print("\n" + response.text.strip())
        
    except Exception as e:
        print(f"\n[FAIL] Error generating answer from Gemini API: {e}")

if __name__ == "__main__":
    main()

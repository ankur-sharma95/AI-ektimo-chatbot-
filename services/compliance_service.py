import os
from prompts.ektimo_knowledge import EKTIMO_SYSTEM_PROMPT
from services.llm_client import chat_completion

CHROMA_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "chroma")

_vectorstore = None


def get_vectorstore():
    """Load ChromaDB vector store (lazy load)."""
    global _vectorstore
    if _vectorstore is not None:
        return _vectorstore

    if not os.path.exists(CHROMA_DIR):
        return None

    try:
        from langchain_community.vectorstores import Chroma
        from langchain_community.embeddings import HuggingFaceEmbeddings

        embeddings = HuggingFaceEmbeddings(
            model_name="all-MiniLM-L6-v2",
            model_kwargs={"device": "cpu"}
        )
        _vectorstore = Chroma(
            persist_directory=CHROMA_DIR,
            embedding_function=embeddings
        )
        return _vectorstore
    except Exception as e:
        print(f"Vector store load error: {e}")
        return None


def get_rag_context(query: str, k: int = 4) -> str:
    """Retrieve relevant chunks from vector store."""
    vs = get_vectorstore()
    if vs is None:
        return ""

    try:
        docs = vs.similarity_search(query, k=k)
        context_parts = []
        for doc in docs:
            source = doc.metadata.get("source", "Ektimo capability document")
            context_parts.append(f"[From {source}]\n{doc.page_content}")
        return "\n\n".join(context_parts)
    except Exception as e:
        print(f"RAG retrieval error: {e}")
        return ""


def handle_regulatory_compliance(user_message: str, chat_history: list) -> str:
    """Handle regulatory method and compliance questions using RAG."""

    # Try to get relevant context from PDFs
    rag_context = get_rag_context(user_message)

    if rag_context:
        context_section = f"""
RELEVANT INFORMATION FROM EKTIMO'S TECHNICAL DOCUMENTS:
{rag_context}

Use the above information to answer the question accurately.
"""
    else:
        context_section = """
Note: PDF documents are not yet loaded. Answer using the regulatory knowledge in your system prompt.
Run 'python scripts/ingest_pdfs.py' to enable full PDF-based RAG.
"""

    system = f"""{EKTIMO_SYSTEM_PROMPT}

{context_section}

Your task: Answer regulatory compliance and EPA method questions accurately.

GUIDELINES:
- Always cite the specific method code (e.g., USEPA Method 5, AS 3580.9.6, NSW EPA TM-15)
- Mention which state's requirements apply when state-specific
- If Ektimo is accredited for that method, mention it
- Be precise and technical — your audience is environmental engineers and compliance officers
- If multiple methods apply, list them all
- Always mention Ektimo can help with testing using these methods
- Keep response concise but complete — under 300 words
"""

    messages = [{"role": "system", "content": system}]

    for turn in chat_history[-6:]:
        messages.append({"role": turn["role"], "content": turn["content"]})

    messages.append({"role": "user", "content": user_message})

    return chat_completion(messages=messages, temperature=0.2, max_tokens=700)

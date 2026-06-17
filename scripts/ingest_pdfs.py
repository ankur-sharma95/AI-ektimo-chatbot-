import os
import sys
import requests

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

PDF_URLS = {
    "stack_emission": "https://ektimo.com.au/wp-content/uploads/2025/03/Technical-capability-STACK-SOURCE-Emission-Monitoring-250301.pdf",
    "cems": "https://ektimo.com.au/wp-content/uploads/2025/03/Technical-capability-CEMS-250301.pdf",
    "aaqms": "https://ektimo.com.au/wp-content/uploads/2025/03/Technical-capability-AAQMS-250301.pdf",
    "odour": "https://ektimo.com.au/wp-content/uploads/2025/03/Technical-capability-ODOUR-250301.pdf",
    "lab": "https://ektimo.com.au/wp-content/uploads/2025/03/Technical-capability-LAB-250301.pdf",
    "capability_statement": "https://ektimo.com.au/wp-content/uploads/2025/03/Capability-Statement-250301.pdf"
}

DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")
CHROMA_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "chroma")


def download_pdfs():
    """Download Ektimo PDFs to local data directory."""
    os.makedirs(DATA_DIR, exist_ok=True)
    downloaded = []

    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
    }

    for name, url in PDF_URLS.items():
        filepath = os.path.join(DATA_DIR, f"{name}.pdf")
        if os.path.exists(filepath):
            print(f"  ✓ Already exists: {name}.pdf")
            downloaded.append(filepath)
            continue

        print(f"  Downloading {name}.pdf...")
        try:
            resp = requests.get(url, headers=headers, timeout=30)
            resp.raise_for_status()
            with open(filepath, "wb") as f:
                f.write(resp.content)
            print(f"  ✓ Saved {name}.pdf ({len(resp.content)//1024}KB)")
            downloaded.append(filepath)
        except Exception as e:
            print(f"  ✗ Failed to download {name}: {e}")

    return downloaded


def build_vector_store(pdf_paths: list):
    """Build ChromaDB vector store from PDFs."""
    try:
        from langchain_community.document_loaders import PyPDFLoader
        from langchain.text_splitter import RecursiveCharacterTextSplitter
        from langchain_community.vectorstores import Chroma
        from langchain_community.embeddings import HuggingFaceEmbeddings

        print("\n  Loading PDFs and building vector store...")
        os.makedirs(CHROMA_DIR, exist_ok=True)

        all_docs = []
        for pdf_path in pdf_paths:
            if os.path.exists(pdf_path):
                try:
                    loader = PyPDFLoader(pdf_path)
                    docs = loader.load()
                    # Add source metadata
                    for doc in docs:
                        doc.metadata["source"] = os.path.basename(pdf_path)
                    all_docs.extend(docs)
                    print(f"  ✓ Loaded {os.path.basename(pdf_path)} ({len(docs)} pages)")
                except Exception as e:
                    print(f"  ✗ Could not load {pdf_path}: {e}")

        if not all_docs:
            print("  No PDF documents loaded — vector store skipped")
            return None

        # Split into chunks
        splitter = RecursiveCharacterTextSplitter(
            chunk_size=1000,
            chunk_overlap=200,
            length_function=len
        )
        chunks = splitter.split_documents(all_docs)
        print(f"  Created {len(chunks)} text chunks")

        # Build embeddings + vector store
        print("  Building embeddings (this may take a few minutes on first run)...")
        embeddings = HuggingFaceEmbeddings(
            model_name="all-MiniLM-L6-v2",
            model_kwargs={"device": "cpu"}
        )

        vectorstore = Chroma.from_documents(
            documents=chunks,
            embedding=embeddings,
            persist_directory=CHROMA_DIR
        )
        vectorstore.persist()
        print(f"  ✅ Vector store built and saved to {CHROMA_DIR}")
        return vectorstore

    except Exception as e:
        print(f"  ✗ Vector store build failed: {e}")
        return None


def run_ingestion():
    print(f"\n{'='*50}")
    print("EKTIMO PDF INGESTION")
    print(f"{'='*50}")

    print("\nStep 1: Downloading PDFs...")
    pdf_paths = download_pdfs()

    print(f"\nStep 2: Building vector store from {len(pdf_paths)} PDFs...")
    build_vector_store(pdf_paths)

    print("\n✅ Ingestion complete!")


if __name__ == "__main__":
    run_ingestion()

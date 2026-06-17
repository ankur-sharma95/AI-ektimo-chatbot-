#!/usr/bin/env python3
"""
Ektimo AI Assistant — One-time Setup Script
Run this ONCE before starting the server.
"""

import os
import sys
import subprocess

BASE_DIR = os.path.dirname(os.path.abspath(__file__))


def check_env():
    print("\n[1/3] Checking .env file...")
    env_path = os.path.join(BASE_DIR, ".env")
    if not os.path.exists(env_path):
        print("  ✗ .env file not found!")
        print("  Create a .env file with: GROQ_API_KEY=your_key_here")
        sys.exit(1)

    with open(env_path) as f:
        content = f.read()

    if "your_groq_api_key_here" in content or "GROQ_API_KEY=" not in content:
        print("  ✗ GROQ_API_KEY not set in .env file!")
        print("  Edit .env and add your Groq API key.")
        sys.exit(1)

    print("  ✓ .env file looks good")


def run_product_scraper():
    print("\n[2/3] Scraping Ektimo product catalogue...")
    print("  This will scrape 26 pages (~400 products) — takes ~2 minutes")

    scraper_path = os.path.join(BASE_DIR, "scripts", "scrape_products.py")
    result = subprocess.run(
        [sys.executable, scraper_path],
        cwd=BASE_DIR,
        capture_output=False
    )
    if result.returncode != 0:
        print("  ⚠ Product scraper had issues — continuing anyway")
    else:
        print("  ✓ Product catalogue scraped")


def run_pdf_ingestion():
    print("\n[3/3] Downloading Ektimo PDFs and building RAG vector store...")
    print("  This downloads 6 PDFs and builds embeddings — takes ~5 minutes on first run")

    ingest_path = os.path.join(BASE_DIR, "scripts", "ingest_pdfs.py")
    result = subprocess.run(
        [sys.executable, ingest_path],
        cwd=BASE_DIR,
        capture_output=False
    )
    if result.returncode != 0:
        print("  ⚠ PDF ingestion had issues — chatbot will still work without RAG")
    else:
        print("  ✓ Vector store built")


def main():
    print("=" * 55)
    print("  EKTIMO AI ASSISTANT — SETUP")
    print("=" * 55)

    check_env()
    run_product_scraper()
    run_pdf_ingestion()

    print("\n" + "=" * 55)
    print("  ✅ SETUP COMPLETE!")
    print("=" * 55)
    print("\nTo start the server, run:")
    print("  python main.py")
    print("\nThen open:")
    print("  Chat UI:     http://localhost:8000/")
    print("  Widget Demo: http://localhost:8000/widget")
    print("  API Docs:    http://localhost:8000/docs")
    print("  Health:      http://localhost:8000/api/health\n")


if __name__ == "__main__":
    main()

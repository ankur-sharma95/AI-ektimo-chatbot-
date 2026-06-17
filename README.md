# 🌿 Ektimo AI Assistant

AI-powered chatbot for [ektimo.com.au](https://ektimo.com.au) — handles 6 features in one unified widget.

**Stack:** FastAPI + Groq (LLaMA 3.3 70B) + ChromaDB (RAG) + SQLite (products) + HTMX

---

## Features

| # | Feature | How It Works |
|---|---------|-------------|
| 1 | **General FAQ** | Answers any question about Ektimo using built-in knowledge base |
| 2 | **Contact Form Pre-fill** | Collects user details conversationally → ready to submit |
| 3 | **Service Recommender** | Asks about industry/state/need → recommends right service |
| 4 | **Regulatory Compliance (RAG)** | Searches Ektimo PDFs + EPA methods → exact method codes |
| 5 | **Product Finder** | Searches 400+ product catalogue → matching products with links |
| 6 | **Lab Test Selector** | Maps source type + regulation → correct analytes + methods |

---

## Quick Start

### 1. Add your Groq API key
```bash
# Edit .env file
GROQ_API_KEY=gsk_your_actual_key_here
```
Get a free key at: https://console.groq.com

### 2. Install dependencies
```bash
pip install -r requirements.txt
```

### 3. Run setup (one time only)
```bash
python setup.py
```
This will:
- Scrape the Ektimo product catalogue (26 pages, ~400 products → SQLite)
- Download Ektimo's 6 technical PDFs
- Build ChromaDB vector store for RAG

Takes ~5-7 minutes on first run.

### 4. Start the server
```bash
python main.py
```

### 5. Open in browser
```
Chat UI:      http://localhost:8000/
Widget Demo:  http://localhost:8000/widget
API Docs:     http://localhost:8000/docs
Health Check: http://localhost:8000/api/health
```

---

## Project Structure

```
ektimo-chatbot/
├── main.py                        # FastAPI app entry point
├── database.py                    # SQLite DB models (products)
├── setup.py                       # One-time setup script
├── requirements.txt
├── .env                           # GROQ_API_KEY goes here
│
├── routes/
│   └── chat.py                    # POST /api/chat — main endpoint
│
├── services/
│   ├── llm_client.py              # Groq client + intent classifier
│   ├── faq_service.py             # Feature 1: General FAQ
│   ├── contact_service.py         # Feature 2: Contact form pre-fill
│   ├── service_recommender.py     # Feature 3: Service recommender
│   ├── compliance_service.py      # Feature 4: Regulatory RAG
│   ├── product_service.py         # Feature 5: Product finder
│   └── lab_service.py             # Feature 6: Lab test selector
│
├── prompts/
│   └── ektimo_knowledge.py        # Full Ektimo knowledge base + intent prompt
│
├── scripts/
│   ├── scrape_products.py         # Scrapes 400+ products → SQLite
│   └── ingest_pdfs.py             # Downloads PDFs → ChromaDB
│
├── templates/
│   └── index.html                 # HTMX chat UI
│
├── static/
│   └── widget.js                  # Embeddable widget for WordPress
│
└── data/                          # Auto-created by setup
    ├── *.pdf                      # Downloaded Ektimo PDFs
    └── chroma/                    # ChromaDB vector store
```

---

## Embedding on Ektimo's WordPress Site

Add ONE line before `</body>` in the WordPress theme:

```html
<script>
    window.EKTIMO_CHATBOT_URL = "https://your-server.com";
</script>
<script src="https://your-server.com/static/widget.js"></script>
```

The chat bubble appears bottom-right. No other changes needed.

---

## API Reference

### POST /api/chat
```json
{
  "message": "What method do I need for SO2 testing in NSW?",
  "chat_history": [
    {"role": "user", "content": "previous message"},
    {"role": "assistant", "content": "previous response"}
  ]
}
```

Response:
```json
{
  "response": "For SO2 stack testing in NSW, you need...",
  "intent": "regulatory_compliance",
  "form_data": null
}
```

When contact form is complete:
```json
{
  "response": "Thank you! Your enquiry is ready to submit.",
  "intent": "contact_prefill",
  "form_data": {
    "name": "John Smith",
    "company": "Acme Mining",
    "email": "john@acme.com",
    "phone": "0412345678",
    "state": "WA",
    "enquiry_type": "Stack Emission Monitoring",
    "message": "Need annual stack testing for our copper smelter"
  }
}
```

### GET /api/health
```json
{
  "status": "ok",
  "rag_ready": true,
  "products_in_db": 387
}
```

---

## Deployment (Production)

### PM2 + Uvicorn (your existing setup)
```bash
pm2 start "uvicorn main:app --host 0.0.0.0 --port 8000" --name ektimo-chatbot
pm2 save
```

### Nginx config
```nginx
location /ektimo-chat/ {
    proxy_pass http://localhost:8000/;
    proxy_set_header Host $host;
    proxy_set_header X-Real-IP $remote_addr;
}
```

### Update CORS in main.py for production:
```python
allow_origins=["https://ektimo.com.au", "https://www.ektimo.com.au"]
```

---

## Re-running Individual Scripts

```bash
# Re-scrape products only
python scripts/scrape_products.py

# Re-ingest PDFs only (if Ektimo updates their capability docs)
python scripts/ingest_pdfs.py

# Check health
curl http://localhost:8000/api/health
```

---

## Tech Stack

| Layer | Technology |
|-------|-----------|
| LLM | Groq + LLaMA 3.3 70B (fast responses) |
| Intent Classification | Groq + LLaMA 3.1 8B (lightweight) |
| Backend | FastAPI (Python) |
| RAG Vector Store | ChromaDB (local, no cost) |
| Embeddings | sentence-transformers/all-MiniLM-L6-v2 |
| Product Database | SQLite via SQLAlchemy |
| Web Scraper | BeautifulSoup4 |
| Frontend | HTMX + Vanilla JS |
| Deployment | PM2 + Uvicorn + Nginx |

---

Built by Dotsquares for Ektimo — ektimo.com.au

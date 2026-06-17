import os
from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv

load_dotenv()

# Init DB on startup
from database import init_db
init_db()

from routes.chat import router as chat_router

app = FastAPI(
    title="Ektimo AI Assistant",
    description="AI-powered chatbot for ektimo.com.au",
    version="1.0.0"
)

# ── CORS (allow Ektimo website to call this API) ──
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "https://ektimo.com.au",
        "https://www.ektimo.com.au",
        "http://localhost:8000",
        "http://localhost:3000",
        "*"  # Remove in production, restrict to ektimo.com.au
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── STATIC FILES ──
app.mount("/static", StaticFiles(directory="static"), name="static")

# ── TEMPLATES ──
templates = Jinja2Templates(directory="templates")

# ── ROUTES ──
app.include_router(chat_router, prefix="/api")


@app.get("/")
async def index(request: Request):
    """Serve the chat UI."""
    return templates.TemplateResponse("index.html", {"request": request})


@app.get("/widget")
async def widget_page(request: Request):
    """Serve a demo page showing the embedded widget."""
    html = """
    <!DOCTYPE html>
    <html>
    <head>
        <title>Ektimo Widget Demo</title>
        <style>
            body { font-family: sans-serif; padding: 40px; background: #f5f5f5; }
            h1 { color: #1a3a5c; }
            p { color: #555; max-width: 600px; line-height: 1.6; }
            .code-block {
                background: #1e293b; color: #e2e8f0; padding: 16px 20px;
                border-radius: 8px; font-family: monospace; font-size: 14px;
                margin: 20px 0; max-width: 600px;
            }
        </style>
    </head>
    <body>
        <h1>🌿 Ektimo AI Widget Demo</h1>
        <p>This page demonstrates the embeddable chat widget. The chat bubble appears in the bottom-right corner.</p>
        <p>To embed on the Ektimo WordPress website, add this single line before the closing &lt;/body&gt; tag:</p>
        <div class="code-block">
            &lt;script src="https://your-server.com/static/widget.js"&gt;&lt;/script&gt;
        </div>
        <p>That's it! The widget loads automatically with no further configuration needed.</p>

        <!-- Load the widget -->
        <script>
            window.EKTIMO_CHATBOT_URL = window.location.origin;
        </script>
        <script src="/static/widget.js"></script>
    </body>
    </html>
    """
    from fastapi.responses import HTMLResponse
    return HTMLResponse(html)


if __name__ == "__main__":
    import uvicorn
    host = os.getenv("APP_HOST", "0.0.0.0")
    port = int(os.getenv("APP_PORT", 8000))
    print(f"\n{'='*50}")
    print("🌿 EKTIMO AI ASSISTANT")
    print(f"{'='*50}")
    print(f"▶ Chat UI:     http://localhost:{port}/")
    print(f"▶ Widget Demo: http://localhost:{port}/widget")
    print(f"▶ API Health:  http://localhost:{port}/api/health")
    print(f"▶ API Docs:    http://localhost:{port}/docs")
    print(f"{'='*50}\n")
    uvicorn.run("main:app", host=host, port=port, reload=True)

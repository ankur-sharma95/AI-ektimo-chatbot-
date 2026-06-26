/**
 * Ektimo AI Assistant — Embeddable Widget
 * Drop this script tag into any webpage:
 * <script src="https://ai-ektimo-chatbot.onrender.com/static/widget.js"></script>
 */

(function () {
    const CHATBOT_URL = window.EKTIMO_CHATBOT_URL || "https://ai-ektimo-chatbot.onrender.com";

    // ── INJECT STYLES ──
    const style = document.createElement("style");
    style.textContent = `
        #ektimo-chat-bubble {
            position: fixed;
            bottom: 28px;
            right: 28px;
            width: 60px;
            height: 60px;
            background: linear-gradient(135deg, #1a3a5c, #0d6efd);
            border-radius: 50%;
            cursor: pointer;
            box-shadow: 0 4px 20px rgba(13,110,253,0.4);
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 26px;
            z-index: 99998;
            transition: transform 0.2s;
            border: none;
            color: white;
        }
        #ektimo-chat-bubble:hover { transform: scale(1.1); }
        #ektimo-chat-bubble .notif-dot {
            position: absolute;
            top: 4px; right: 4px;
            width: 12px; height: 12px;
            background: #f87171;
            border-radius: 50%;
            border: 2px solid white;
        }
        #ektimo-chat-window {
            position: fixed;
            bottom: 100px;
            right: 28px;
            width: 420px;
            height: 620px;
            border-radius: 16px;
            box-shadow: 0 12px 50px rgba(0,0,0,0.18);
            overflow: hidden;
            z-index: 99999;
            display: none;
            border: 1px solid #e2e8f0;
            background: white;
            transition: opacity 0.2s, transform 0.2s;
            transform-origin: bottom right;
        }
        #ektimo-chat-window.open {
            display: block;
            animation: slideUp 0.25s ease;
        }
        @keyframes slideUp {
            from { opacity: 0; transform: scale(0.9) translateY(20px); }
            to   { opacity: 1; transform: scale(1) translateY(0); }
        }
        #ektimo-chat-window iframe {
            width: 100%;
            height: 100%;
            border: none;
        }
        #ektimo-close-btn {
            position: absolute;
            top: 14px; right: 14px;
            background: rgba(255,255,255,0.2);
            border: none;
            color: white;
            width: 28px; height: 28px;
            border-radius: 50%;
            cursor: pointer;
            font-size: 16px;
            z-index: 100000;
            display: flex;
            align-items: center;
            justify-content: center;
            line-height: 1;
        }
        #ektimo-close-btn:hover { background: rgba(255,255,255,0.35); }
        @media (max-width: 480px) {
            #ektimo-chat-window {
                width: calc(100vw - 20px);
                height: 85vh;
                bottom: 90px;
                right: 10px;
            }
        }
    `;
    document.head.appendChild(style);

    // ── CHAT BUBBLE ──
    const bubble = document.createElement("button");
    bubble.id = "ektimo-chat-bubble";
    bubble.innerHTML = `🌿<span class="notif-dot"></span>`;
    bubble.title = "Chat with Ektimo AI";
    document.body.appendChild(bubble);

    // ── CHAT WINDOW ──
    const chatWindow = document.createElement("div");
    chatWindow.id = "ektimo-chat-window";

    const closeBtn = document.createElement("button");
    closeBtn.id = "ektimo-close-btn";
    closeBtn.innerHTML = "✕";
    closeBtn.title = "Close";

    const iframe = document.createElement("iframe");
    iframe.src = CHATBOT_URL;
    iframe.title = "Ektimo AI Assistant";
    iframe.loading = "lazy";

    chatWindow.appendChild(closeBtn);
    chatWindow.appendChild(iframe);
    document.body.appendChild(chatWindow);

    // ── TOGGLE ──
    let isOpen = false;

    bubble.addEventListener("click", () => {
        isOpen = !isOpen;
        chatWindow.className = isOpen ? "open" : "";
        bubble.innerHTML = isOpen ? "✕" : `🌿<span class="notif-dot" style="display:none"></span>`;
        if (isOpen) {
            // Remove notification dot once opened
            const dot = bubble.querySelector(".notif-dot");
            if (dot) dot.style.display = "none";
        }
    });

    closeBtn.addEventListener("click", () => {
        isOpen = false;
        chatWindow.className = "";
        bubble.innerHTML = `🌿`;
    });

    console.log("✅ Ektimo AI Widget loaded — powered by ektimo.com.au");
})();

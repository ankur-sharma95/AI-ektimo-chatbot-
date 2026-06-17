from prompts.ektimo_knowledge import EKTIMO_SYSTEM_PROMPT
from services.llm_client import chat_completion


def handle_faq(user_message: str, chat_history: list) -> str:
    """Handle general FAQ questions about Ektimo."""

    system = f"""{EKTIMO_SYSTEM_PROMPT}

You are answering general questions about Ektimo.
Be concise, helpful, and professional.
If asked about contact details, always provide: Phone 1300 364 005, Email info@ektimo.com.au
If you are unsure, direct them to contact Ektimo directly.
Format responses cleanly — use bullet points only when listing multiple items.
Keep responses under 200 words unless detail is genuinely needed.
"""

    messages = [{"role": "system", "content": system}]

    # Add chat history (last 6 turns)
    for turn in chat_history[-6:]:
        messages.append({"role": turn["role"], "content": turn["content"]})

    messages.append({"role": "user", "content": user_message})

    return chat_completion(messages=messages, temperature=0.5, max_tokens=512)


def handle_greeting(user_message: str) -> str:
    """Handle greeting messages."""
    return (
        "Hi there! 👋 I'm the Ektimo AI Assistant.\n\n"
        "I can help you with:\n"
        "• **Services** — stack testing, CEMS, ambient monitoring, odour, lab analysis\n"
        "• **Regulations** — EPA methods, AS standards, state compliance requirements\n"
        "• **Products** — find the right monitoring equipment to buy or rent\n"
        "• **Lab Tests** — select the right analytical tests for your needs\n"
        "• **General** — anything about Ektimo, our sectors, locations, or accreditations\n\n"
        "What can I help you with today?"
    )

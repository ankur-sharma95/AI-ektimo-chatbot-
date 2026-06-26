from fastapi import APIRouter
from pydantic import BaseModel
from typing import Optional

from services.llm_client import classify_intent
from services.faq_service import handle_faq, handle_greeting
from services.service_recommender import handle_service_recommender
from services.contact_service import handle_contact_prefill
from services.compliance_service import handle_regulatory_compliance
from services.product_service import handle_product_finder
from services.lab_service import handle_lab_test_selector

router = APIRouter()


class ChatRequest(BaseModel):
    message: str
    chat_history: Optional[list] = []
    active_intent: Optional[str] = None  # frontend tracks and sends this back


class ChatResponse(BaseModel):
    response: str
    intent: str
    form_data: Optional[dict] = None


def is_contact_flow_active(chat_history: list) -> bool:
    """
    Check if we're in the middle of a contact form collection.
    Look at last bot message — if it was asking for contact details, stay in contact mode.
    """
    collecting_keywords = [
        "name", "company", "email", "phone", "state",
        "enquiry", "describe", "tell me your", "could you provide",
        "what type of", "which state", "contact details",
        "help you with your enquiry", "get started"
    ]
    # Check last 4 history items for contact flow signals
    for turn in reversed(chat_history[-4:]):
        if turn.get("role") == "assistant":
            content = turn.get("content", "").lower()
            if any(kw in content for kw in collecting_keywords):
                return True
    return False


@router.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """Main chat endpoint — detects intent and routes to correct handler."""

    message = request.message.strip()
    history = request.chat_history or []
    active_intent = request.active_intent or ""

    if not message:
        return ChatResponse(
            response="Please type a message and I'll be happy to help!",
            intent="general_faq"
        )

    # If frontend says we are in contact flow OR history shows contact collection
    # — stay in contact mode regardless of what classifier says
    if active_intent == "contact_prefill" or is_contact_flow_active(history):
        result = handle_contact_prefill(message, history)
        response = result.get("response", "")
        form_data = result.get("form_data") if result.get("status") == "complete" else None
        # Once complete, clear active intent by returning general_faq
        intent = "general_faq" if result.get("status") == "complete" else "contact_prefill"
        return ChatResponse(response=response, intent=intent, form_data=form_data)

    # Detect intent fresh for all other messages
    intent = classify_intent(message)

    form_data = None
    response = ""

    if intent == "out_of_scope":
        response = (
            "I can only help with Ektimo's environmental monitoring services, "
            "products, lab testing, and compliance. What can I help you with?"
        )

    elif intent == "greeting":
        response = handle_greeting(message)

    elif intent == "service_recommender":
        response = handle_service_recommender(message, history)

    elif intent == "contact_prefill":
        result = handle_contact_prefill(message, history)
        response = result.get("response", "")
        form_data = result.get("form_data") if result.get("status") == "complete" else None
        if result.get("status") != "complete":
            intent = "contact_prefill"  # keep intent sticky

    elif intent == "regulatory_compliance":
        response = handle_regulatory_compliance(message, history)

    elif intent == "product_finder":
        response = handle_product_finder(message, history)

    elif intent == "lab_test_selector":
        response = handle_lab_test_selector(message, history)

    else:  # general_faq (default)
        response = handle_faq(message, history)

    return ChatResponse(
        response=response,
        intent=intent,
        form_data=form_data
    )


@router.get("/health")
async def health():
    """Health check endpoint."""
    from services.product_service import get_product_count
    import os

    chroma_ready = os.path.exists(
        os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "chroma")
    )
    product_count = get_product_count()

    return {
        "status": "ok",
        "rag_ready": chroma_ready,
        "products_in_db": product_count
    }
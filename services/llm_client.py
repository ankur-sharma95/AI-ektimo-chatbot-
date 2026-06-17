import os
from groq import Groq
from dotenv import load_dotenv

load_dotenv()

_client = None


def get_groq_client() -> Groq:
    global _client
    if _client is None:
        api_key = os.getenv("GROQ_API_KEY")
        if not api_key:
            raise ValueError("GROQ_API_KEY not found in .env file")
        _client = Groq(api_key=api_key)
    return _client


def chat_completion(
    messages: list,
    model: str = "llama-3.3-70b-versatile",
    temperature: float = 0.7,
    max_tokens: int = 1024,
    stream: bool = False
):
    """Call Groq chat completion."""
    client = get_groq_client()
    response = client.chat.completions.create(
        model=model,
        messages=messages,
        temperature=temperature,
        max_tokens=max_tokens,
        stream=stream
    )
    if stream:
        return response
    return response.choices[0].message.content


def classify_intent(message: str) -> str:
    """Classify user message intent using fast model."""
    from prompts.ektimo_knowledge import INTENT_CLASSIFIER_PROMPT

    prompt = INTENT_CLASSIFIER_PROMPT.format(message=message)
    result = chat_completion(
        messages=[{"role": "user", "content": prompt}],
        model="llama-3.1-8b-instant",  # Fast small model for classification
        temperature=0.1,
        max_tokens=20
    )
    intent = result.strip().lower().replace(".", "").replace("_", "_")

    valid_intents = [
        "general_faq", "service_recommender", "contact_prefill",
        "regulatory_compliance", "product_finder", "lab_test_selector", "greeting"
    ]
    return intent if intent in valid_intents else "general_faq"

import os
from dotenv import load_dotenv

load_dotenv()

# Provider toggle: "groq" (POC default) or "azure" (production)
LLM_PROVIDER = os.getenv("LLM_PROVIDER", "groq").lower()

_client = None

# Map logical model tiers -> concrete model/deployment per provider.
# Handlers keep passing Groq model names; we translate when on Azure.
_GROQ_FAST = "llama-3.1-8b-instant"
_GROQ_MAIN = "llama-3.3-70b-versatile"


def get_client():
    """Return a cached provider client (Groq or Azure OpenAI)."""
    global _client
    if _client is not None:
        return _client

    if LLM_PROVIDER == "azure":
        from openai import AzureOpenAI
        endpoint = os.getenv("AZURE_OPENAI_ENDPOINT")
        api_key = os.getenv("AZURE_OPENAI_API_KEY")
        api_version = os.getenv("AZURE_OPENAI_API_VERSION", "2024-10-21")
        if not (endpoint and api_key):
            raise ValueError(
                "Azure selected but AZURE_OPENAI_ENDPOINT / AZURE_OPENAI_API_KEY missing"
            )
        _client = AzureOpenAI(
            azure_endpoint=endpoint,
            api_key=api_key,
            api_version=api_version,
        )
    else:  # groq
        from groq import Groq
        api_key = os.getenv("GROQ_API_KEY")
        if not api_key:
            raise ValueError("GROQ_API_KEY not found in environment")
        _client = Groq(api_key=api_key)

    return _client


def _resolve_model(model: str) -> str:
    """
    On Azure, translate a Groq model name to the matching Azure deployment.
    On Groq, return the model name unchanged.
    """
    if LLM_PROVIDER != "azure":
        return model

    # Fast/small tier (intent classification) vs main tier (answers)
    if model == _GROQ_FAST:
        return os.getenv("AZURE_OPENAI_DEPLOYMENT_FAST", "gpt-4o-mini")
    return os.getenv("AZURE_OPENAI_DEPLOYMENT_MAIN", "gpt-4o")


def chat_completion(
    messages: list,
    model: str = _GROQ_MAIN,
    temperature: float = 0.7,
    max_tokens: int = 1024,
    stream: bool = False,
):
    """
    Provider-agnostic chat completion.
    Same OpenAI-style interface for both Groq and Azure OpenAI.
    """
    client = get_client()
    resolved = _resolve_model(model)

    response = client.chat.completions.create(
        model=resolved,
        messages=messages,
        temperature=temperature,
        max_tokens=max_tokens,
        stream=stream,
    )
    if stream:
        return response
    return response.choices[0].message.content


def classify_intent(message: str) -> str:
    """Classify user message intent using the fast/small model."""
    from prompts.ektimo_knowledge import INTENT_CLASSIFIER_PROMPT

    prompt = INTENT_CLASSIFIER_PROMPT.format(message=message)
    result = chat_completion(
        messages=[{"role": "user", "content": prompt}],
        model=_GROQ_FAST,  # translated to a small deployment on Azure
        temperature=0.1,
        max_tokens=20,
    )
    intent = result.strip().lower().replace(".", "")

    valid_intents = [
        "general_faq", "service_recommender", "contact_prefill",
        "regulatory_compliance", "product_finder", "lab_test_selector",
        "greeting", "out_of_scope"
    ]
    return intent if intent in valid_intents else "general_faq"

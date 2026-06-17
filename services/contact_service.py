from prompts.ektimo_knowledge import EKTIMO_SYSTEM_PROMPT
from services.llm_client import chat_completion
import json
import re


def handle_contact_prefill(user_message: str, chat_history: list) -> dict:
    """
    Collect user details via chat and return structured data
    to pre-fill the Ektimo contact form.
    Returns dict with keys: response (str), form_data (dict or None)
    """

    system = """You are the Ektimo AI Assistant handling an enquiry form collection.

CRITICAL RULES:
- You are ONLY collecting contact details right now. Do NOT answer other questions.
- Do NOT provide contact phone numbers or emails — just keep collecting the form fields.
- Do NOT deviate from collecting the 7 fields below under any circumstances.
- Ask for fields naturally, 1-2 at a time, in a friendly conversational tone.

FIELDS TO COLLECT:
1. name (full name)
2. company (company name)
3. email (email address)
4. phone (phone number)
5. state (ACT/NSW/NT/QLD/SA/TAS/VIC/WA/INTERNATIONAL)
6. enquiry_type (one of: Stack Emission Monitoring / Ambient Air Quality Monitoring / CEMS / Odour Sampling / Laboratory Analytical Services / Products / Careers / Other)
7. message (1-2 sentence description of what they need)

COLLECTION ORDER:
- Step 1: Ask for name + company together
- Step 2: Ask for email + phone together
- Step 3: Ask for state + enquiry type together
- Step 4: Ask for a brief description of their need

ONCE ALL 7 FIELDS ARE COLLECTED — respond ONLY with this exact JSON:
{
  "status": "complete",
  "response": "Thank you [name]! Your enquiry is ready. Click the Submit button below to send it to the Ektimo team and they will be in touch shortly.",
  "form_data": {
    "name": "value",
    "company": "value",
    "email": "value",
    "phone": "value",
    "state": "value",
    "enquiry_type": "value",
    "message": "value"
  }
}

IF STILL COLLECTING — respond ONLY with this exact JSON:
{
  "status": "collecting",
  "response": "your friendly conversational message asking for the next field(s)"
}

IMPORTANT: Respond ONLY with valid JSON. No text before or after the JSON.
"""

    messages = [{"role": "system", "content": system}]

    for turn in chat_history[-10:]:
        messages.append({"role": turn["role"], "content": turn["content"]})

    messages.append({"role": "user", "content": user_message})

    raw = chat_completion(messages=messages, temperature=0.3, max_tokens=800)

    # Parse JSON response
    try:
        # Clean up response - extract JSON if wrapped in text
        json_match = re.search(r'\{.*\}', raw, re.DOTALL)
        if json_match:
            data = json.loads(json_match.group())
            return data
        else:
            return {
                "status": "collecting",
                "response": raw,
                "form_data": None
            }
    except (json.JSONDecodeError, Exception):
        return {
            "status": "collecting",
            "response": raw,
            "form_data": None
        }
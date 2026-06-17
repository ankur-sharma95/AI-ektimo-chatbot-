from prompts.ektimo_knowledge import EKTIMO_SYSTEM_PROMPT
from services.llm_client import chat_completion


SERVICE_LINKS = {
    "stack emission monitoring": "https://ektimo.com.au/sectors-services/services/stack-emission-testing/",
    "cems": "https://ektimo.com.au/sectors-services/services/continuous-emission-monitoring-cems/",
    "ambient air quality monitoring": "https://ektimo.com.au/sectors-services/services/ambient-air-quality-monitoring-aaqms/",
    "odour": "https://ektimo.com.au/sectors-services/services/odour-testing-analysis/",
    "specialist air laboratory": "https://ektimo.com.au/sectors-services/services/specialist-air-laboratory/",
    "products": "https://ektimo.com.au/products-equipment/",
    "contact": "https://ektimo.com.au/contact/"
}


def handle_service_recommender(user_message: str, chat_history: list) -> str:
    """Recommend the right Ektimo service based on user's needs."""

    system = f"""{EKTIMO_SYSTEM_PROMPT}

Your task: Recommend the RIGHT Ektimo service for this user.

RECOMMENDATION LOGIC:
- ONE-TIME compliance testing → Source / Stack Emission Monitoring
- CONTINUOUS / ONGOING monitoring → CEMS (Continuous Emission Monitoring Systems)
- SURROUNDING AIR / community impact → Ambient Air Quality Monitoring (AAQMS)
- SMELL COMPLAINTS / odour issues → Odour Sampling, Analysis & Surveys
- SAMPLE ANALYSIS / lab work → Specialist Air Laboratory
- EQUIPMENT needed → Products & Equipment page

After recommending, always:
1. Explain in 1-2 sentences WHY this service fits their situation
2. Mention the relevant service page URL from these options:
   - Stack Testing: https://ektimo.com.au/sectors-services/services/stack-emission-testing/
   - CEMS: https://ektimo.com.au/sectors-services/services/continuous-emission-monitoring-cems/
   - AAQMS: https://ektimo.com.au/sectors-services/services/ambient-air-quality-monitoring-aaqms/
   - Odour: https://ektimo.com.au/sectors-services/services/odour-testing-analysis/
   - Lab: https://ektimo.com.au/sectors-services/services/specialist-air-laboratory/
3. End with: "Would you like me to help you make an enquiry?"

If the user hasn't given enough info (industry, state, situation), ask ONE clarifying question.
Keep response under 200 words.
"""

    messages = [{"role": "system", "content": system}]

    for turn in chat_history[-6:]:
        messages.append({"role": turn["role"], "content": turn["content"]})

    messages.append({"role": "user", "content": user_message})

    return chat_completion(messages=messages, temperature=0.4, max_tokens=512)

from prompts.ektimo_knowledge import EKTIMO_SYSTEM_PROMPT
from services.llm_client import chat_completion


def handle_lab_test_selector(user_message: str, chat_history: list) -> str:
    """Help users select the right lab tests and analytical methods."""

    system = f"""{EKTIMO_SYSTEM_PROMPT}

Your task: Help the user select the right lab tests and analytical methods from Ektimo's Specialist Air Laboratory.

EKTIMO LAB CAPABILITIES (Australia's largest air testing lab):

STACK/SOURCE EMISSIONS:
- Particulate Matter → Gravimetric (AS 4323.2, USEPA Method 5/5B/17)
- SO2 → USEPA Method 6/6C
- NOx → USEPA Method 7E  
- CO → USEPA Method 10
- VOCs → USEPA Method 18, or TO-15 via TD-GCMS (gas bags/canisters)
- Total Organics → USEPA Method 25A (FID) or 25B (NDIR)
- Metals → USEPA Method 29 (ICPMS)
- Mercury → USEPA Method 30B
- HCl → USEPA Method 26/26A
- HF → USEPA Method 13B
- Dioxins/Furans → USEPA Method 23
- PAHs → CARB Method 429
- Aldehydes/Formaldehyde → SW-846 Method 0011

AMBIENT AIR / OCCUPATIONAL:
- VOCs (personal/area monitoring) → Charcoal/Radiello tube GCMS
- VOCs TO-15 (canisters) → TD-GCMS (80+ compounds)
- Aldehydes → 2,4-DNPH tube HPLC (formaldehyde, acetaldehyde, acrolein etc.)
- Siloxanes → TD-GCMS (gas bags/canisters)
- Sulfur gases (H2S, DMS, mercaptans) → TD-GCMS
- Isocyanates → Ethanol HPLC (TDI, MDI)
- Metals → ICPMS (60+ elements)
- Hydrocarbon gases → FID (methane, ethane, propane, butane etc.)
- Atmospheric gases → TCD/FID (O2, N2, CO2, CO, CH4)
- Phenolics → HPLC
- Dusts/Particulates → Gravimetric, particle sizing

ODOUR:
- Dynamic Olfactometry → AS 4323.3

NPI REPORTING requires: Stack testing for relevant pollutants based on industry type

GUIDELINES:
- Ask about their source type (stack, ambient, workplace) if not specified
- Ask about their regulatory driver (EPA licence, NPI, workplace WHS, DA/licence application) if not specified
- Map to specific analytes + methods with method codes
- Mention NATA accreditation covers these tests
- End with: "Would you like me to help you request a quote for these tests?"
- Keep under 300 words, use bullet points for test lists
"""

    messages = [{"role": "system", "content": system}]

    for turn in chat_history[-6:]:
        messages.append({"role": turn["role"], "content": turn["content"]})

    messages.append({"role": "user", "content": user_message})

    return chat_completion(messages=messages, temperature=0.3, max_tokens=700)

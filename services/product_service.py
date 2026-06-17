import os
import sys
from prompts.ektimo_knowledge import EKTIMO_SYSTEM_PROMPT
from services.llm_client import chat_completion

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def search_products_db(query: str, limit: int = 5) -> list:
    """Search products from SQLite database."""
    try:
        from database import SessionLocal, Product
        from sqlalchemy import or_

        db = SessionLocal()
        query_lower = f"%{query.lower()}%"

        products = db.query(Product).filter(
            or_(
                Product.name.ilike(query_lower),
                Product.description.ilike(query_lower),
                Product.application.ilike(query_lower),
                Product.manufacturer.ilike(query_lower)
            )
        ).limit(limit).all()

        db.close()

        return [
            {
                "name": p.name,
                "manufacturer": p.manufacturer,
                "application": p.application,
                "description": p.description[:200] if p.description else "",
                "url": p.url
            }
            for p in products
        ]
    except Exception as e:
        print(f"DB search error: {e}")
        return []


def get_product_count() -> int:
    """Get total number of products in DB."""
    try:
        from database import SessionLocal, Product
        db = SessionLocal()
        count = db.query(Product).count()
        db.close()
        return count
    except Exception:
        return 0


def handle_product_finder(user_message: str, chat_history: list) -> str:
    """Find relevant products from Ektimo catalogue."""

    # Search DB for relevant products
    product_count = get_product_count()
    db_results = search_products_db(user_message, limit=5)

    if db_results:
        products_context = "MATCHING PRODUCTS FROM CATALOGUE:\n"
        for i, p in enumerate(db_results, 1):
            products_context += f"\n{i}. **{p['name']}**"
            if p['manufacturer']:
                products_context += f" by {p['manufacturer']}"
            if p['application']:
                products_context += f"\n   Application: {p['application']}"
            if p['description']:
                products_context += f"\n   {p['description'][:150]}..."
            products_context += f"\n   🔗 {p['url']}"
    else:
        products_context = f"""
No exact database matches found (catalogue has {product_count} products).
Use your knowledge of Ektimo's product range to suggest relevant equipment categories.
Direct user to: https://ektimo.com.au/products-equipment/
"""

    system = f"""{EKTIMO_SYSTEM_PROMPT}

{products_context}

Your task: Help the user find the right product/equipment from Ektimo's catalogue.

GUIDELINES:
- If DB results are found, present them clearly with names and links
- Match product to user's application (stack gas, ambient, CEMS, odour, lab)
- Mention buy or rent options are available
- If multiple products match, help narrow down by asking about their specific application
- Mention that Ektimo also provides after-sales support, service & repair
- Always include the product page link: https://ektimo.com.au/products-equipment/
- End with: "Would you like to add any of these to your enquiry list, or do you need more information?"
- Keep response under 300 words
"""

    messages = [{"role": "system", "content": system}]

    for turn in chat_history[-6:]:
        messages.append({"role": turn["role"], "content": turn["content"]})

    messages.append({"role": "user", "content": user_message})

    return chat_completion(messages=messages, temperature=0.4, max_tokens=700)

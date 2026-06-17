import requests
from bs4 import BeautifulSoup
import time
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from database import SessionLocal, Product, init_db

BASE_URL = "https://ektimo.com.au/products-equipment/"
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
}

TOTAL_PAGES = 26


def scrape_product_list_page(page_num: int) -> list:
    """Scrape product listings from a catalogue page."""
    url = f"{BASE_URL}?pg={page_num}" if page_num > 1 else BASE_URL
    print(f"  Scraping page {page_num}: {url}")

    try:
        resp = requests.get(url, headers=HEADERS, timeout=15)
        resp.raise_for_status()
        soup = BeautifulSoup(resp.text, "html.parser")

        products = []
        # Product links are anchor tags containing product names and descriptions
        product_links = soup.select("a[href*='/products-equipment/']")

        for link in product_links:
            href = link.get("href", "")
            # Filter out navigation/filter links - actual product pages have deeper paths
            if (
                "/products-equipment/" in href
                and href != BASE_URL
                and "?sector=" not in href
                and "?application=" not in href
                and "?pg=" not in href
                and href.count("/") > 4
            ):
                name_el = link.find(["h2", "h3", "h4", "strong", "p"])
                name = name_el.get_text(strip=True) if name_el else link.get_text(strip=True)
                if name and len(name) > 3:
                    products.append({"name": name[:300], "url": href})

        # Deduplicate by URL
        seen = set()
        unique = []
        for p in products:
            if p["url"] not in seen:
                seen.add(p["url"])
                unique.append(p)

        return unique

    except Exception as e:
        print(f"  Error scraping page {page_num}: {e}")
        return []


def scrape_product_detail(url: str) -> dict:
    """Scrape individual product page for details."""
    try:
        resp = requests.get(url, headers=HEADERS, timeout=15)
        resp.raise_for_status()
        soup = BeautifulSoup(resp.text, "html.parser")

        detail = {
            "manufacturer": "",
            "description": "",
            "application": "",
            "sector": "",
            "sku": ""
        }

        # Get description from meta or first paragraphs
        meta_desc = soup.find("meta", {"name": "description"})
        if meta_desc:
            detail["description"] = meta_desc.get("content", "")[:1000]

        # Try to get description from page content
        if not detail["description"]:
            paras = soup.select("p")
            desc_parts = []
            for p in paras[:5]:
                text = p.get_text(strip=True)
                if len(text) > 30:
                    desc_parts.append(text)
            detail["description"] = " ".join(desc_parts)[:1000]

        # Try to identify manufacturer from URL or page content
        page_text = soup.get_text().lower()
        manufacturers = [
            "airgas", "apex", "buhler", "datataker", "derenda",
            "durag", "delta ohm", "dr. födisch", "ektimo", "fpi",
            "grimm", "horiba", "mru", "oizom", "ortelium",
            "perma pure", "pollution", "recordum", "sonitus",
            "testo", "temtop", "thermo fisher"
        ]
        for mfr in manufacturers:
            if mfr in page_text:
                detail["manufacturer"] = mfr.title()
                break

        # Try to get application from breadcrumbs or tags
        breadcrumbs = soup.select(".breadcrumb, .breadcrumbs, nav")
        for bc in breadcrumbs:
            bc_text = bc.get_text(strip=True)
            if "stack" in bc_text.lower():
                detail["application"] = "Stack Gas Monitoring"
            elif "ambient" in bc_text.lower():
                detail["application"] = "Ambient Air Monitoring"
            elif "cems" in bc_text.lower():
                detail["application"] = "Continuous Emission Monitoring (CEMS)"

        # Try to infer from page title/content
        title_el = soup.find("h1")
        if title_el:
            title_text = title_el.get_text(strip=True).lower()
            if "pitot" in title_text or "probe" in title_text or "method 5" in title_text:
                detail["application"] = "Source / Stack Emission Monitoring"
            elif "ambient" in title_text or "pm10" in title_text or "pm2.5" in title_text:
                detail["application"] = "Ambient Air Monitoring"
            elif "cems" in title_text or "continuous" in title_text:
                detail["application"] = "Continuous Emission Monitoring (CEMS)"
            elif "odour" in title_text or "odor" in title_text:
                detail["application"] = "Odour Testing & Analysis"
            elif "calibration" in title_text or "gas cylinder" in title_text:
                detail["application"] = "Source / Stack Emission Monitoring"
            elif "mercury" in title_text:
                detail["application"] = "Source / Stack Emission Monitoring"

        return detail

    except Exception as e:
        print(f"  Error scraping detail {url}: {e}")
        return {"manufacturer": "", "description": "", "application": "", "sector": "", "sku": ""}


def run_scraper(max_pages: int = TOTAL_PAGES, detail_scrape: bool = False):
    """Main scraper function."""
    init_db()
    db = SessionLocal()

    print(f"\n{'='*50}")
    print("EKTIMO PRODUCT SCRAPER")
    print(f"{'='*50}")
    print(f"Scraping {max_pages} pages of products...")

    all_products = []

    for page in range(1, max_pages + 1):
        products = scrape_product_list_page(page)
        all_products.extend(products)
        print(f"  Found {len(products)} products on page {page}")
        time.sleep(0.5)  # Be polite

    print(f"\nTotal products found: {len(all_products)}")

    # Clear existing products
    db.query(Product).delete()
    db.commit()

    saved = 0
    for product_data in all_products:
        # Try to identify manufacturer from URL
        url = product_data["url"].lower()
        manufacturer = ""
        for mfr in ["airgas", "apex", "buhler", "datataker", "derenda",
                    "durag", "ektimo", "fpi", "grimm", "horiba", "mru",
                    "oizom", "ortelium", "perma-pure", "pollution",
                    "recordum", "sonitus", "testo", "temtop", "thermo"]:
            if mfr in url:
                manufacturer = mfr.title()
                break

        # Infer application from product name
        name_lower = product_data["name"].lower()
        application = ""
        if any(kw in name_lower for kw in ["pitot", "probe", "method 5", "nozzle", "filter assembly", "condenser", "pre-cooler", "mercury"]):
            application = "Source / Stack Emission Monitoring"
        elif any(kw in name_lower for kw in ["ambient", "pm10", "pm2.5", "aaqms"]):
            application = "Ambient Air Monitoring"
        elif any(kw in name_lower for kw in ["cems", "continuous emission"]):
            application = "Continuous Emission Monitoring (CEMS)"
        elif any(kw in name_lower for kw in ["odour", "odor", "olfact"]):
            application = "Odour Testing & Analysis"
        elif any(kw in name_lower for kw in ["calibration", "gas cylinder", "specialty gas"]):
            application = "Source / Stack Emission Monitoring"

        # Get description from page if detail scrape enabled
        description = product_data.get("description", "")
        if detail_scrape and not description:
            detail = scrape_product_detail(product_data["url"])
            description = detail.get("description", "")
            if not manufacturer:
                manufacturer = detail.get("manufacturer", "")
            if not application:
                application = detail.get("application", "")
            time.sleep(0.3)

        db_product = Product(
            name=product_data["name"],
            manufacturer=manufacturer,
            description=description[:1000] if description else "",
            application=application,
            sector="",
            url=product_data["url"],
            sku=""
        )
        db.add(db_product)
        saved += 1

        if saved % 50 == 0:
            db.commit()
            print(f"  Saved {saved} products...")

    db.commit()
    db.close()

    print(f"\n✅ Scraping complete! Saved {saved} products to database.")
    return saved


if __name__ == "__main__":
    # Run with detail scraping for better product data
    run_scraper(max_pages=TOTAL_PAGES, detail_scrape=True)

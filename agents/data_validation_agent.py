import math
from urllib.parse import urlparse


class DataValidationAgent:
    def __init__(self):
        self.agent_name = "Data Validation Agent"

    @staticmethod
    def number(value):
        if value is None or isinstance(value, bool):
            return None
        try:
            result = float(value)
            return result if math.isfinite(result) else None
        except (TypeError, ValueError):
            return None

    @staticmethod
    def safe_https_url(value):
        if not isinstance(value, str):
            return None
        value = value.strip()
        try:
            parsed = urlparse(value)
            if parsed.scheme == "https" and parsed.netloc:
                return value
        except ValueError:
            pass
        return None

    def validate_products(self, products):
        print(f"{self.agent_name}: Validating product data")
        valid_products = []
        seen = set()

        for original in products or []:
            product = dict(original)
            name = product.get("name")
            seller = product.get("seller")
            price = self.number(product.get("price"))

            if not isinstance(name, str) or not name.strip():
                continue
            if not isinstance(seller, str) or not seller.strip():
                continue
            if price is None or price <= 0:
                continue

            product["name"] = name.strip()
            product["seller"] = seller.strip()
            product["price"] = price
            product["category"] = product.get("category") or "Uncategorized"

            rating = self.number(product.get("rating"))
            product["rating"] = rating if rating is not None and 0 <= rating <= 5 else None

            reviews = self.number(product.get("review_count"))
            product["review_count"] = int(reviews) if reviews is not None and reviews >= 0 else None

            delivery = self.number(product.get("delivery_charge"))
            if delivery is not None and delivery < 0:
                delivery = None
            product["delivery_charge"] = delivery
            product["delivery_charge_known"] = delivery is not None

            product["product_url"] = self.safe_https_url(product.get("product_url"))
            product["image_url"] = self.safe_https_url(product.get("image_url"))
            product.setdefault("data_source", "QuickCommerceAPI")

            # Keep distinct marketplace listings; remove only exact duplicate listings.
            listing_identity = (
                product["seller"].casefold(),
                str(product.get("product_id") or product.get("product_url") or product["name"]).casefold()
            )
            if listing_identity in seen:
                continue
            seen.add(listing_identity)
            valid_products.append(product)

        print(f"Valid products found: {len(valid_products)}")
        return valid_products

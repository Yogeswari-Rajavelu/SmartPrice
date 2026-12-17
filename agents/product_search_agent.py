import re
from agents.quickcommerce_client import QuickCommerceClient


class ProductSearchAgent:
    ACCESSORY_WORDS = {
        "case", "cover", "covers", "tempered", "protector",
        "charger", "adapter", "cable", "holder", "stand",
        "skin", "pouch", "bumper", "screen protector", "glass guard"
    }
    MODEL_SUFFIXES = {"ultra", "plus", "fe", "edge"}

    def __init__(self):
        self.agent_name = "Product Search Agent"
        self.client = QuickCommerceClient()

    @staticmethod
    def get_tokens(value):
        text = str(value or "").casefold()
        text = re.sub(r"(\d+)\s*(gb|tb|mb)\b", r"\1\2", text)
        return set(re.findall(r"[a-z0-9]+", text))

    @classmethod
    def matches_keyword(cls, product, keyword):
        name = product.get("name", "")
        brand = product.get("brand", "")
        product_text = f"{name} {brand}"
        query_tokens = cls.get_tokens(keyword)
        product_tokens = cls.get_tokens(product_text)
        if not query_tokens:
            return False

        # Reject clear accessory listings without excluding ordinary phone specs.
        name_lower = str(name).casefold()
        accessory_phrases = (
            "back cover", "phone cover", "tempered glass", "screen protector",
            "mobile cover", "case cover", "protective case", "charger", "adapter"
        )
        if any(phrase in name_lower for phrase in accessory_phrases):
            return False
        if not query_tokens.issubset(product_tokens):
            return False

        requested_suffixes = query_tokens.intersection(cls.MODEL_SUFFIXES)
        product_suffixes = product_tokens.intersection(cls.MODEL_SUFFIXES)
        if requested_suffixes != product_suffixes:
            return False
        return True

    def search_products(self, keyword):
        keyword = (keyword or "").strip()
        print(f"{self.agent_name}: Searching real shopping platforms")
        if not keyword:
            return []

        # Errors are allowed to reach Flask so it can show a useful message.
        products = self.client.search_products(keyword)
        filtered_products = []
        for product in products:
            available = product.get("available")
            if available is False or str(available).strip().casefold() in {"false", "0", "no", "unavailable"}:
                continue
            url = product.get("product_url")
            if not isinstance(url, str) or not url.startswith("https://"):
                continue
            if product.get("price") is None:
                continue
            if self.matches_keyword(product, keyword):
                filtered_products.append(product)

        print("Valid matching products:", len(filtered_products))
        return filtered_products

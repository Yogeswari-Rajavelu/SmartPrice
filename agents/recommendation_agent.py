import math


class RecommendationAgent:
    def __init__(self):
        self.agent_name = "Recommendation Agent"

    @staticmethod
    def get_number(value):
        if value is None or isinstance(value, bool):
            return None
        try:
            number = float(value)
            return number if math.isfinite(number) and number >= 0 else None
        except (TypeError, ValueError):
            return None

    def recommend_products(self, products, preference="best_value"):
        print(f"{self.agent_name}: Generating recommendations")
        if not products:
            return []

        for product in products:
            product["is_lowest_price"] = False
            product["is_best_quality"] = False
            product["is_best_value"] = False
            product["value_score"] = None

        priced = []
        for product in products:
            price = self.get_number(product.get("comparison_price"))
            if price is None:
                price = self.get_number(product.get("price"))
            if price is not None and price > 0:
                product["comparison_price"] = price
                priced.append(product)

        cheapest = min(priced, key=lambda p: p["comparison_price"]) if priced else None
        if cheapest:
            cheapest["is_lowest_price"] = True

        quality_products = []
        for product in products:
            quality = self.get_number(product.get("quality_score"))
            if quality is not None and quality <= 100 and product.get("quality_data_status") != "Unavailable":
                quality_products.append(product)

        best_quality = max(quality_products, key=lambda p: p["quality_score"]) if quality_products else None
        if best_quality:
            best_quality["is_best_quality"] = True

        value_products = []
        if cheapest:
            lowest_price = cheapest["comparison_price"]
            for product in priced:
                quality = self.get_number(product.get("quality_score"))
                if quality is None or quality > 100:
                    continue
                price_score = (lowest_price / product["comparison_price"]) * 100
                product["value_score"] = round(quality * 0.65 + price_score * 0.35, 2)
                value_products.append(product)

        best_value = max(value_products, key=lambda p: p["value_score"]) if value_products else None
        if best_value:
            best_value["is_best_value"] = True

        if preference == "lowest_price":
            results = sorted(products, key=lambda p: (p.get("comparison_price") is None, p.get("comparison_price") or math.inf))
        elif preference == "highest_quality":
            results = sorted(products, key=lambda p: (p.get("quality_score") is None, -(p.get("quality_score") or 0)))
        else:
            results = sorted(products, key=lambda p: (p.get("value_score") is None, -(p.get("value_score") or 0)))

        print("Recommendations completed.")
        print("Lowest price:", cheapest.get("comparison_price") if cheapest else "Unavailable")
        print("Best quality:", best_quality.get("name") if best_quality else "Unavailable")
        print("Best value:", best_value.get("name") if best_value else "Unavailable")
        return results

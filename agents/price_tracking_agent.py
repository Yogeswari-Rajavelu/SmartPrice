from datetime import datetime, timezone
import math


class PriceTrackingAgent:
    def __init__(self):
        self.agent_name = "Price Tracking Agent"
        self.price_history = []

    @staticmethod
    def get_number(value):
        if value is None or isinstance(value, bool):
            return None
        try:
            number = float(value)
            return number if math.isfinite(number) else None
        except (TypeError, ValueError):
            return None

    def track_prices(self, products):
        print(f"{self.agent_name}: Recording price observations")
        recorded_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
        observations = []

        for product in products:
            price = self.get_number(product.get("price"))
            if price is None or price <= 0:
                continue

            observation = {
                "product_name": product.get("name"),
                "product_id": product.get("product_id"),
                "seller": product.get("seller"),
                "price": price,
                "delivery_charge": self.get_number(product.get("delivery_charge")),
                "total_cost": self.get_number(product.get("comparison_price")),
                "comparison_basis": product.get("comparison_basis", "product_price_only"),
                "rating": self.get_number(product.get("rating")),
                "review_count": self.get_number(product.get("review_count")),
                "quality_score": self.get_number(product.get("quality_score")),
                "value_score": self.get_number(product.get("value_score")),
                "product_url": product.get("product_url"),
                "data_source": product.get("data_source"),
                "recorded_at": recorded_at,
            }
            observations.append(observation)

        self.price_history.extend(observations)
        print(f"Price observations recorded: {len(observations)}")
        return observations

    def get_price_history(self):
        return self.price_history.copy()

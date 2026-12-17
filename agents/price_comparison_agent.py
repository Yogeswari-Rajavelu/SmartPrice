import math


class PriceComparisonAgent:
    def __init__(self):
        self.agent_name = "Price Comparison Agent"

    @staticmethod
    def get_number(value):
        if value is None or isinstance(value, bool):
            return None
        try:
            number = float(value)
            return number if math.isfinite(number) else None
        except (TypeError, ValueError):
            return None

    def compare_prices(self, offers):
        print(f"{self.agent_name}: Comparing actual product prices")
        valid_offers = []

        for offer in offers or []:
            product = dict(offer)
            price = self.get_number(product.get("price"))
            if price is None or price <= 0:
                continue

            delivery = self.get_number(product.get("delivery_charge"))
            if delivery is not None and delivery < 0:
                delivery = None

            product["price"] = price
            product["delivery_charge"] = delivery
            product["delivery_charge_known"] = delivery is not None
            product["is_lowest_price"] = False
            product["is_best_quality"] = False
            product["is_best_value"] = False
            valid_offers.append(product)

        if not valid_offers:
            print("No valid offers available.")
            return []

        all_delivery_known = all(p["delivery_charge_known"] for p in valid_offers)
        for product in valid_offers:
            if all_delivery_known:
                compared = round(product["price"] + product["delivery_charge"], 2)
                product["total_price"] = compared
                product["comparison_basis"] = "price_including_delivery"
                message = "Comparison uses product price plus delivery charge."
            else:
                compared = round(product["price"], 2)
                product["total_price"] = None
                product["comparison_basis"] = "product_price_only"
                message = (
                    "Comparison uses listed product prices only. Delivery charges "
                    "were not supplied and must be checked at checkout."
                )

            product["comparison_price"] = compared
            # Legacy field retained for existing database compatibility.
            # It represents the comparison basis above, not necessarily a delivered total.
            product["total_cost"] = compared
            product["comparison_complete"] = all_delivery_known
            product["comparison_message"] = message

        lowest = min(valid_offers, key=lambda p: p["comparison_price"])
        lowest["is_lowest_price"] = True
        valid_offers.sort(key=lambda p: p["comparison_price"])

        print("Price comparison completed.")
        print("Lowest comparable price:", lowest["comparison_price"])
        print("Comparison basis:", lowest["comparison_message"])
        return valid_offers

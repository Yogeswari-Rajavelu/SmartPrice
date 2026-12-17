import math


class QualityAnalysisAgent:
    def __init__(self):
        self.agent_name = "Quality Analysis Agent"
        self.weights = {
            "rating_score": 0.35,
            "review_count_score": 0.10,
            "specifications_score": 0.20,
            "sentiment_score": 0.15,
            "seller_rating_score": 0.10,
            "warranty_score": 0.10,
        }

    @staticmethod
    def get_number(value):
        if value is None or isinstance(value, bool):
            return None
        try:
            number = float(value)
            return number if math.isfinite(number) else None
        except (TypeError, ValueError):
            return None

    def analyze_quality(self, products):
        print(f"{self.agent_name}: Calculating quality indicators")

        for product in products:
            scores = {}
            rating = self.get_number(product.get("rating"))
            if rating is not None and 0 <= rating <= 5:
                scores["rating_score"] = rating * 20

            reviews = self.get_number(product.get("review_count"))
            if reviews is not None and reviews >= 0:
                scores["review_count_score"] = (
                    math.log10(min(reviews, 1000) + 1) / math.log10(1001)
                ) * 100

            for field in ("specifications_score", "sentiment_score", "warranty_score"):
                value = self.get_number(product.get(field))
                if value is not None and 0 <= value <= 100:
                    scores[field] = value

            seller_rating = self.get_number(product.get("seller_rating"))
            if seller_rating is not None and 0 <= seller_rating <= 5:
                scores["seller_rating_score"] = seller_rating * 20

            warranty_months = self.get_number(product.get("warranty_months"))
            if "warranty_score" not in scores and warranty_months is not None and warranty_months >= 0:
                scores["warranty_score"] = min(warranty_months, 24) / 24 * 100

            weight_sum = sum(self.weights[key] for key in scores)
            if weight_sum:
                score = sum(value * self.weights[key] for key, value in scores.items()) / weight_sum
                product["quality_score"] = round(score, 2)
                product["quality_data_status"] = (
                    "Complete" if len(scores) == len(self.weights) else "Partial"
                )
            else:
                product["quality_score"] = None
                product["quality_data_status"] = "Unavailable"

            product["quality_score_breakdown"] = scores
            product["quality_basis"] = (
                "Available customer rating/review and supplied product data; "
                "this is an indicator, not a technical product inspection."
            )

        return products

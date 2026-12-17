"""Offline agent test. This file does not call QuickCommerceAPI or MySQL."""
from agents.data_validation_agent import DataValidationAgent
from agents.price_comparison_agent import PriceComparisonAgent
from agents.quality_analysis_agent import QualityAnalysisAgent
from agents.recommendation_agent import RecommendationAgent


def main():
    sample_offers = [
        {
            "name": "Example Model 256GB - Silver",
            "seller": "Amazon",
            "price": 62390,
            "delivery_charge": None,
            "rating": 4.6,
            "review_count": 44,
            "product_url": "https://www.amazon.in/example-product",
            "data_source": "Offline test fixture",
        },
        {
            "name": "Example Model 256GB - Navy",
            "seller": "Flipkart",
            "price": 91499,
            "delivery_charge": None,
            "rating": 4.6,
            "review_count": 2519,
            "product_url": "https://www.flipkart.com/example-product",
            "data_source": "Offline test fixture",
        },
    ]

    products = DataValidationAgent().validate_products(sample_offers)
    products = PriceComparisonAgent().compare_prices(products)
    products = QualityAnalysisAgent().analyze_quality(products)
    products = RecommendationAgent().recommend_products(products, "best_value")

    assert len(products) == 2
    assert all(p["comparison_basis"] == "product_price_only" for p in products)
    assert all(p["total_price"] is None for p in products)
    assert any(p["is_lowest_price"] for p in products)
    assert any(p["is_best_quality"] for p in products)
    assert any(p["is_best_value"] for p in products)
    print("Offline SmartPrice agent test passed. No API credits were used.")


if __name__ == "__main__":
    main()

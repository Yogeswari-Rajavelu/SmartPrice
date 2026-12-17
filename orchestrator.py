from database import save_products, save_price_history
from agents.product_search_agent import ProductSearchAgent
from agents.data_validation_agent import DataValidationAgent
from agents.price_comparison_agent import PriceComparisonAgent
from agents.quality_analysis_agent import QualityAnalysisAgent
from agents.price_tracking_agent import PriceTrackingAgent
from agents.recommendation_agent import RecommendationAgent


class SmartPriceOrchestrator:
    def __init__(self):
        self.search_agent = ProductSearchAgent()
        self.validation_agent = DataValidationAgent()
        self.comparison_agent = PriceComparisonAgent()
        self.quality_agent = QualityAnalysisAgent()
        self.tracking_agent = PriceTrackingAgent()
        self.recommendation_agent = RecommendationAgent()

    def run(self, keyword, preference="best_value"):
        print("\n===== SMARTPRICE PIPELINE STARTED =====")
        products = self.search_agent.search_products(keyword)
        products = self.validation_agent.validate_products(products)
        if not products:
            print("No matching valid products found.")
            return []

        products = self.comparison_agent.compare_prices(products)
        if not products:
            return []

        products = self.quality_agent.analyze_quality(products)
        results = self.recommendation_agent.recommend_products(products, preference)
        self.tracking_agent.track_prices(results)

        try:
            save_products(results)
            save_price_history(results)
            print("Database records saved successfully.")
        except Exception as database_error:
            print("Database saving warning:", database_error)
            print("Search results remain available; price history was not fully saved.")

        print("===== SMARTPRICE PIPELINE COMPLETED =====\n")
        return results

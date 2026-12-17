"""Optional live end-to-end test. It consumes shopping API credits."""
import os


def main():
    if os.getenv("ALLOW_LIVE_API_TEST", "").strip().lower() != "yes":
        print("Live SmartPrice test skipped to protect API credits.")
        print("To run intentionally, set $env:ALLOW_LIVE_API_TEST='yes'")
        return

    from agents.orchestrator import SmartPriceOrchestrator

    keyword = os.getenv("SMARTPRICE_TEST_QUERY", "Samsung Galaxy S25 256GB")
    orchestrator = SmartPriceOrchestrator()
    results = orchestrator.run(keyword=keyword, preference="best_value")
    for product in results:
        print(
            product.get("seller"),
            product.get("name"),
            product.get("price"),
            product.get("quality_score"),
            product.get("value_score"),
            product.get("product_url"),
        )


if __name__ == "__main__":
    main()

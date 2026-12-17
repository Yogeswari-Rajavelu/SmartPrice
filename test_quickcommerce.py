import os
from agents.product_search_agent import ProductSearchAgent


def main():
    if os.getenv("ALLOW_LIVE_API_TEST", "").strip().lower() != "yes":
        print("Live QuickCommerceAPI test was not run.")
        print("It consumes credits. To run intentionally, set:")
        print("$env:ALLOW_LIVE_API_TEST='yes'")
        return

    keyword = os.getenv("SMARTPRICE_TEST_QUERY", "Samsung Galaxy S25 256GB")
    agent = ProductSearchAgent()
    products = agent.search_products(keyword)
    print("Matching offers:", len(products))
    for product in products:
        print(product.get("seller"), product.get("name"), product.get("price"), product.get("product_url"))


if __name__ == "__main__":
    main()

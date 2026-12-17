"""Offline product-filter test; it does not call the shopping API."""
from agents.product_search_agent import ProductSearchAgent


def main():
    examples = [
        ({"name": "Samsung Galaxy S25 5G (Silver Shadow, 256 GB)", "brand": "Samsung"}, "Samsung Galaxy S25 256GB", True),
        ({"name": "Samsung Galaxy S25 Ultra 5G (256 GB)", "brand": "Samsung"}, "Samsung Galaxy S25 256GB", False),
        ({"name": "Samsung Galaxy S25 5G Back Cover", "brand": "Samsung"}, "Samsung Galaxy S25 256GB", False),
    ]
    for product, query, expected in examples:
        actual = ProductSearchAgent.matches_keyword(product, query)
        assert actual is expected, (product, query, actual, expected)
    print("Offline product-filter tests passed. No API credits were used.")


if __name__ == "__main__":
    main()

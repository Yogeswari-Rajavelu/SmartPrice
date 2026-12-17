
import os
import math
import requests

from dotenv import load_dotenv

load_dotenv()


class QuickCommerceClient:

    BASE_URL = "https://api.quickcommerceapi.com"

    PLATFORMS = [
        "Amazon",
        "Flipkart",
        "Meesho"
    ]

    def __init__(self):

        self.api_key = os.getenv("QUICKCOMMERCE_API_KEY")

        self.lat = os.getenv("SMARTPRICE_LAT")
        self.lon = os.getenv("SMARTPRICE_LON")

        self.credits_remaining = None
        self.credit_cost = 0
        self.failed_platforms = []

        if not self.api_key:
            raise ValueError(
                "QUICKCOMMERCE_API_KEY missing in .env"
            )

        if not self.lat or not self.lon:
            raise ValueError(
                "Latitude and longitude missing in .env"
            )

        try:
            self.lat = float(self.lat)
            self.lon = float(self.lon)
        except ValueError:
            raise ValueError(
                "Invalid latitude or longitude"
            )

        if not (
            math.isfinite(self.lat)
            and math.isfinite(self.lon)
            and -90 <= self.lat <= 90
            and -180 <= self.lon <= 180
        ):
            raise ValueError(
                "Latitude or longitude out of range"
            )

        self.session = requests.Session()

        self.session.headers.update({
            "X-API-Key": self.api_key,
            "Accept": "application/json"
        })

    @staticmethod
    def get_price(value):

        if value is None:
            return None

        try:
            if isinstance(value, str):
                value = (
                    value.replace("₹", "")
                    .replace(",", "")
                    .replace("INR", "")
                    .strip()
                )

            price = float(value)

            if math.isfinite(price) and price > 0:
                return price

        except (TypeError, ValueError):
            pass

        return None

    def extract_items(self, data):

        items = []

        # Official grouped response
        groups = data.get("groups", [])

        if isinstance(groups, list):

            for group in groups:

                if not isinstance(group, dict):
                    continue

                group_data = group.get("data", [])

                if not isinstance(group_data, list):
                    continue

                for product in group_data:

                    if isinstance(product, dict):
                        items.append(product.copy())

        # Fallback for normal results response
        if not items:

            results = data.get("results", {})

            if isinstance(results, dict):

                for platform, products in results.items():

                    if not isinstance(products, list):
                        continue

                    for product in products:

                        if isinstance(product, dict):

                            item = product.copy()

                            item.setdefault(
                                "platform",
                                {"name": platform}
                            )

                            items.append(item)

        return items

    def normalize_products(self, items):

        products = []
        seen = set()

        allowed = {
            platform.casefold()
            for platform in self.PLATFORMS
        }

        for item in items:

            platform_info = item.get("platform", {})

            if isinstance(platform_info, dict):
                platform = platform_info.get("name", "")

            elif isinstance(platform_info, str):
                platform = platform_info

            else:
                platform = ""

            if not platform:
                continue

            platform = str(platform).strip()

            if platform.casefold() not in allowed:
                continue

            name = (
                item.get("name")
                or item.get("product_name")
                or item.get("title")
                or ""
            )

            if not name:
                continue

            product_id = str(
                item.get("id", "")
            )

            duplicate_key = (
                platform.casefold(),
                product_id or str(name).casefold()
            )

            if duplicate_key in seen:
                continue

            seen.add(duplicate_key)

            price = self.get_price(
                item.get("offer_price")
                if item.get("offer_price") is not None
                else item.get("price")
            )

            mrp = self.get_price(item.get("mrp"))

            images = item.get("images", [])

            image_url = None

            if isinstance(images, list) and images:

                first_image = images[0]

                if isinstance(first_image, str):
                    image_url = first_image

                elif isinstance(first_image, dict):
                    image_url = first_image.get("url")

            # Direct shopping link
            product_url = (
                item.get("deeplink")
                or item.get("product_url")
                or item.get("url")
                or item.get("link")
            )

            rating = item.get("rating")

            review_count = (
                item.get("ratingCount")
                if item.get("ratingCount") is not None
                else item.get("rating_count")
            )

            if review_count is None:
                review_count = item.get("review_count")

            product = {
                "name": str(name),
                "category": "Product",
                "brand": item.get("brand"),
                "price": price,
                "mrp": mrp,
                "seller": platform,
                "rating": rating,
                "review_count": review_count,
                "seller_rating": None,
                "delivery_charge": None,
                "total_price": None,
                "product_url": product_url,
                "image_url": image_url,
                "product_id": product_id,
                "quantity": item.get("quantity"),
                "available": item.get("available"),
                "currency": item.get("currency", "INR"),
                "data_source": "QuickCommerceAPI"
            }

            products.append(product)

        return products

    def search_products(self, keyword):

        keyword = (keyword or "").strip()

        if not keyword:
            return []

        print("\n================================")
        print("QUICKCOMMERCE API SEARCH")
        print("================================")

        print("Product:", keyword)
        print("Platforms:", ", ".join(self.PLATFORMS))

        endpoint = (
            f"{self.BASE_URL}/v1/groupsearch"
        )

        params = {
            "q": keyword,
            "lat": self.lat,
            "lon": self.lon,
            "platforms": ",".join(self.PLATFORMS),
            "group": "true",
            "page": 1
        }

        try:

            response = self.session.get(
                endpoint,
                params=params,
                timeout=(10, 45)
            )

            # Handle API errors
            if response.status_code == 401:
                raise RuntimeError(
                    "Invalid API key. Check your .env file."
                )

            if response.status_code == 402:
                raise RuntimeError(
                    "API credits exhausted. No purchase "
                    "will be made automatically."
                )

            if response.status_code == 429:
                raise RuntimeError(
                    "API rate limit reached. Try later."
                )

            response.raise_for_status()

            result = response.json()

            if result.get("status") != "success":
                raise RuntimeError(
                    result.get(
                        "message",
                        "API returned an unsuccessful response."
                    )
                )

            data = result.get("data", {})

            if not isinstance(data, dict):
                raise RuntimeError(
                    "Unexpected API response."
                )

            self.credits_remaining = result.get(
                "credits_remaining"
            )

            if self.credits_remaining is None:

                self.credits_remaining = response.headers.get(
                    "X-Credits-Remaining"
                )

            self.credit_cost = data.get(
                "credit_cost", 0
            )

            self.failed_platforms = data.get(
                "failed_platforms", []
            )

            items = self.extract_items(data)

            products = self.normalize_products(items)

            print("\nSearch completed.")

            print(
                "Products found:",
                len(products)
            )

            print(
                "Credits used:",
                self.credit_cost
            )

            print(
                "Credits remaining:",
                self.credits_remaining
            )

            if self.failed_platforms:
                print(
                    "Platforms unavailable:",
                    self.failed_platforms
                )

            print("================================\n")

            return products

        except requests.exceptions.Timeout:
            raise RuntimeError(
                "QuickCommerceAPI request timed out."
            )

        except requests.exceptions.HTTPError as error:

            status = (
                error.response.status_code
                if error.response is not None
                else "Unknown"
            )

            raise RuntimeError(
                f"QuickCommerceAPI HTTP error: {status}"
            )

        except requests.exceptions.RequestException:
            raise RuntimeError(
                "Cannot connect to QuickCommerceAPI. "
                "Check your internet connection."
            )

        except ValueError:
            raise RuntimeError(
                "Invalid JSON response from QuickCommerceAPI."
            )

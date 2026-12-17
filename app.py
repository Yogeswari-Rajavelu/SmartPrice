from uuid import uuid4
from flask import Flask, render_template, request, redirect, url_for
from database import get_price_history
from agents.orchestrator import SmartPriceOrchestrator

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 2 * 1024 * 1024

# Short-lived process cache prevents a browser refresh from resubmitting a paid API search.
SEARCH_CACHE = {}
MAX_CACHED_SEARCHES = 15


def store_search(payload):
    search_id = uuid4().hex
    SEARCH_CACHE[search_id] = payload
    while len(SEARCH_CACHE) > MAX_CACHED_SEARCHES:
        SEARCH_CACHE.pop(next(iter(SEARCH_CACHE)))
    return search_id


@app.route("/", methods=["GET", "POST"])
def home():
    if request.method == "POST":
        keyword = request.form.get("keyword", "").strip()
        preference = request.form.get("preference", "best_value")
        if preference not in {"best_value", "lowest_price", "highest_quality"}:
            preference = "best_value"
        if not keyword:
            return render_template("index.html", error="Enter a product name to search.", keyword="", products=[])
        if len(keyword) > 120:
            return render_template("index.html", error="Search text must be 120 characters or fewer.", keyword=keyword[:120], products=[])

        try:
            orchestrator = SmartPriceOrchestrator()
            products = orchestrator.run(keyword, preference)
            client = orchestrator.search_agent.client
            if not products:
                return render_template(
                    "index.html",
                    error="No matching product offers were found. Try a more specific model name, such as Samsung Galaxy S25 256GB.",
                    keyword=keyword,
                    products=[],
                    preference=preference,
                )

            payload = {
                "keyword": keyword,
                "preference": preference,
                "products": products,
                "credits_remaining": getattr(client, "credits_remaining", None),
                "credits_used": getattr(client, "credit_cost", None),
                "failed_platforms": getattr(client, "failed_platforms", []),
            }
            search_id = store_search(payload)
            return redirect(url_for("home", search_id=search_id), code=303)

        except Exception as exc:
            app.logger.exception("SmartPrice search failed")
            # Keep the detailed exception in the server log, not in the public page.
            safe_message = str(exc)
            if "QUICKCOMMERCE_API_KEY" in safe_message:
                message = "QuickCommerceAPI key is missing. Add it to your local .env file."
            elif "Invalid API key" in safe_message or "401" in safe_message:
                message = "QuickCommerceAPI rejected the key. Check the API key in .env."
            elif "credits" in safe_message.lower() or "402" in safe_message:
                message = "QuickCommerceAPI credits are exhausted. No payment was made."
            else:
                message = "The search could not be completed. Check your internet, API settings and terminal log."
            return render_template("index.html", error=message, keyword=keyword, products=[], preference=preference)

    search_id = request.args.get("search_id", "")
    payload = SEARCH_CACHE.get(search_id) if search_id else None
    if payload:
        products = payload["products"]
        lowest_offer = next((p for p in products if p.get("is_lowest_price")), None)
        best_quality = next((p for p in products if p.get("is_best_quality")), None)
        best_value = next((p for p in products if p.get("is_best_value")), None)
        return render_template(
            "index.html",
            keyword=payload["keyword"],
            preference=payload["preference"],
            products=products,
            lowest_offer=lowest_offer,
            best_quality=best_quality,
            best_value=best_value,
            credits_remaining=payload.get("credits_remaining"),
            credits_used=payload.get("credits_used"),
            failed_platforms=payload.get("failed_platforms", []),
            comparison_message=(products[0].get("comparison_message") if products else None),
        )

    return render_template("index.html", keyword="", products=[], preference="best_value")


@app.route("/price-history/<path:product_name>")
def price_history(product_name):
    try:
        history = get_price_history(product_name)
        error = None
    except Exception:
        app.logger.exception("Could not load price history")
        history = []
        error = "Price history is unavailable. Check your MySQL connection and table setup."

    chart_labels = [str(row["recorded_at"]) for row in history]
    chart_values = [float(row["total_cost"] if row["total_cost"] is not None else row["price"] or 0) for row in history]
    return render_template(
        "price_history.html",
        history=history,
        product_name=product_name,
        chart_labels=chart_labels,
        chart_values=chart_values,
        error=error,
    )


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)

SMARTPRICE - UPDATED PROJECT PACKAGE

WHAT THIS PROJECT DOES
- Searches Amazon, Flipkart and Meesho through the configured QuickCommerceAPI account when a user submits a search.
- Filters the returned results against the requested product model and variant.
- Compares returned listed prices; delivery is included only when the source supplies delivery charges for every compared offer.
- Shows available marketplace ratings and review counts, a transparent partial quality indicator, a lowest-price offer and a best-value offer.
- Provides direct marketplace product links when the API returns them.
- Records product/price observations in the existing MySQL database when it is configured.

IMPORTANT CREDIT-SAVING BEHAVIOUR
- Loading the home page does not call QuickCommerceAPI.
- Submitting a product search makes one grouped API request.
- The result page uses Post/Redirect/Get and an in-memory result cache. Refreshing that result page does not resubmit the search while the Flask process remains running.
- test_pipeline.py and test_mobile_catalogue.py are offline tests and do not call QuickCommerceAPI.
- test_quickcommerce.py and test_smartprice.py are live API tests and are disabled unless ALLOW_LIVE_API_TEST=yes is set intentionally.
- Never run repeated live tests unnecessarily. All users of a deployed application will use the same server-side API account/credits unless you design separate accounts.

SECURITY
- This package does not include .env or .venv.
- Copy .env.example to .env and enter your own database password and API key.
- Never upload .env to GitHub or share it in screenshots/chat.
- Keep your API key on the Flask server; do not put it in HTML or browser JavaScript.
- If you previously shared a ZIP containing credentials, rotate those credentials.

SETUP IN VS CODE (WINDOWS)
1. Extract this ZIP and open the extracted SMARTPRICE folder in VS Code.
2. Open Terminal > New Terminal.
3. Create a virtual environment if needed:
   py -3.9 -m venv .venv
4. Activate it:
   .venv\Scripts\Activate.ps1
5. Install packages:
   python -m pip install -r requirements.txt
6. Copy .env.example to a new file named .env.
7. Fill DB_HOST, DB_USER, DB_PASSWORD, DB_NAME, QUICKCOMMERCE_API_KEY, SMARTPRICE_LAT and SMARTPRICE_LON.
8. Ensure MySQL is running and the `smartprice` database/tables from your existing setup are present.
9. Run the offline tests first (no credits used):
   python test_pipeline.py
   python test_mobile_catalogue.py
10. Start the web app:
   python app.py
11. Open http://127.0.0.1:5000

DATABASE
The project uses your existing `smartprice` database and existing `products`, `seller_offers` and `price_history` tables. It does not run schema creation automatically. Your current tables must allow NULL in seller_offers.delivery_charge, price_history.delivery_charge and price_history.quality_score as verified in your MySQL screenshots.

PRICE AND QUALITY NOTES
- When delivery charges are unavailable, SmartPrice compares listed product prices only and tells users to verify delivery at checkout. It does not describe a listed price as a delivered total.
- The current quality indicator is based on the rating and review count fields returned by the provider, plus any additional quality fields actually supplied. It is not an independent technical inspection or seller audit. Missing information is not invented.
- Prices, product variants, availability, seller information and links can change. Verify them on the marketplace before purchase.
- The image falls back to a local placeholder when the API does not return a product image.

DEPLOYMENT
This package is prepared for local testing first. For deployment, configure the same environment variables securely in the hosting provider's secret/environment settings. Do not upload .env. Protect the search endpoint with sensible rate limits/authentication before sharing publicly, because searches consume the server's API credits.

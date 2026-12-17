# SmartPrice – Multi-Agent Intelligent Price Comparison System

## 1. Project Overview

SmartPrice is a web-based product price comparison system developed using Python and Flask. It helps users compare product prices, evaluate product quality, track price history, and identify the cheapest and best-value products.

The system follows a multi-agent architecture where multiple Python agents perform different tasks and work together through a central orchestrator.

## 2. Key Features

- Product Search
- Product Details and Ratings
- Multi-Seller Price Comparison
- Delivery Charge Calculation
- Total Price Calculation
- Product Quality Analysis
- Price History Tracking
- Cheapest Product Recommendation
- Best-Value Product Recommendation

## 3. Multi-Agent Architecture

1. Product Search Agent – Searches for products based on user input.
2. Data Validation Agent – Validates product information.
3. Price Comparison Agent – Compares product prices and delivery charges.
4. Quality Analysis Agent – Evaluates product quality using available ratings and details.
5. Price Tracking Agent – Tracks and stores product price history.
6. Recommendation Agent – Identifies the cheapest and best-value products.

### SmartPrice Orchestrator

The orchestrator coordinates all six agents and manages the complete product comparison workflow.

## 4. Technologies Used

**Frontend**
- HTML
- CSS
- JavaScript

**Backend**
- Python
- Flask

**Database**
- MySQL

## 5. Project Structure

SmartPrice/
- agents/
- templates/
- static/
- app.py
- database.py
- requirements.txt
- README.md

## 6. Application Workflow

1. User enters a product name.
2. Product Search Agent searches for matching products.
3. Data Validation Agent checks product information.
4. Price Comparison Agent calculates total prices.
5. Quality Analysis Agent evaluates product quality.
6. Price Tracking Agent stores price history.
7. Recommendation Agent identifies the best options.
8. Results are displayed on the website.

## 7. Project Status

Under Development

## 8. Developer

Yogeswari
## 9. Application Screenshots

### SmartPrice Screenshot 1
![SmartPrice Screenshot 2](screenshots/Screenshot%202026-12-17%20215018.png)

### SmartPrice Screenshot 2
![SmartPrice Screenshot 1](screenshots/Screenshot%202026-12-17%20215104.png)

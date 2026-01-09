#  Data Lies Detector

##  Project Overview

**Data Lies Detector** is an advanced analytics engineering tool designed to identify misleading metrics in business dashboards. In modern SaaS and E-commerce environments, aggregate metrics often hide critical issues due to **Simpson’s Paradox**, **Aggregation Bias**, or **Vanity Metrics**.
Unlike static dashboards, this tool is **Universal**. It accepts **any raw dataset** (CSV or Excel), automatically sanitizes messy formats (currency symbols, text), and allows users to dynamically map their columns to the audit engine.
> **"Stop trusting the 'Green' arrows blindly. Quantify your dashboard's integrity."**
---
##  Key Features

###  1. Universal Data Loader
* **Accepts All Formats:** Drag-and-drop support for `.csv`, `.xlsx`, and `.xls` files.
* **Schema Agnostic:** Works with any dataset structure (SaaS, Retail, Finance, Marketing).

###  2. Smart Data Sanitizer
* **Auto-Cleaning:** Automatically detects and removes currency symbols (`$`, `€`), percentage signs (`%`), and thousands separators (`,`) from numeric columns.
* **Robust Date Parsing:** Intelligent handling of various date formats (ISO, US, EU) using error coercion.

###  3. Dynamic Column Mapping
* **No Hardcoding:** The UI allows users to map their specific columns (e.g., "Order Date", "Region", "Net Profit") to the analysis engine interactively.
* **Auto-Suggest:** The system attempts to guess the correct columns based on common naming conventions to save time.

###  4. KPI Trust Scoring Engine
A transparent algorithm that assigns a **0–100 Trust Score** based on:
* **Simpson’s Paradox:** Detecting when global trends contradict subgroup trends.
* **Vanity Penalties:** Flagging unbounded cumulative metrics that "always go up."
* **Volatility Checks:** Penalizing metrics with extreme standard deviation.
---
##  Installation & Setup
### Prerequisites
* Python 3.8 or higher
### 1. Clone the Repository
cd data-lies-detector
### 2. Install DependenciesBashpip install -r requirements.txt
Note: Ensure openpyxl is installed to enable Excel file support.
### 3. Run the Application
streamlit run app.py

DISHA GUPTA

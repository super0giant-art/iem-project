# Smart Inventory Optimization and Reorder Management System

A Streamlit-based IEM decision-support prototype for inventory analytics and replenishment planning.

## Features
- Inventory health dashboard
- SKU-level EOQ, safety stock and reorder point calculations
- ABC inventory classification
- Simple moving-average demand baseline
- Ordering and cycle-stock holding cost estimates
- CSV upload/download and stock what-if scenario
- Methodology, assumptions and limitations inside the app

## Run locally (Windows)
1. Install Python 3.10 or newer from python.org.
2. Extract this ZIP folder.
3. Open Command Prompt in the extracted `smart_inventory_optimization` folder.
4. Run:
   ```bash
   py -m venv .venv
   .venv\Scripts\activate
   pip install -r requirements.txt
   streamlit run app.py
   ```
5. The app should open in your browser. If it does not, open the local address printed in Command Prompt.

## Data files
- `data/sample_inventory.csv`: one row per SKU, containing stock, cost, lead-time and demand parameters.
- `data/sales_history.csv`: monthly historical demand per SKU.

Both datasets are simulated for demonstration. They are not actual company records.

## Key equations
- EOQ = sqrt(2DS / H)
- Safety stock = z × daily demand standard deviation × sqrt(lead time)
- Reorder point = average daily demand × lead time + safety stock
- Annual consumption value = annual demand × unit cost
- Moving average forecast = mean of the latest N monthly demand observations

## Important limitations
This is a prototype and not a production-grade inventory control system. It does not persist uploaded changes after the session, issue purchase orders, connect to ERP systems, account for quantity discounts, or model variable lead times and correlated demand. Validate assumptions and outputs before real operational use.

# Project Guide: Smart Inventory Optimization and Reorder Management System

## 1. Project aim
To develop a decision-support application that uses inventory parameters and demand history to estimate replenishment quantities, buffer stock, reorder triggers, inventory priorities and relevant inventory costs.

## 2. Problem statement
Organizations need to balance the cost of holding inventory against the risk of running out of stock. Excess stock ties up working capital and increases storage and obsolescence exposure, while insufficient stock can interrupt operations and delay customer orders. This project demonstrates a structured approach to inventory analysis using EOQ, safety stock, reorder point, ABC classification and demand trend analysis.

## 3. Objectives
1. Monitor stock position and inventory value across multiple SKUs.
2. Estimate economic order quantities using the classical EOQ model.
3. Estimate safety stock and reorder points for a selected service-level assumption.
4. Prioritize inventory using ABC classification based on annual consumption value.
5. Visualize demand history and a simple moving-average forecast.
6. Estimate relevant annual ordering and cycle-stock holding costs.
7. Provide a user-facing prototype that supports scenario analysis.

## 4. Methodology
1. Define the inventory master fields and demand history structure.
2. Load and validate inventory and demand data.
3. Calculate average daily demand from annual demand and working days.
4. Calculate EOQ using annual demand, ordering cost and annual holding cost per unit.
5. Calculate safety stock from a selected service level, daily demand standard deviation and lead time.
6. Calculate reorder point as expected lead-time demand plus safety stock.
7. Rank SKUs by annual consumption value and assign ABC classes.
8. Calculate a moving-average demand baseline from the most recent months.
9. Estimate ordering and cycle-stock holding costs at EOQ.
10. Compare stock on hand against reorder point and flag items for action.

## 5. Equations and concepts

### Economic Order Quantity (EOQ)
EOQ = √(2DS/H)

- D: annual demand in units/year
- S: ordering cost per order in ₹/order
- H: annual holding cost per unit in ₹/unit/year

The app models H = unit purchase cost × annual holding-cost rate. EOQ balances ordering cost and cycle-stock holding cost under classical assumptions.

### Safety stock
Safety stock = z × σd × √L

- z: standard normal factor for the selected cycle service level
- σd: standard deviation of daily demand
- L: replenishment lead time in days

This form assumes daily demand variation is independent and lead time is fixed. If lead time is variable, or demand and lead time both vary, a different formula is needed.

### Reorder point (ROP)
ROP = d̄ × L + safety stock

- d̄: average daily demand
- L: lead time in days

The reorder point is the inventory position threshold that triggers replenishment. In a real system, inventory position is usually on-hand + on-order − backorders, not only on-hand stock. This prototype compares on-hand stock as a simplified demonstration.

### ABC analysis
Annual consumption value = annual demand × unit cost.

Items are sorted by annual consumption value. The prototype uses conventional cumulative-value cutoffs: A up to 80%, B from 80% to 95%, C beyond 95%. These are heuristics and should be tailored to the organization.

### Moving-average forecast
Forecast for next month = average demand over the latest N months.

This is a simple baseline. It smooths short-term noise but can lag when demand trends or seasonality change. It should be evaluated using a chronological holdout and forecast error metrics such as MAE or MAPE. MAPE is unsuitable when actual demand is zero.

### Inventory turnover
Inventory turnover is commonly calculated as cost of goods sold divided by average inventory value over a period. The current prototype does not calculate this metric because a reliable COGS and average inventory history are not included.

## 6. Data dictionary

### sample_inventory.csv
- SKU: unique stock keeping unit identifier
- Product: product or component name
- Category: broad inventory category
- Unit: measurement unit
- Current_Stock: current on-hand quantity
- Unit_Cost_INR: unit acquisition cost in rupees
- Annual_Order_Cost_INR: estimated administrative/setup cost per replenishment order
- Lead_Time_Days: expected replenishment lead time
- Daily_Demand_StdDev: standard deviation of daily demand
- Annual_Demand_Units: estimated annual demand
- Supplier: illustrative supplier label

### sales_history.csv
- SKU: product identifier
- Product: product name
- Month: month of observation
- Demand_Units: observed/simulated demand during the month

## 7. Demonstration design
Use a sample SKU and change its current stock in Data Management. Observe how its status changes relative to the reorder point. Change service level in the sidebar and observe how safety stock and reorder point respond. Change the holding-cost rate and observe the EOQ and estimated relevant costs. These are controlled what-if demonstrations, not proof of real-world savings.

## 8. Validation plan
- Check EOQ manually for one SKU using the equation and units.
- Check safety stock and reorder point manually.
- Confirm ABC classes follow descending annual consumption value and cumulative thresholds.
- Compare moving-average output against a naive forecast on a chronological holdout.
- Test zero demand, zero costs, missing values, duplicate SKUs and negative inputs.
- Confirm the application displays clear validation errors for invalid uploaded data.

## 9. Limitations
- The dataset is simulated, not obtained from a real company.
- The EOQ model assumes stable demand and cost, fixed ordering cost, no quantity discounts and no capacity constraints.
- The safety-stock model assumes fixed lead time and independent daily demand.
- The reorder status uses on-hand stock rather than full inventory position.
- The moving average is a baseline, not a sophisticated AI model.
- No purchase orders, authentication, audit trail or permanent database are implemented.
- Cost analysis excludes shortage, obsolescence, warehouse capacity and purchase costs.

## 10. Future enhancements
1. Add a transaction ledger and inventory-position calculation.
2. Add supplier-specific minimum order quantities and quantity discounts.
3. Add lead-time variability and service-level simulation.
4. Back-test forecasting models and compare seasonal naive, moving average and exponential smoothing.
5. Add ABC-XYZ analysis using demand variability.
6. Add database persistence, user roles and audit logs.
7. Validate the model using anonymized data from a real business.

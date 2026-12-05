# Retail KPI dictionary

**Revenue:** Only orders with status `completed` or `shipped` contribute to reported revenue. `returned` and `cancelled` orders contribute zero. Revenue equals quantity multiplied by historical unit selling price; the figures are shown in CAD for the fictional retailer.

**Average order value (AOV):** Revenue divided by the number of revenue-eligible order rows (each row represents one single-product order). AOV is not average item price.

**Gross profit and gross margin:** Gross profit equals recognized revenue minus recorded unit costs multiplied by quantity. Gross margin percentage equals gross profit divided by revenue multiplied by 100. This is before fulfillment, tax, marketing, payroll and other operating expenses.

**Return rate:** Number of orders with status `returned` divided by all orders in the selected period, including cancelled orders. It is an order-count return rate, not a revenue-weighted return rate.

**Active customers:** Distinct customers with at least one `completed` or `shipped` order in the selected time window.

**Time windows:** The dashboard filters backward from the most recent order date in the imported data, not from the current computer date. The sample dataset is fictional and ends in October 2026.

**Segments:** Champions have at least 8 eligible orders, spend in the top quartile and an order within 60 days of the reference date. Loyal have at least 8 orders and an order within 90 days. At Risk have no order for over 120 days but spent at least the median. Recent have an order within 30 days. Others are Regular. Segment rules are descriptive heuristics, not a trained ML classifier.

# Synthetic data dictionary

## customers.csv / customers table

| Field | Meaning |
|---|---|
| customer_id | Synthetic unique customer identifier (`C0001` etc.) |
| signup_date | Invented customer signup date in ISO 8601 |
| region | Synthetic Canadian market assignment |

## products.csv / products table

| Field | Meaning |
|---|---|
| product_id | Unique product code |
| name | Fictional generic product label |
| category | Electronics / Home / Fitness / Office |
| price_cents | Item price in integer Canadian cents |
| cost_cents | Fictional per-item direct cost in integer Canadian cents |

## orders.csv / orders table

| Field | Meaning |
|---|---|
| order_id | Unique single-product order identifier |
| customer_id | Customer foreign key |
| product_id | Product foreign key |
| order_date | Fictional order date (`YYYY-MM-DD`) |
| quantity | Number of units of that product |
| unit_price_cents | Historical price at purchase, integer CAD cents |
| unit_cost_cents | Historical unit cost, integer CAD cents |
| status | `completed`, `shipped`, `returned`, `cancelled` |
| region | Region of order, copied from synthetic customer |
| channel | `Web`, `Mobile`, or `Marketplace` |

## events table

`event_id` is a caller-provided idempotency key. `event_type`, optional `customer_id`, JSON-serialized event metadata, and server timestamp are stored in the transactional SQL database. With `MONGODB_URI`, events are also mirrored to a NoSQL collection on a best-effort basis.

## Dataset assumptions

- Synthetic data: 240 customers, 20 products, 4,200 orders, Jan 2025–Oct 2026.
- Demand is deliberately varied by day of week, month and gradual growth to make analytics and forecasting demonstrable.
- One order corresponds to one product line, not a multi-item basket.
- No PII, payment information, refunds amounts, tax, shipping fees, coupons, inventory, or advertising spend.
- All units and dates are illustrative. **No factual inference about an actual retailer is possible.**

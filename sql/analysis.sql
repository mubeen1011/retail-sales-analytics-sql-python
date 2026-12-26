-- Revenue recognized on completed lines only. Returned orders excluded rather than modeled as refunds.
-- Money values are converted to integer cents to make aggregate reconciliation exact.
CREATE TABLE sales_clean (
 order_id TEXT PRIMARY KEY, order_date TEXT NOT NULL, region TEXT NOT NULL, channel TEXT NOT NULL,
 category TEXT NOT NULL, product TEXT NOT NULL, quantity INTEGER NOT NULL CHECK(quantity>0),
 unit_price_cents INTEGER NOT NULL, unit_cost_cents INTEGER NOT NULL,
 discount_pct INTEGER NOT NULL CHECK(discount_pct BETWEEN 0 AND 100), status TEXT NOT NULL
);
CREATE VIEW order_metrics AS
SELECT *, quantity*unit_price_cents AS list_value_cents,
 CAST(ROUND(quantity*unit_price_cents*(100-discount_pct)/100.0) AS INTEGER) AS net_revenue_cents,
 quantity*unit_cost_cents AS cost_cents
FROM sales_clean WHERE status='completed';

CREATE VIEW monthly_performance AS
SELECT substr(order_date,1,7) AS month, COUNT(*) AS orders,
 SUM(net_revenue_cents) AS revenue_cents,
 SUM(net_revenue_cents-cost_cents) AS gross_profit_cents
FROM order_metrics GROUP BY month ORDER BY month;

CREATE VIEW category_performance AS
SELECT category, COUNT(*) AS orders, SUM(net_revenue_cents) AS revenue_cents,
 SUM(net_revenue_cents-cost_cents) AS gross_profit_cents
FROM order_metrics GROUP BY category ORDER BY revenue_cents DESC;

CREATE VIEW regional_performance AS
SELECT region, COUNT(*) AS orders, SUM(net_revenue_cents) AS revenue_cents,
 SUM(net_revenue_cents-cost_cents) AS gross_profit_cents
FROM order_metrics GROUP BY region ORDER BY revenue_cents DESC;

CREATE VIEW channel_performance AS
SELECT channel, COUNT(*) AS orders, SUM(net_revenue_cents) AS revenue_cents,
 SUM(net_revenue_cents-cost_cents) AS gross_profit_cents
FROM order_metrics GROUP BY channel ORDER BY revenue_cents DESC;

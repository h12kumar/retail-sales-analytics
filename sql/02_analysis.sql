USE retail_db;

-- One view with all columns and calculations (only delivered orders)
CREATE OR REPLACE VIEW v_sales AS
SELECT o.order_id, o.order_date, o.customer_id, c.city,
       p.product_name, p.category, o.quantity, o.discount,
       o.quantity * p.unit_price * (1 - o.discount) AS revenue,
       o.quantity * (p.unit_price * (1 - o.discount) - p.unit_cost) AS profit
FROM orders o
JOIN customers c ON c.customer_id = o.customer_id
JOIN products  p ON p.product_id  = o.product_id
WHERE o.status = 'Delivered';

-- Q1. Overall KPIs
SELECT COUNT(*) AS total_orders,
       ROUND(SUM(revenue)) AS revenue,
       ROUND(SUM(profit)) AS profit,
       ROUND(AVG(revenue)) AS avg_order_value
FROM v_sales;

-- Q2. Monthly revenue and month-on-month growth
WITH monthly AS (
    SELECT DATE_FORMAT(order_date, '%Y-%m') AS sales_month, SUM(revenue) AS revenue
    FROM v_sales GROUP BY sales_month
)
SELECT sales_month, ROUND(revenue) AS revenue,
       ROUND(100 * (revenue - LAG(revenue) OVER (ORDER BY sales_month))
             / LAG(revenue) OVER (ORDER BY sales_month), 1) AS growth_pct
FROM monthly ORDER BY sales_month;

-- Q3. Category performance and profit margin
SELECT category, ROUND(SUM(revenue)) AS revenue,
       ROUND(100 * SUM(profit) / SUM(revenue), 1) AS margin_pct
FROM v_sales GROUP BY category ORDER BY revenue DESC;

-- Q4. Top 3 products in each category
WITH ranked AS (
    SELECT category, product_name, SUM(revenue) AS revenue,
           RANK() OVER (PARTITION BY category ORDER BY SUM(revenue) DESC) AS rnk
    FROM v_sales GROUP BY category, product_name
)
SELECT category, product_name, ROUND(revenue) AS revenue, rnk
FROM ranked WHERE rnk <= 3 ORDER BY category, rnk;

-- Q5. Customer segments (RFM: recency, frequency, monetary)
WITH rfm AS (
    SELECT customer_id,
           DATEDIFF((SELECT MAX(order_date) FROM v_sales), MAX(order_date)) AS recency,
           COUNT(*) AS frequency,
           SUM(revenue) AS monetary
    FROM v_sales GROUP BY customer_id
), scored AS (
    SELECT *,
           NTILE(4) OVER (ORDER BY recency DESC) AS r,
           NTILE(4) OVER (ORDER BY frequency)    AS f,
           NTILE(4) OVER (ORDER BY monetary)     AS m
    FROM rfm
)
SELECT CASE WHEN r >= 3 AND f >= 3 AND m >= 3 THEN 'Champions'
            WHEN r <= 2 AND m >= 3 THEN 'At Risk (high value)'
            WHEN r >= 3 THEN 'Recent'
            ELSE 'Low Engagement' END AS segment,
       COUNT(*) AS customers, ROUND(SUM(monetary)) AS revenue
FROM scored GROUP BY segment ORDER BY revenue DESC;

-- Q6. Return and cancellation rate by category
SELECT p.category,
       ROUND(100 * AVG(o.status = 'Returned'), 1)  AS return_pct,
       ROUND(100 * AVG(o.status = 'Cancelled'), 1) AS cancel_pct
FROM orders o JOIN products p USING (product_id)
GROUP BY p.category ORDER BY return_pct DESC;

-- Q7. Effect of discount on margin
SELECT discount, COUNT(*) AS orders_count,
       ROUND(100 * SUM(profit) / SUM(revenue), 1) AS margin_pct
FROM v_sales GROUP BY discount ORDER BY discount;

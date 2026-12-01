
-- 1. Transaction performance overview
SELECT
    COUNT(*) AS total_transactions,
    COUNT(*) FILTER (WHERE status = 'successful') AS successful,
    COUNT(*) FILTER (WHERE status = 'failed') AS failed,
    COUNT(*) FILTER (WHERE status = 'reversed') AS reversed,
    ROUND(
        100.0 * COUNT(*) FILTER (WHERE status = 'successful')
        / COUNT(*), 2
    ) AS success_rate_pct,
    SUM(amount) AS total_transaction_value
FROM transactions;


-- 2. Transaction performance by channel
SELECT
    channel,
    COUNT(*) AS transaction_count,
    SUM(amount) AS total_value,
    ROUND(AVG(amount), 2) AS average_amount
FROM transactions
GROUP BY channel
ORDER BY total_value DESC;


-- 3. Customer transaction ranking
SELECT
    c.customer_id,
    c.full_name,
    COUNT(t.transaction_id) AS transaction_count,
    COALESCE(SUM(t.amount), 0) AS total_value
FROM customers c
LEFT JOIN transactions t
    ON c.customer_id = t.customer_id
GROUP BY c.customer_id, c.full_name
ORDER BY total_value DESC
LIMIT 10;


-- 4. Daily transaction trends using a CTE
WITH daily_activity AS (
    SELECT
        DATE(created_at) AS transaction_date,
        COUNT(*) AS transaction_count,
        SUM(amount) AS transaction_value
    FROM transactions
    GROUP BY DATE(created_at)
)
SELECT *
FROM daily_activity
ORDER BY transaction_date;


-- 5. Daily cumulative transaction value
WITH daily_activity AS (
    SELECT
        DATE(created_at) AS transaction_date,
        SUM(amount) AS daily_value
    FROM transactions
    WHERE status = 'successful'
    GROUP BY DATE(created_at)
)
SELECT
    transaction_date,
    daily_value,
    SUM(daily_value) OVER (
        ORDER BY transaction_date
        ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
    ) AS cumulative_value
FROM daily_activity
ORDER BY transaction_date;

--6. Inspect query performance by analysing execution plans
EXPLAIN ANALYZE
SELECT *
FROM transactions
WHERE customer_id = 'CUST-00001';

EXPLAIN ANALYZE
SELECT *
FROM transactions
WHERE status = 'successful';

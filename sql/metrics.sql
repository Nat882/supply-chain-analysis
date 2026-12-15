-- Dates are calendar dates for delivery SLA; duration metrics use timestamps.
CREATE VIEW eligible_orders AS
SELECT order_id, order_purchase_timestamp, order_approved_at,
       order_delivered_carrier_date, order_delivered_customer_date,
       order_estimated_delivery_date,
       CASE WHEN date(order_delivered_customer_date) >
                 date(order_estimated_delivery_date) THEN 1 ELSE 0 END AS late,
       max(0, julianday(date(order_delivered_customer_date)) -
              julianday(date(order_estimated_delivery_date))) AS days_late,
       julianday(order_delivered_customer_date) -
           julianday(order_purchase_timestamp) AS lead_days
FROM orders
WHERE order_status = 'delivered'
  AND julianday(order_purchase_timestamp) IS NOT NULL
  AND julianday(order_delivered_customer_date) IS NOT NULL
  AND julianday(order_estimated_delivery_date) IS NOT NULL
  AND julianday(order_delivered_customer_date) >= julianday(order_purchase_timestamp);

CREATE VIEW eligible_items AS
SELECT e.*, i.order_item_id, i.seller_id, i.product_id,
       COALESCE(c.product_category_name_english,p.product_category_name,'Unknown') AS category,
       COALESCE(s.seller_state,'Unknown') AS seller_state,
       CAST(i.price AS REAL) AS price, i.shipping_limit_date
FROM eligible_orders e
JOIN order_items i ON e.order_id = i.order_id
LEFT JOIN sellers s ON i.seller_id = s.seller_id
LEFT JOIN products p ON i.product_id = p.product_id
LEFT JOIN categories c ON p.product_category_name = c.product_category_name;

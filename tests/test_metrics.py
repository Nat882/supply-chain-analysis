import unittest
import sqlite3
from pathlib import Path
import pandas as pd
from analyse import segment, stage_analysis

class MetricTests(unittest.TestCase):
    def test_calendar_day_and_order_grain(self):
        with sqlite3.connect(":memory:") as c:
            c.executescript("""
            CREATE TABLE orders(order_id,order_status,order_purchase_timestamp,order_approved_at,
            order_delivered_carrier_date,order_delivered_customer_date,order_estimated_delivery_date);
            INSERT INTO orders VALUES
            ('a','delivered','2018-01-01',NULL,NULL,'2018-01-03 14:00','2018-01-03'),
            ('b','delivered','2018-01-01',NULL,NULL,'2018-01-05','2018-01-03'),
            ('c','canceled','2018-01-01',NULL,NULL,NULL,'2018-01-03');
            CREATE TABLE order_items(order_id,order_item_id,seller_id,product_id,price,shipping_limit_date);
            INSERT INTO order_items VALUES ('a',1,'s','p',100,NULL),('a',2,'s','p',50,NULL),('b',1,'s','p',200,NULL);
            CREATE TABLE sellers(seller_id,seller_state);
            INSERT INTO sellers VALUES ('s','SP');
            CREATE TABLE products(product_id,product_category_name);
            INSERT INTO products VALUES ('p','audio');
            CREATE TABLE categories(product_category_name,product_category_name_english);
            INSERT INTO categories VALUES ('audio','audio');
            """)
            c.executescript((Path(__file__).resolve().parents[1]/"sql"/"metrics.sql").read_text())
            orders = pd.read_sql_query("SELECT * FROM eligible_orders ORDER BY order_id",c)
            items = pd.read_sql_query("SELECT * FROM eligible_items",c)
            self.assertEqual(orders.late.tolist(),[0,1])
            self.assertEqual(orders.days_late.tolist(),[0,2])
            result = segment(items,"category").iloc[0]
            self.assertEqual(result.orders,2)
            self.assertEqual(result.delay_rate_pct,50)
            self.assertEqual(result.avg_days_late,2)
            self.assertEqual(result.sales,350)
            self.assertEqual(result.delayed_sales,200)

    def test_invalid_stage_timestamps(self):
        orders = pd.DataFrame({"order_id":["a","b"], "late":[0,1],
          "order_purchase_timestamp":["2018-01-01","2018-01-01"],
          "order_approved_at":["2018-01-02","2018-01-02"],
          "order_delivered_carrier_date":["2018-01-03","2018-01-01"],
          "order_delivered_customer_date":["2018-01-05","2018-01-05"]})
        _,summary,count = stage_analysis(orders)
        self.assertEqual(count,1)
        self.assertEqual(summary.iloc[0].transit_days,2)

if __name__ == "__main__":
    unittest.main()

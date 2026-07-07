import psycopg2
import pandas as pd
conn = psycopg2.connect(
    host = "localhost",
    database ="olist_ecommerce",
    user="postgres",
    password ="1234"
)
print("connection successfull")
# Query 1 - Monthly Revenue Trend
query1 = """
SELECT 
    DATE_TRUNC('month', o.order_purchase_timestamp) AS month,
    ROUND(SUM(oi.price)::numeric, 2) AS total_revenue,
    COUNT(DISTINCT o.order_id) AS total_orders
FROM orders o
JOIN order_items oi ON o.order_id = oi.order_id
WHERE o.order_status = 'delivered'
GROUP BY DATE_TRUNC('month', o.order_purchase_timestamp)
ORDER BY month;
"""

df_revenue = pd.read_sql(query1, conn)
print(df_revenue.head())
print(df_revenue.shape)
import matplotlib.pyplot as plt

plt.figure(figsize=(12, 5))
plt.plot(df_revenue['month'], df_revenue['total_revenue'], marker='o', color='RED')
plt.title('Monthly Revenue Trend')
plt.xlabel('Month')
plt.ylabel('Total Revenue')
plt.xticks(rotation=45)
plt.tight_layout()
plt.show()
#top 10 state 
 
query2 = """
SELECT 
    c.customer_state,
    ROUND(SUM(oi.price)::numeric, 2) AS total_revenue,
    COUNT(DISTINCT o.order_id) AS total_orders
FROM orders o
JOIN order_items oi ON o.order_id = oi.order_id
JOIN customers c ON o.customer_id = c.customer_id
WHERE o.order_status = 'delivered'
GROUP BY c.customer_state
ORDER BY total_revenue DESC
LIMIT 10;
 """
df_states = pd.read_sql(query2,conn)
print(df_states.head(10))
plt.figure(figsize=(10, 5))
plt.bar(df_states['customer_state'], df_states['total_revenue'], color='steelblue')
plt.title('Top 10 States by Revenue')
plt.xlabel('State')
plt.ylabel('Total Revenue')
plt.tight_layout()
plt.show()
query3 = """
SELECT 
    p.product_category_name,
    ROUND(SUM(oi.price)::numeric, 2) AS total_revenue,
    COUNT(oi.order_item_id) AS total_orders
FROM order_items oi
JOIN products p ON oi.product_id = p.product_id
JOIN orders o ON oi.order_id = o.order_id
WHERE o.order_status = 'delivered'
AND p.product_category_name IS NOT NULL
GROUP BY p.product_category_name
ORDER BY total_revenue DESC
LIMIT 10;
"""

df_categories = pd.read_sql(query3, conn)
print(df_categories.head(10))
plt.figure(figsize=(12, 5))
plt.barh(df_categories['product_category_name'], df_categories['total_revenue'], color='green')
plt.title('Top 10 Product Categories by Revenue')
plt.xlabel('Total Revenue')
plt.tight_layout()
plt.show()
query4 = """
SELECT 
    order_id,
    order_delivered_customer_date,
    order_estimated_delivery_date,
    (order_delivered_customer_date - order_estimated_delivery_date) AS delay
FROM orders
WHERE order_status = 'delivered'
AND order_delivered_customer_date > order_estimated_delivery_date
"""

df_delay = pd.read_sql(query4, conn)
print(df_delay.shape)
print(df_delay.head())
# Delay ko days mein convert karo
df_delay['delay_days'] = df_delay['delay'].dt.days

plt.figure(figsize=(10, 5))
plt.hist(df_delay['delay_days'], bins=30, color='red', edgecolor='black')
plt.title('Delivery Delay Distribution')
plt.xlabel('Delay (Days)')
plt.ylabel('Number of Orders')
plt.tight_layout()
plt.show()
query5 = """
SELECT 
    review_score,
    COUNT(review_id) AS total_reviews
FROM order_reviews
GROUP BY review_score
ORDER BY review_score;
"""

df_reviews = pd.read_sql(query5, conn)
print(df_reviews)
plt.figure(figsize=(8,5))
plt.bar(df_reviews['review_score'],df_reviews['total_reviews'])
plt.title('Customer Review Score Distribution')
plt.xlabel('Review Score')
plt.ylabel('Total Reviews')
plt.xticks([1,2,3,4,5])
plt.tight_layout()
plt.show()
# Export to CSV for Power BI
df_revenue.to_csv('revenue_trend.csv', index=False)
df_states.to_csv('states_revenue.csv', index=False)
df_categories.to_csv('categories_revenue.csv', index=False)
df_delay.to_csv('delivery_delay.csv', index=False)
df_reviews.to_csv('review_scores.csv', index=False)

print("All CSVs exported!")
import pandas as pd
import sqlite3

orders = pd.read_csv('orders.csv')

users = pd.read_json('users.json')

conn = sqlite3.connect(':memory:')
with open('restaurants.sql', 'r') as f:
    sql_script = f.read()
conn.executescript(sql_script)
restaurants = pd.read_sql_query("SELECT * FROM restaurants", conn)
conn.close()

df = pd.merge(orders, users, on='user_id', how='left')
df = pd.merge(df, restaurants, on='restaurant_id', how='left', suffixes=('_order', '_rest'))

df['order_date'] = pd.to_datetime(df['order_date'], format='%d-%m-%Y')
gold_df = df[df['membership'] == 'Gold']


# 1. City with highest total revenue from Gold members
mcq1 = gold_df.groupby('city')['total_amount'].sum().idxmax()

# 2. Cuisine with highest average order value
mcq2 = df.groupby('cuisine')['total_amount'].mean().idxmax()

# 3. Distinct users with total spent > 1000
user_total = df.groupby('user_id')['total_amount'].sum()
count_1000 = (user_total > 1000).sum()

# 4. Rating range generated the highest total revenue
def get_rating_range(r):
    if 3.0 <= r <= 3.5: return '3.0 – 3.5'
    if 3.6 <= r <= 4.0: return '3.6 – 4.0'
    if 4.1 <= r <= 4.5: return '4.1 – 4.5'
    if 4.6 <= r <= 5.0: return '4.6 – 5.0'
    return 'Other'
df['rating_range'] = df['rating'].apply(get_rating_range)
mcq4 = df.groupby('rating_range')['total_amount'].sum().idxmax()

# 5. Gold members, highest average order value city
mcq5 = gold_df.groupby('city')['total_amount'].mean().idxmax()

# 6. Cuisine with lowest number of distinct restaurants
mcq6 = df.groupby('cuisine')['restaurant_id'].nunique().idxmin()

# 7. Percentage of total orders by Gold members
mcq7 = round((len(gold_df) / len(df)) * 100)

# 8. Restaurant with highest avg order value but < 20 total orders
options_8 = ['Grand Cafe Punjabi', 'Grand Restaurant South Indian', 
             'Ruchi Mess Multicuisine', 'Ruchi Foods Chinese']
rest_stats = df.groupby('restaurant_name_order').agg(avg_val=('total_amount', 'mean'), count=('order_id', 'count'))
filtered_8 = rest_stats[(rest_stats['count'] < 20) & (rest_stats.index.isin(options_8))]
mcq8 = filtered_8['avg_val'].idxmax()

# 9. Highest revenue combination (Membership + Cuisine)
comb_options = [('Gold', 'Indian'), ('Gold', 'Italian'), ('Regular', 'Indian'), ('Regular', 'Chinese')]
comb_revs = {f"{m} + {c}": df[(df['membership']==m) & (df['cuisine']==c)]['total_amount'].sum() for m, c in comb_options}
mcq9 = max(comb_revs, key=comb_revs.get)

# 10. Quarter with highest revenue
df['quarter'] = df['order_date'].dt.quarter
mcq10 = f"Q{df.groupby('quarter')['total_amount'].sum().idxmax()}"

# --- Numerical Calculations ---
num1 = len(gold_df)
num2 = round(df[df['city'] == 'Hyderabad']['total_amount'].sum())
num3 = df['user_id'].nunique()
num4 = round(gold_df['total_amount'].mean(), 2)
num5 = len(df[df['rating'] >= 4.5])
num6 = len(gold_df[gold_df['city'] == mcq1])

# --- Print Results ---
print(f"MCQ 1: {mcq1}")
print(f"MCQ 2: {mcq2}")
print(f"MCQ 3: > 2000 (Count: {count_1000})")
print(f"MCQ 4: {mcq4}")
print(f"MCQ 5: {mcq5}")
print(f"MCQ 6: {mcq6}")
print(f"MCQ 7: {mcq7}%")
print(f"MCQ 8: {mcq8}")
print(f"MCQ 9: {mcq9}")
print(f"MCQ 10: {mcq10}")
print("-" * 20)
print(f"NUM 1: {num1}")
print(f"NUM 2: {num2}")
print(f"NUM 3: {num3}")
print(f"NUM 4: {num4}")
print(f"NUM 5: {num5}")
print(f"NUM 6: {num6}")
import pandas as pd
import sqlite3
import matplotlib.pyplot as plt
import seaborn as sns
import os

print("=" * 60)
print("   PROJECT 3 — BUSINESS SALES ANALYSIS")
print("=" * 60)

# ============================================================
# STEP 1 — LOAD CLEANED FILE
# ============================================================
file_path = input("\nPaste your CLEANED file path here: ")

if file_path.endswith('.csv'):
    df = pd.read_csv(file_path)
else:
    df = pd.read_excel(file_path)
print("✅ Cleaned file loaded:", df.shape)

# Fix duplicate columns
df.columns = df.columns.str.strip().str.lower()
df = df.loc[:, ~df.columns.duplicated()]

# Drop extra year/month columns if exist
for col in ['year.1', 'month.1']:
    if col in df.columns:
        df.drop(columns=[col], inplace=True)

print("✅ Duplicate columns removed!")
print("✅ Clean columns:", df.columns.tolist())

df['order_date'] = pd.to_datetime(df['order_date'], errors='coerce')
# Fix duplicate columns — remove all duplicates
df = df.loc[:, ~df.columns.duplicated()]

# Lowercase all column names
df.columns = df.columns.str.strip().str.lower()


print("✅ Columns after fix:", df.columns.tolist())

# Only add Month & Year if not already in file
if 'month' not in df.columns:
    df['month'] = df['order_date'].dt.to_period('M').astype(str)
if 'year' not in df.columns:
    df['year'] = df['order_date'].dt.year
print("✅ Columns after fix:", df.columns.tolist())

# ============================================================
# STEP 2 — SAVE TO SQL DATABASE
# ============================================================
output_dir = os.path.dirname(file_path)
db_path    = os.path.join(output_dir, 'sales_database.db')
conn       = sqlite3.connect(db_path)
df.to_sql('sales', conn, if_exists='replace', index=False)
print("✅ Data saved to SQL database!")

# ============================================================
# STEP 3 — SQL ANALYSIS
# ============================================================
print("\n" + "=" * 60)
print("   RUNNING SQL ANALYSIS...")
print("=" * 60)

# Q1 — Sales & Profit by Year
q1 = """
SELECT
    year,
    COUNT(*)                                    AS total_orders,
    ROUND(SUM(sales), 2)                        AS total_sales,
    ROUND(SUM(profit), 2)                       AS total_profit,
    ROUND(SUM(profit)/SUM(sales)*100, 2)        AS profit_margin_pct,
    ROUND(AVG(discount), 2)                     AS avg_discount
FROM sales
GROUP BY year
ORDER BY year
"""
df_year = pd.read_sql(q1, conn)
print("\n📊 Q1 — Sales & Profit by Year:")
print(df_year.to_string(index=False))

# Q2 — Monthly Sales Trend
q2 = """
SELECT
    month,
    ROUND(SUM(sales), 2)  AS total_sales,
    ROUND(SUM(profit), 2) AS total_profit,
    COUNT(*)              AS total_orders
FROM sales
GROUP BY month
ORDER BY month
"""
df_month = pd.read_sql(q2, conn)
print("\n📊 Q2 — Monthly Sales Trend:")
print(df_month.to_string(index=False))

# Q3 — Sales by Category
q3 = """
SELECT
    category,
    sub_category,
    COUNT(*)                                    AS total_orders,
    ROUND(SUM(sales), 2)                        AS total_sales,
    ROUND(SUM(profit), 2)                       AS total_profit,
    ROUND(SUM(profit)/SUM(sales)*100, 2)        AS profit_margin_pct,
    ROUND(AVG(discount), 2)                     AS avg_discount
FROM sales
GROUP BY category, sub_category
ORDER BY total_sales DESC
"""
df_category = pd.read_sql(q3, conn)
print("\n📊 Q3 — Sales by Category & Sub Category:")
print(df_category.to_string(index=False))

# Q4 — Top 10 Products by Sales
q4 = """
SELECT
    product_name,
    category,
    ROUND(SUM(sales), 2)  AS total_sales,
    ROUND(SUM(profit), 2) AS total_profit,
    COUNT(*)              AS total_orders
FROM sales
GROUP BY product_name, category
ORDER BY total_sales DESC
LIMIT 10
"""
df_products = pd.read_sql(q4, conn)
print("\n📊 Q4 — Top 10 Products by Sales:")
print(df_products.to_string(index=False))

# Q5 — Top 10 States by Sales
q5 = """
SELECT
    state,
    region,
    COUNT(*)              AS total_orders,
    ROUND(SUM(sales), 2)  AS total_sales,
    ROUND(SUM(profit), 2) AS total_profit
FROM sales
GROUP BY state, region
ORDER BY total_sales DESC
LIMIT 10
"""
df_state = pd.read_sql(q5, conn)
print("\n📊 Q5 — Top 10 States by Sales:")
print(df_state.to_string(index=False))

# Q6 — Sales by Segment
q6 = """
SELECT
    segment,
    COUNT(*)              AS total_orders,
    ROUND(SUM(sales), 2)  AS total_sales,
    ROUND(SUM(profit), 2) AS total_profit,
    ROUND(AVG(discount),2)AS avg_discount
FROM sales
GROUP BY segment
ORDER BY total_sales DESC
"""
df_segment = pd.read_sql(q6, conn)
print("\n📊 Q6 — Sales by Segment:")
print(df_segment.to_string(index=False))

# Q7 — Shipping Mode Analysis
q7 = """
SELECT
    ship_mode,
    COUNT(*)              AS total_orders,
    ROUND(SUM(sales), 2)  AS total_sales,
    ROUND(AVG(shipping_cost), 2) AS avg_shipping_cost
FROM sales
GROUP BY ship_mode
ORDER BY total_orders DESC
"""
df_ship = pd.read_sql(q7, conn)
print("\n📊 Q7 — Shipping Mode Analysis:")
print(df_ship.to_string(index=False))

# Q8 — Market Analysis
q8 = """
SELECT
    market,
    region,
    COUNT(*)              AS total_orders,
    ROUND(SUM(sales), 2)  AS total_sales,
    ROUND(SUM(profit), 2) AS total_profit
FROM sales
GROUP BY market, region
ORDER BY total_sales DESC
"""
df_market = pd.read_sql(q8, conn)
print("\n📊 Q8 — Market & Region Analysis:")
print(df_market.to_string(index=False))

print("\n✅ ALL SQL ANALYSIS COMPLETE!")

# ============================================================
# STEP 4 — CHARTS (matplotlib + seaborn)
# ============================================================
print("\n" + "=" * 60)
print("   GENERATING CHARTS...")
print("=" * 60)

charts_dir = os.path.join(output_dir, 'charts')
os.makedirs(charts_dir, exist_ok=True)

sns.set_theme(style='whitegrid')
colors = sns.color_palette('Blues_d', 10)

# Chart 1 — Sales & Profit by Year (Bar)
fig, ax = plt.subplots(figsize=(10, 6))
x       = range(len(df_year['year']))
width   = 0.35
ax.bar([i - width/2 for i in x], df_year['total_sales'],
       width, label='Total Sales', color='steelblue')
ax.bar([i + width/2 for i in x], df_year['total_profit'],
       width, label='Total Profit', color='coral')
ax.set_xticks(list(x))
ax.set_xticklabels(df_year['year'])
ax.set_title('Sales & Profit by Year', fontsize=16, fontweight='bold')
ax.set_xlabel('Year')
ax.set_ylabel('Amount ($)')
ax.legend()
plt.tight_layout()
plt.savefig(os.path.join(charts_dir, 'chart1_sales_by_year.png'), dpi=150)
plt.close()
print("✅ Chart 1 saved — Sales & Profit by Year")

# Chart 2 — Monthly Sales Trend (Line)
fig, ax = plt.subplots(figsize=(14, 6))
ax.plot(df_month['month'], df_month['total_sales'],
        marker='o', color='steelblue', linewidth=2, label='Sales')
ax.plot(df_month['month'], df_month['total_profit'],
        marker='s', color='coral', linewidth=2, label='Profit')
ax.set_title('Monthly Sales & Profit Trend', fontsize=16, fontweight='bold')
ax.set_xlabel('Month')
ax.set_ylabel('Amount ($)')
ax.legend()
plt.xticks(rotation=90)
plt.tight_layout()
plt.savefig(os.path.join(charts_dir, 'chart2_monthly_trend.png'), dpi=150)
plt.close()
print("✅ Chart 2 saved — Monthly Sales Trend")

# Chart 3 — Sales by Category (Bar)
fig, ax = plt.subplots(figsize=(10, 6))
sns.barplot(data=df_category, x='total_sales', y='sub_category',
            hue='category', palette='Blues_d', ax=ax)
ax.set_title('Sales by Category & Sub-Category', fontsize=16, fontweight='bold')
ax.set_xlabel('Total Sales ($)')
ax.set_ylabel('Sub Category')
plt.tight_layout()
plt.savefig(os.path.join(charts_dir, 'chart3_category_sales.png'), dpi=150)
plt.close()
print("✅ Chart 3 saved — Sales by Category")

# Chart 4 — Top 10 Products (Horizontal Bar)
fig, ax = plt.subplots(figsize=(12, 7))
sns.barplot(data=df_products, x='total_sales', y='product_name',
            palette='Blues_d', ax=ax)
ax.set_title('Top 10 Products by Sales', fontsize=16, fontweight='bold')
ax.set_xlabel('Total Sales ($)')
ax.set_ylabel('Product Name')
plt.tight_layout()
plt.savefig(os.path.join(charts_dir, 'chart4_top_products.png'), dpi=150)
plt.close()
print("✅ Chart 4 saved — Top 10 Products")

# Chart 5 — Top 10 States (Horizontal Bar)
fig, ax = plt.subplots(figsize=(10, 6))
sns.barplot(data=df_state, x='total_sales', y='state',
            palette='Blues_d', ax=ax)
ax.set_title('Top 10 States by Sales', fontsize=16, fontweight='bold')
ax.set_xlabel('Total Sales ($)')
ax.set_ylabel('State')
plt.tight_layout()
plt.savefig(os.path.join(charts_dir, 'chart5_top_states.png'), dpi=150)
plt.close()
print("✅ Chart 5 saved — Top 10 States")

# Chart 6 — Sales by Segment (Pie)
fig, ax = plt.subplots(figsize=(8, 8))
ax.pie(df_segment['total_sales'], labels=df_segment['segment'],
       autopct='%1.1f%%', colors=sns.color_palette('Blues_d', len(df_segment)),
       startangle=90)
ax.set_title('Sales by Segment', fontsize=16, fontweight='bold')
plt.tight_layout()
plt.savefig(os.path.join(charts_dir, 'chart6_segment_pie.png'), dpi=150)
plt.close()
print("✅ Chart 6 saved — Sales by Segment")

# Chart 7 — Shipping Mode (Bar)
fig, ax = plt.subplots(figsize=(10, 6))
sns.barplot(data=df_ship, x='ship_mode', y='total_orders',
            palette='Blues_d', ax=ax)
ax.set_title('Orders by Shipping Mode', fontsize=16, fontweight='bold')
ax.set_xlabel('Ship Mode')
ax.set_ylabel('Total Orders')
plt.tight_layout()
plt.savefig(os.path.join(charts_dir, 'chart7_shipping_mode.png'), dpi=150)
plt.close()
print("✅ Chart 7 saved — Shipping Mode")

# Chart 8 — Profit Margin by Year (Line)
fig, ax = plt.subplots(figsize=(10, 6))
ax.plot(df_year['year'], df_year['profit_margin_pct'],
        marker='o', color='green', linewidth=2)
ax.fill_between(df_year['year'], df_year['profit_margin_pct'],
                alpha=0.2, color='green')
ax.set_title('Profit Margin % by Year', fontsize=16, fontweight='bold')
ax.set_xlabel('Year')
ax.set_ylabel('Profit Margin %')
plt.tight_layout()
plt.savefig(os.path.join(charts_dir, 'chart8_profit_margin.png'), dpi=150)
plt.close()
print("✅ Chart 8 saved — Profit Margin %")

print("\n✅ ALL 8 CHARTS SAVED IN:", charts_dir)

# ============================================================
# STEP 5 — SAVE SQL RESULTS TO EXCEL (for Dashboard)
# ============================================================
analysis_path = file_path.replace('.xlsx', '_analysis.xlsx').replace('.csv', '_analysis.xlsx')

with pd.ExcelWriter(analysis_path, engine='openpyxl') as writer:
    df.to_excel(writer,          sheet_name='Cleaned Data',      index=False)
    df_year.to_excel(writer,     sheet_name='Sales by Year',     index=False)
    df_month.to_excel(writer,    sheet_name='Monthly Trend',     index=False)
    df_category.to_excel(writer, sheet_name='Category Analysis', index=False)
    df_products.to_excel(writer, sheet_name='Top 10 Products',   index=False)
    df_state.to_excel(writer,    sheet_name='Top 10 States',     index=False)
    df_segment.to_excel(writer,  sheet_name='Segment Analysis',  index=False)
    df_ship.to_excel(writer,     sheet_name='Shipping Analysis', index=False)
    df_market.to_excel(writer,   sheet_name='Market Analysis',   index=False)

print("\n✅ ALL RESULTS SAVED TO EXCEL!")
print("   File:", analysis_path)

# ============================================================
# STEP 6 — FINAL SUMMARY
# ============================================================
print("\n" + "=" * 60)
print("   FINAL PROJECT SUMMARY")
print("=" * 60)
print(f"   Total Rows          : {len(df):,}")
print(f"   Total Sales         : ${df['sales'].sum():,.2f}")
print(f"   Total Profit        : ${df['profit'].sum():,.2f}")
print(f"   Total Orders        : {len(df):,}")
print(f"   Total Categories    : {df['category'].nunique()}")
print(f"   Total Products      : {df['product_name'].nunique()}")
print(f"   Total States        : {df['state'].nunique()}")
print(f"   Total Markets       : {df['market'].nunique()}")
print(f"   Date Range          : {df['order_date'].min().date()} → {df['order_date'].max().date()}")
print("\n" + "=" * 60)
print("✅ PROJECT 3 COMPLETE! 🎉")
print("=" * 60)

conn.close()
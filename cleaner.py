import pandas as pd
import os

file_path = input("Paste your file path here: ")
df = pd.read_excel(file_path)
print("✅ File loaded:", df.shape)

df.columns = df.columns.str.strip().str.lower().str.replace(' ', '_')
print("✅ Column names fixed")

df.drop_duplicates(inplace=True)
print("✅ Duplicates removed")

df.dropna(inplace=True)
print("✅ Blank rows removed")

df['order_date'] = pd.to_datetime(df['order_date'], errors='coerce')
print("✅ Date column fixed")

df['Month'] = df['order_date'].dt.to_period('M').astype(str)
df['Year']  = df['order_date'].dt.year
print("✅ Month & Year extracted")

text_cols = df.select_dtypes(include='str').columns
df[text_cols] = df[text_cols].apply(lambda x: x.str.strip())
print("✅ Text spaces trimmed")

if 'discount' in df.columns:
    df['discount'] = (df['discount'] * 100).round(0).astype(int)
    print("✅ Discount converted to %")

output = file_path.replace('.xlsx', '_cleaned.xlsx')
df.to_excel(output, index=False)
print("✅ Done! Cleaned file saved at:", output)
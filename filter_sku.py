import pandas as pd

# Load the CSVs
df_main = pd.read_csv('priceline_product_list_20250729.csv')  # Replace with your actual file names
df2 = pd.read_csv('auinfinitestore.csv')
df3 = pd.read_csv('fabfinds.csv')

# Get all SKUs from the second and third CSVs
sku_set = set(df2['Custom label (SKU)'].astype(str)) | set(df3['Custom label (SKU)'].astype(str))

# Filter rows where sku not in the combined set
df_filtered = df_main[~df_main['sku'].astype(str).isin(sku_set)]

# Save to a new CSV
df_filtered.to_csv('filtered_priceline.csv', index=False)

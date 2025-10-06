import pandas as pd

# File paths (change these to your actual file names)
first_csv = "sku_list_20250925.csv"
second_csv = "sku_list_20250925_to_filter.csv"
output_csv = "sku_list_20250925_filtered.csv"

# Read both CSVs
df1 = pd.read_csv(first_csv)   # First CSV with SKU column
df2 = pd.read_csv(second_csv)  # Second CSV with SKU column

# Ensure both files have a column named "SKU"
# Filter df1 to keep only rows whose SKU is not in df2
filtered_df = df1[~df1['sku'].isin(df2['sku'])]

# Save result to a new CSV
filtered_df.to_csv(output_csv, index=False)

print(f"Filtered CSV saved as {output_csv}")

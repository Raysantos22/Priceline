import pandas as pd

# Example DataFrame
df = pd.read_csv('australiantilefloor-product-20250421.csv', encoding='utf8')

# Add "PL_" prefix to each value in the 'SKU' column
df['SKU'] = 'PL_' + df['SKU'].astype(str)

df.to_csv('australiantilefloor-product-20250421-edited.csv', index=False, encoding='utf8')
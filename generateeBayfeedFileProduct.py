import csv
from datetime import date
import json
import ast
from os import listdir
import ast

today = date.today()
d = today.strftime('%Y%m%d')

template = 'product-template.csv'
file = 'auinfinite_products_20250916.csv'

new_rows = []
with open(template, encoding='utf8', errors='ignore') as f:
    reader = csv.reader(f)
    for line in reader:
        if line[0] == 'SKU':
            new_rows.append(line)


with open(file, encoding='utf8', errors='ignore') as f:
    reader = csv.reader(f)   
    for line in reader:
        if line[0] != 'sku':
            if line[0] == '' or line[4] == '':
                continue
            sku = "PL_" + line[0]
            # inner_text = line[3].replace(" per ", " ")
            # packs = line[3].split()[0]

            # sku = sku + "_" + str(packs)

            price = float(line[4])
            
            price = round(price * 1.3, 2)
            
            stock = min(int(line[2]), 3)

            if stock == 0:
                continue
            
            is_one_pass = line[5]

            if is_one_pass == False:
                price += 10

            brand = line[7]
            title = line[1]
            
            des = line[6]
            more_info = line[10]
            instructions_ingredients = line[11]
            description = des + '\n\n' + more_info + '\n\n' + instructions_ingredients

            images = ast.literal_eval(line[8])
            category = line[9].split('/')[0]
            last_breadcrumb = line[9].split('/')[-1]

            # if len(last_breadcrumb) > 65:
            #     last_breadcrumb = last_breadcrumb[:66]
            #     last_breadcrumb = last_breadcrumb.split(' ')
            #     last_breadcrumb = ' '.join(last_breadcrumb[:-2])

            common_categories = [
                "Apparel",
                "Battery and Lighters",
                "Books and Stationery",
                "Cleaning",
                "Personal Care", #11839
                "General Merchandise", #324
                "Grocery and Confectionery", #181564
                "Household", #20471
                "Perfume and Cologne", #11848
                "Personal Hygiene", #176713
                "Pet" #63294
            ]

            if category not in common_categories:
                category = "General Merchandise"

            categories = {
                "Apparel": 88433,
                "Battery and Lighters": 88433,
                "Books and Stationery": 88433,
                "Cleaning": 88433,
                "Personal Care": 88433,
                "General Merchandise": 88433,
                "Grocery and Confectionery": 88433,
                "Household": 88433,
                "Perfume and Cologne": 88433,
                "Personal Hygiene": 88433,
                "Pet": 88433
            }

            category = categories[category]
                        
           
            new_row = ['' for i in range(len(new_rows[0]))]

            
            new_row[0] = sku
            new_row[1] = 'en_AU'
           
            # new_row[13] = (brand + ' ' + title) if brand != '' else title
            new_row[13] = title
            new_row[15] = description

            try:
                i = 18
                j = 0
                n_of_images = len(images)
                while i < 30:
    ##                print(i)
                    new_row[i] = images[j]
                    j = j + 1 if j + 1 < n_of_images else 0
                    i = i + 1
            except:
                i = 18
                j = 0
                continue
                # while i < 30:
                    # new_row[i] = "https://track.emega.com.au:8006/pictures/FUTURENORMALLOGO.jpg"

                    # i += 1            
                
            new_row[30] = 'Does not apply' 
            new_row[31] = 'Does not apply' 
            new_row[32] = 'Does not apply'
            new_row[33] = 'Does not apply'
            new_row[34] = brand if brand != '' else 'Does not apply'
            new_row[36] = 'Brand'
            new_row[37] = brand if brand != '' else 'Does not apply'
            new_row[38] = 'MPN'
            new_row[39] = 'Does not apply'
            new_row[40] = 'Type'
            new_row[41] = last_breadcrumb

           
            new_row[86] = 'NEW'
            new_row[88] = 'Metric'
            new_row[89] = '30'
            new_row[90] = '30'
            new_row[91] = '30'
            new_row[92] = '1'
            new_row[93] = '0'
            new_row[95] = stock
            new_row[96] = 'EBAY_AU'
            new_row[97] = category 
            new_row[98] = 'FREE POSTAGE NO EXPRESS'
            new_row[99] = 'PAYMENT DEFAULT'
            new_row[100] = 'FREE 30 DAYS, SELLER, NO INTERNATIONAL'
            new_row[101] = price
            new_row[141] = 'AuInfiniteStore.html'
            if len(images)>0:
                new_row[142] = 'URL1='+images[0]
            new_rows.append(new_row)
        
    

print(len(new_rows))

with open('auinfinite_feeds_'+d+'.csv', 'w', newline='', encoding='utf8', errors='ignore') as f:
    writer = csv.writer(f)
    writer.writerows(new_rows)
    

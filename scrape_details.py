import requests
import json
import csv
import pandas as pd
import time

from datetime import datetime

# get today's date in the format YYYYMMDD
today = datetime.today().strftime("%Y%m%d")

df = pd.read_csv('./sku_list_20250925_filtered.csv')

with open(f'priceline-product_list_{today}.csv', 'w', newline='', encoding='utf8', errors='ignore') as f:
    writer = csv.writer(f)
    writer.writerow(['sku', 'title', 'stock', 'url', 'price', 'one_pass', 'description', 'brand', 'image_url', 'category', 'more_info', 'instructions & ingredients'])

headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:137.0) Gecko/20100101 Firefox/137.0',
    'Accept': 'application/json, text/plain, */*',
    'Accept-Language': 'en-US,en;q=0.5',
    # 'Accept-Encoding': 'gzip, deflate, br, zstd',
    'X-Anonymous-Consents': '[]',
    'Origin': 'https://www.priceline.com.au',
    'Connection': 'keep-alive',
    'Referer': 'https://www.priceline.com.au/',
    'Sec-Fetch-Dest': 'empty',
    'Sec-Fetch-Mode': 'cors',
    'Sec-Fetch-Site': 'same-site',
    # Requests doesn't support trailers
    # 'TE': 'trailers',
}

for index, row in df.iterrows():
    try:
        sku = row['sku']
        response = requests.get(
            f'https://api.priceline.com.au/occ/v2/priceline/products/{sku}?fields=code,maxOrderQuantity,ageRestricted,dinkus(FULL),discountedPrice(FULL),sisterClubPrice(FULL),stock(DEFAULT),metaDescription,brandName,scheduleMedicine3,name,summary,price(formattedValue,DEFAULT),images(galleryIndex,FULL),baseProduct,instructions,pillData(FULL),onePassPrice(FULL),promotionName,isCustomerEligibleForPromotion,tierPromotion,frame,user(FULL),DEFAULT,averageRating,classifications,manufacturer,numberOfReviews,categories(FULL),baseOptions,variantOptions,variantType,description,disclaimer,apiProductTab,whatitdoes,pdfDocs,whatelseyouneedtoknow,ingredients,warnings,colorVariants(FULL),mandatoryStatement,availableForPickup,url,priceRange,multidimensional,tags,dosageForm&lang=en&curr=AUD&timestamp=1743995384639',
            headers=headers,
        )

        # print(response.text)
        data = json.loads(response.text)

        title = data['name']
        price = data['price']['value']
        stock = data['stock']['stockLevel']
        url = data['url'] 
        one_pass = data['onePassFreeDeliveryEligible']
        description = data['description']
        sku = data['code']
        brand = data['brandName']

        image_api = "https://api.priceline.com.au"
        image_urls = []
        images = data['images']
        for i in images:
            if i['format'] == "zoom":
                image_url = image_api + i['url']
                image_urls.append(image_url)

        print(len(image_urls))
        image_urls = list(set(image_urls))
        print(len(image_urls))

        cats = []
        categories = data['categories']
        for cat in categories:
            cats.append(cat['name'])

        category = '/'.join(cats)

        try:
            more_info = data['whatitdoes']
        except:
            more_info = ''

        try:
            ingredients = data['ingredients']
        except:
            ingredients = ''

        try:
            instructions = data['instructions']
        except:
            instructions = ''

        instructions_and_ingredients = ''
        if instructions == '':
            instructions_and_ingredients = ingredients
        elif ingredients == '':
            instructions_and_ingredients = instructions
        else:
            instructions_and_ingredients = instructions + '\n\n' + ingredients
        
        print(title, price, stock, url, one_pass, description, sku, brand, image_urls)

        with open(f'priceline-product_list_{today}.csv', 'a', newline='', encoding='utf8', errors='ignore') as f:
            writer = csv.writer(f)
            writer.writerow([sku, title, stock, url, price, one_pass, description, brand, image_urls, category, more_info, instructions_and_ingredients])
        
        time.sleep(0.5)
    except Exception as e:
        print(f"error: {e}")
        continue

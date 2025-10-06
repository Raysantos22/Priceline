import requests
import json
import csv
import time
from datetime import datetime

# get today's date in the format YYYYMMDD
today = datetime.today().strftime("%Y%m%d")

with open(f'sku_list_{today}.csv', 'w', newline='', encoding='utf8', errors='ignore') as f:
# with open(f'test.csv', 'a', newline='', encoding='utf8', errors='ignore') as f:
    writer = csv.writer(f)
    writer.writerow(['sku'])

headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:137.0) Gecko/20100101 Firefox/137.0',
    'Accept': 'application/json, text/plain, */*',
    'Accept-Language': 'en-US,en;q=0.5',
    'X-Anonymous-Consents': '[]',
    'Origin': 'https://www.priceline.com.au',
    'Connection': 'keep-alive',
    'Referer': 'https://www.priceline.com.au/',
    'Sec-Fetch-Dest': 'empty',
    'Sec-Fetch-Mode': 'cors',
    'Sec-Fetch-Site': 'same-site',
    'Priority': 'u=0',
}

total_number = 0
cats = ['makeup', 'skincare', 'fragrances', 'gifts', 'vitamins', 'health', 'hair', 'mother-baby', 'mens', 'toiletries', 'diet-nutrition', 'household-essentials', 'new-arrivals']
# cats = ['household-essentials', 'new-arrivals']

for cat in cats:
    logic = True
    page_number = 1
    while logic == True:
        url = (
            "https://api.priceline.com.au/occ/v2/priceline/products/search?"
            "fields=products(code,maxOrderQuantity,categories(FULL),baseProduct,"
            "discountedPrice(FULL),sisterClubPrice(FULL),onePassPrice(FULL),promotionName,"
            "tierPromotion,isCustomerEligibleForPromotion,scheduleMedicine3,brandName,"
            "description,colorVariantCount,ageRestricted,dinkus(FULL),pillData(FULL),frame,"
            "name,summary,configurable,configuratorType,multidimensional,price(FULL),"
            "images(DEFAULT),stock(FULL),averageRating,variantOptions),"
            "facets,breadcrumbs,brandPopularCategories(DEFAULT),pagination(DEFAULT),"
            "sorts(DEFAULT),freeTextSearch,currentQuery,categoryDetails(FULL),"
            "metaTitle,metaDescription&"
            f"query=:relevance:allCategories:{cat}&currentPage={page_number}&pageSize=100&"
            "lang=en&curr=AUD&timestamp=1744045180851"
        )
        response = requests.get(url, headers=headers)
        data = json.loads(response.text)
        print(data)
        items = data['products']

        for i in items:
            sku = i['code']

            with open(f'sku_list_{today}.csv', 'a', newline='', encoding='utf8', errors='ignore') as f:
                writer = csv.writer(f)
                writer.writerow([sku])

        page_number += 1
        total_number += len(items)
        print(total_number)
        if len(items) != 100:
            print(len(items))
            logic = False
        
        time.sleep(0.5)

    print(f"{cat} is done")

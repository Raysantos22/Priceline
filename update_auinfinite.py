import pandas as pd
import json
import requests
from base64 import b64encode
import os
from dotenv import load_dotenv
load_dotenv()

CLIENT_ID = os.getenv("CLIENT_ID")
CLIENT_SECRET = os.getenv("CLIENT_SECRET")
EBAY_REFRESH_TOKEN = os.getenv("AUINFINITE_EBAY_REFRESH_TOKEN")

df = pd.read_csv('./auinfinite-all-active-listings-report-2025-05-01-13222904106.csv')

# Constants
CLIENT_ID = 'Xiaochua-app-PRD-4f2fb35bc-3dc42d8a'
CLIENT_SECRET = 'PRD-f2fb35bcdace-dfae-4064-810f-0dc2'
EBAY_REFRESH_TOKEN = 'v^1.1#i^1#I^3#p^3#r^1#f^0#t^Ul4xMF8wOkU2OTYyNkJGNDg4OTVBOTZERkNBQjY2MEFDQkM1MjUyXzFfMSNFXjI2MA=='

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

def get_ebay_access_token():
    url = "https://api.ebay.com/identity/v1/oauth2/token"
    headers = {
        "Content-Type": "application/x-www-form-urlencoded",
        "Authorization": "Basic " + b64encode(f"{CLIENT_ID}:{CLIENT_SECRET}".encode()).decode('utf-8')
    }
    app_scopes = ['https://api.ebay.com/oauth/api_scope/sell.inventory']
    data = {
        "grant_type": "refresh_token",
        "refresh_token": EBAY_REFRESH_TOKEN,
        "scope": app_scopes
    }
    response = requests.post(url, headers=headers, data=data)
    data = response.json()
    print(data)
    access_token = data['access_token']
    print('Getting eBay access token')
    return access_token

def get_offer(access_token, sku):
    try:
        url = f"https://api.ebay.com/sell/inventory/v1/offer?sku={str(sku)}"
        response = requests.get(url, headers={'Authorization': 'Bearer ' + access_token, 'Content-Type': 'application/json'})
        data = json.loads(response.text)
        return data['offers'][0]['offerId']
    except:
        return None

ebay_access_token = get_ebay_access_token()

inventory_list = []
offset = 0
logic = True
error = 0
total_updated = 0
while logic == True:
    try:
        url = f"https://api.ebay.com/sell/inventory/v1/inventory_item?limit=200&offset={offset}"
        response = requests.get(url, headers={'Authorization': 'Bearer ' + ebay_access_token, 'Content-Type': 'application/json'})

        data = json.loads(response.text)

        updated_count = 0

        for i in data['inventoryItems']:
            try:
                sku = i['sku']
                response = requests.get(
                    f'https://api.priceline.com.au/occ/v2/priceline/products/{sku}?fields=code,maxOrderQuantity,ageRestricted,dinkus(FULL),discountedPrice(FULL),sisterClubPrice(FULL),stock(DEFAULT),metaDescription,brandName,scheduleMedicine3,name,summary,price(formattedValue,DEFAULT),images(galleryIndex,FULL),baseProduct,instructions,pillData(FULL),onePassPrice(FULL),promotionName,isCustomerEligibleForPromotion,tierPromotion,frame,user(FULL),DEFAULT,averageRating,classifications,manufacturer,numberOfReviews,categories(FULL),baseOptions,variantOptions,variantType,description,disclaimer,apiProductTab,whatitdoes,pdfDocs,whatelseyouneedtoknow,ingredients,warnings,colorVariants(FULL),mandatoryStatement,availableForPickup,url,priceRange,multidimensional,tags,dosageForm&lang=en&curr=AUD&timestamp=1743995384639',
                    headers=headers,
                )

                # print(response.text)
                data = json.loads(response.text)
                price = data['price']['value']
                price = round(price * 1.2, 2)

                stock = data['stock']['stockLevel']

                one_pass = data['onePassFreeDeliveryEligible']

                if one_pass == False:
                    price += 14

                stock = min(int(stock), 3)

                if stock == 1:
                    stock = 0
                     
                offer_id = get_offer(ebay_access_token, sku)  # Get the offer based on the sku

                if offer_id is None:
                    print("offer id cant be found")
                    continue

                payload = {
                    "requests": [
                        {
                            "offers": [
                                {
                                    "availableQuantity": stock,    
                                    "offerId": offer_id,
                                    "price": {
                                        "currency": "AUD",
                                        "value": price
                                    }
                                }
                            ],
                            "shipToLocationAvailability": {
                                "quantity": stock
                            },
                            "sku": sku
                        }
                    ]
                }

                payload_json = json.dumps(payload) 

                update_url = 'https://api.ebay.com/sell/inventory/v1/bulk_update_price_quantity'
                response = requests.post(update_url, 
                                        headers={'Authorization': 'Bearer ' + ebay_access_token, 
                                                            'Content-Type': 'application/json', 
                                                            'Accept': 'application/json'}, 
                                        data=payload_json)
                
                print(sku)
                print(response.text)

                updated_count += 1
                total_updated += 1
                print(updated_count)
            except Exception as e:
                print(f"error: {e}")
                updated_count += 1
                total_updated += 1
                print(updated_count)
                pass
            if updated_count == 1000:
                ebay_access_token = get_ebay_access_token()
                updated_count = 0

        if len(data['inventoryItems']) < 200:
            logic == False

        offset += 200
    except Exception as e:
        print(f"error: {e}")
        error += 1
        if error > 10:
            print(f"Total updated: {total_updated}")
            break
        pass
    
    print(f"Total updated: {total_updated}")

ebay_access_token = get_ebay_access_token()
updated_count = 0

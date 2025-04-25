from selenium import webdriver
from selenium.webdriver.common.by import By
import time
from parsel import Selector
import re
import csv
from datetime import date
from concurrent.futures import ThreadPoolExecutor
import re
import pandas as pd
from extension import proxies
import requests
import json
from base64 import b64encode

CLIENT_ID = 'COKOTOYS-ListingM-PRD-9976042a9-149db585'
CLIENT_SECRET = 'PRD-976042a9b2b3-8071-457b-8362-84b6'
EBAY_REFRESH_TOKEN = 'v^1.1#i^1#p^3#r^1#I^3#f^0#t^Ul4xMF85OkExMjNFMjNGMUZDQUQ4NTRERUQxQkMwQTNDNDIwNTI5XzBfMSNFXjI2MA=='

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

sku_list = []
for sku in sku_list:
    response = requests.get(
        f'https://api.priceline.com.au/occ/v2/priceline/products/{sku}?fields=code,maxOrderQuantity,ageRestricted,dinkus(FULL),discountedPrice(FULL),sisterClubPrice(FULL),stock(DEFAULT),metaDescription,brandName,scheduleMedicine3,name,summary,price(formattedValue,DEFAULT),images(galleryIndex,FULL),baseProduct,instructions,pillData(FULL),onePassPrice(FULL),promotionName,isCustomerEligibleForPromotion,tierPromotion,frame,user(FULL),DEFAULT,averageRating,classifications,manufacturer,numberOfReviews,categories(FULL),baseOptions,variantOptions,variantType,description,disclaimer,apiProductTab,whatitdoes,pdfDocs,whatelseyouneedtoknow,ingredients,warnings,colorVariants(FULL),mandatoryStatement,availableForPickup,url,priceRange,multidimensional,tags,dosageForm&lang=en&curr=AUD&timestamp=1743995384639',
        headers=headers,
    )

    data = json.loads(response.text)

    price = data['price']['value']
    stock = data['stock']['stockLevel']

    sell_price = round(price * 1.3, 2)

    one_pass = data['onePassFreeDeliveryEligible']

    if one_pass == True:
        sell_price += 10

    try:
        ebay_access_token = get_ebay_access_token()
        offer_id = get_offer(ebay_access_token, sku)  # Get the offer based on the sku

        if offer_id is None:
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
                                "value": sell_price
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
        update_url = ""

        response = requests.post(update_url, 
                                headers={'Authorization': 'Bearer ' + ebay_access_token, 
                                                    'Content-Type': 'application/json', 
                                                    'Accept': 'application/json'}, 
                                data=payload_json)
    except Exception as e:
        print(f"error: {e}")
import requests
from parsel import Selector

url = "https://www.priceline.com.au/product/195427/nyx-professional-makeup-jumbo-lash-vegan-reusable-false-feathered-lash-1-pair"
response = requests.get(url)

print(response.text)

response = Selector(response.text)

text = response.xpath('//span[@id="text_size"]/text()').get()
print(text)
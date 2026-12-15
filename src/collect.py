import requests
from bs4 import BeautifulSoup
import pandas as pd
from urllib.parse import urljoin
from playwright.async_api import async_playwright
import asyncio
import aiohttp

#for class mapping
nutrient_classes = {
    "bg-blue-light": "kcal",
    "bg-blue": "Proteins",
    "bg-green": "Fats",
    "bg-green-light": "Carbohydrates"
}

banned_categories = ["Tobacco Products", "Everything for Animals"]

#for url parsing
base_url = "https://www.sas.am"


async def push_button():
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        page = await browser.new_page()

        await page.goto("https://www.sas.am/en/")

        selector = "a.sa-categories__item"

        await page.locator(selector).first.wait_for()

        button = page.locator("button.sa-categories__more-btn") 

        await button.click()

        await page.wait_for_function(
            """() => document.querySelectorAll(
                'a.sa-categories__item'
            ).length > 24"""
        )

        html = await page.content()

        await browser.close()

    return html


async def scrape_product(session, url):
    async with session.get(url) as response:
        product_request = await response.text()
        
    product_soup = BeautifulSoup(product_request, "html.parser")

    product_name = product_soup.select_one("h1.card__title").get_text(strip=True)
    product_price = product_soup.select_one("span.price__text").contents[0].strip()
    item = {"Category name": category_name, "Subcategory name": subcategory_name, "Product name": product_name, "Product price": product_price}
    
    details = product_soup.select("div.card__detail-item")
    for detail in details:
        #if there is a promotion, it is a card__detail-item too, and doesn't have any subdiv
        title = detail.select_one("div.card__detail-item-title")
        if not title:
            continue
        product_detail = title.get_text(strip=True)
        if product_detail == "Brand":
            product_brand = detail.select_one("div.card__detail-item-value").get_text(strip=True)
            break
    else:
        product_brand = ""
    item["Brand"] = product_brand

    nutrition = {
        "kcal": None,
        "Proteins": None,
        "Fats": None,
        "Carbohydrates": None
    }

    headers = product_soup.select_one("div.composition")

    if headers:
        nutrition_items = headers.select("div.composition__item-header")
        for nutrition_item in nutrition_items:
            classes = nutrition_item.get("class", [])
            for css_class, nutrient in nutrient_classes.items():
                if css_class in classes:
                    value = nutrition_item.find_next_sibling("div")

                    if value:
                        nutrition[nutrient] = value.get_text(strip=True) or None

                    break

    item.update(nutrition)
    return item


async def scrape_products(urls):
    connector = aiohttp.TCPConnector(limit=30)

    async with aiohttp.ClientSession(connector=connector) as session:
        tasks = [
            scrape_product(session, url)
            for url in urls
        ]

        results = await asyncio.gather(*tasks)

    return results

html = asyncio.run(push_button())

soup = BeautifulSoup(html, "html.parser")

#the first layer. choosing if it's dairy, meat, sas product etc.
category_list = soup.select("a.sa-categories__item")

data = []

for category_item in category_list:
    category_name = category_item.get_text(strip=True)

    if category_name in banned_categories:
        continue

    category_url = urljoin(base_url, category_item.get("href"))
    
    #enter category(dairy)
    category_request = requests.get(category_url)
    
    subcategory_soup = BeautifulSoup(category_request.text, "html.parser")
    
    subcategory_list = subcategory_soup.select("a.catalog-category__item")
    for subcategory_item in subcategory_list:
        subcategory_name = subcategory_item.select_one("div.catalog-category__name").get_text(strip=True)

        subcategory_url = urljoin(base_url, subcategory_item.get("href"))

        #enter subcategory(milk)
        subcategory_request = requests.get(subcategory_url)

        products_soup = BeautifulSoup(subcategory_request.text, "html.parser")

        #pagination
        while True:
            products_list = products_soup.select("a.product__cover-link")

            urls = []

            for products_item in products_list:
                urls.append(urljoin(base_url, products_item.get("href")))

            next_button = products_soup.select_one("a.pagination__arrow--right")
            
            if next_button:
                pagination_url = urljoin(base_url, next_button["href"])
                pagination_request = requests.get(pagination_url)

                products_soup = BeautifulSoup(pagination_request.text, "html.parser")
            else:
                break

        results = asyncio.run(scrape_products(urls))
        data.extend(results)

df = pd.DataFrame(data)
df.to_csv(
    "../data/raw/raw.csv",
    index=False
)
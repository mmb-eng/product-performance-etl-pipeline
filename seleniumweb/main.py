from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from webdriver_manager.chrome import ChromeDriverManager

import shelve


def import_my_website_data(
    product_list: list,
    min_price: int,
    max_price: int,
    temp_db_path: str,
    number_of_products: int = 15,
):
    """
    Scrape product data from the website based on a list of products.

    Args:
        product_list: List of products to search.
        min_price: Minimum product price.
        max_price: Maximum product price.
        temp_db_path: Temporary shelve database path.
        number_of_products: Maximum number of products to extract.

    Returns:
        List of scraped products.
    """

    scraped_products = []

    for element in product_list:
        min_price = element[1]
        max_price = element[2]
        product_id = element[3]

        service = Service(ChromeDriverManager().install())
        driver = webdriver.Chrome(service=service)

        url = (
            f"https://www.my_website.com/s?k={element[0]}"
            f"&low-price={min_price}&high-price={max_price}"
        )

        driver.get(url)
        driver.implicitly_wait(10)

        products = driver.find_elements(
            By.XPATH,
            '//div[@class="a-section a-spacing-small a-spacing-top-small"]',
        )

        for index, product in enumerate(products[:number_of_products], start=1):
            try:
                sponsored = "No"

                title = product.find_element(By.XPATH, ".//a/h2/span").text.strip()
                price = (
                    product.find_element(By.XPATH, './/span[@class="a-price-whole"]')
                    .text.strip()
                    .replace(",", "")
                )

                rate = product.find_element(
                    By.XPATH,
                    './/div[@class="a-row a-size-small"]/span[@class="a-declarative"]/a',
                ).get_dom_attribute("aria-label")

                bought_last_month = product.find_element(
                    By.XPATH,
                    './/div[@class="a-row a-size-base"]/span[@class="a-size-base a-color-secondary"]',
                ).text.strip()

                product_url = product.find_element(
                    By.XPATH,
                    './/a[@class="a-link-normal s-line-clamp-2 s-link-style a-text-normal"]',
                ).get_attribute("href")

                try:
                    product.find_element(
                        By.XPATH,
                        './/a[@class="puis-label-popover puis-sponsored-label-text"]',
                    )
                    sponsored = "Yes"
                except Exception:
                    pass

                scraped_products.append(
                    {
                        "product_id": product_id,
                        "search_website": "www.my.com",
                        "sponsored": sponsored,
                        "title": title,
                        "price": price,
                        "rate": rate,
                        "bought_last_month": bought_last_month,
                        "product_url": product_url,
                        "position": index,
                    }
                )

            except Exception:
                continue

        driver.quit()

    if scraped_products:
        with shelve.open(temp_db_path) as db:
            db["scraped_products_list"] = scraped_products
            db.sync()

    return scraped_products

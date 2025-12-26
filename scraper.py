# scraper.py
import requests
import sqlite3
from bs4 import BeautifulSoup
import re

def scrape_products():
    URL = "https://books.toscrape.com/"
    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()

    # Ensure table exists
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS products (
        id INTEGER PRIMARY KEY,
        name TEXT,
        price REAL,
        scraped_at TEXT
    )
    """)

    response = requests.get(URL)
    soup = BeautifulSoup(response.text, "html.parser")

    books = soup.select(".product_pod")

    for book in books:
        name = book.h3.a["title"]

        # ✅ FIXED PRICE PARSING
        price_text = book.select_one(".price_color").text
        price = float(re.sub(r"[^\d.]", "", price_text))


        cursor.execute(
            "INSERT INTO products (name, price, scraped_at) VALUES (?, ?, datetime('now'))",
            (name, price)
        )

    conn.commit()
    conn.close()

from flask import Flask, render_template, redirect, request
import sqlite3
from scraper import scrape_products

app = Flask(__name__)

def get_products(search=None):
    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()

    # ✅ Ensure table exists
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS products (
        id INTEGER PRIMARY KEY,
        name TEXT,
        price REAL,
        scraped_at TEXT
    )
    """)

    if search:
        cursor.execute(
            "SELECT name, price FROM products WHERE name LIKE ? GROUP BY name",
            (f"%{search}%",)
        )
    else:
        cursor.execute(
            "SELECT name, price FROM products GROUP BY name"
        )

    products = cursor.fetchall()
    conn.close()
    return products

@app.route("/history/<product_name>")
def history(product_name):
    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT price, scraped_at
        FROM products
        WHERE name = ?
        ORDER BY scraped_at
        """,
        (product_name,)
    )

    history = cursor.fetchall()
    conn.close()

    return render_template("history.html", name=product_name, history=history)



@app.route("/", methods=["GET"])
def index():
    search = request.args.get("search")
    products = get_products(search)
    return render_template("index.html", products=products)

@app.route("/scrape", methods=["POST"])
def scrape():
    scrape_products()
    return redirect("/")

if __name__ == "__main__":
    app.run(debug=True)

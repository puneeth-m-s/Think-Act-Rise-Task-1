from flask import Flask, render_template, request, redirect
import sqlite3
from scraper import scrape_court_data

app = Flask(__name__)
DB_PATH = "court.db"

# Ensure DB table exists
def init_db():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS logs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        case_type TEXT,
        case_number TEXT,
        filing_year TEXT,
        raw_response TEXT
    )''')
    conn.commit()
    conn.close()

@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        case_type = request.form["case_type"]
        case_number = request.form["case_number"]
        filing_year = request.form["filing_year"]

        # Get data (placeholder)
        parsed_data, raw_html = scrape_court_data(case_type, case_number, filing_year)

        # Store in DB
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        c.execute("INSERT INTO logs (case_type, case_number, filing_year, raw_response) VALUES (?, ?, ?, ?)",
                  (case_type, case_number, filing_year, raw_html))
        conn.commit()
        conn.close()

        return render_template("result.html", data=parsed_data)

    return render_template("index.html")

if __name__ == "__main__":
    init_db()
    app.run(debug=True)

import sqlite3
from app import train_model

DB_PATH = "database.db"

# Starter training data
training_data = [
    # Greetings
    ("hello", "greeting"),
    ("hi", "greeting"),
    ("hey", "greeting"),
    ("good morning", "greeting"),
    ("good evening", "greeting"),

    # Website Requests
    ("I want a website", "website_request"),
    ("Can you build a website for me?", "website_request"),
    ("I need an online store", "website_request"),
    ("I need a portfolio website", "website_request"),
    ("I want a blog site", "website_request"),

    # Pricing / Cost
    ("how much does a website cost?", "pricing"),
    ("what are your rates?", "pricing"),
    ("price for a website?", "pricing"),
    ("how much do you charge?", "pricing"),
    ("website cost?", "pricing"),

    # Thanks / Appreciation
    ("thanks", "thanks"),
    ("thank you", "thanks"),
    ("appreciate it", "thanks"),
    ("thanks a lot", "thanks"),
    ("thank you very much", "thanks"),

    # Goodbye / Farewell
    ("bye", "goodbye"),
    ("goodbye", "goodbye"),
    ("see you later", "goodbye"),
    ("talk to you later", "goodbye"),
    ("have a nice day", "goodbye")
]

def init_db():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS training_data
                 (id INTEGER PRIMARY KEY AUTOINCREMENT, text TEXT, label TEXT)''')

    # Insert only phrases that don't exist
    inserted_count = 0
    for text, label in training_data:
        c.execute("SELECT COUNT(*) FROM training_data WHERE text=? AND label=?", (text, label))
        if c.fetchone()[0] == 0:
            c.execute("INSERT INTO training_data (text,label) VALUES (?,?)", (text, label))
            inserted_count += 1

    conn.commit()
    conn.close()

    print(f"{inserted_count} new phrases added to the database.")


if __name__ == "__main__":
    init_db()
    # --- Always train model from current DB on startup ---
    model, vectorizer = train_model()

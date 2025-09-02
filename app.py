from flask import Flask, request, jsonify, render_template
from flask_cors import CORS
import sqlite3
import pandas as pd
from sklearn.feature_extraction.text import CountVectorizer
from sklearn.naive_bayes import MultinomialNB
import pickle
import os
import random
import json
import smtplib
from email.mime.text import MIMEText

app = Flask(__name__)
CORS(app)


DB_PATH = "database.db"
MODEL_PATH = "chatbot_model.pkl"
VECT_PATH = "vectorizer.pkl"

# --- Database setup ---
def init_db():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('''
        CREATE TABLE IF NOT EXISTS requests (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            fullName TEXT,
            email TEXT,
            phone TEXT,
            businessName TEXT,
            websiteType TEXT,
            pages TEXT,
            budget TEXT,
            deadline TEXT,
            extraFeatures TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    c.execute('''CREATE TABLE IF NOT EXISTS training_data
                 (id INTEGER PRIMARY KEY AUTOINCREMENT, text TEXT, label TEXT)''')
    c.execute("SELECT COUNT(*) FROM training_data")
    if c.fetchone()[0] == 0:
        default = [
            ("hello", "greeting"), ("hi", "greeting"), ("thanks", "thanks"),
            ("I want a website", "website_request"), ("price", "pricing")
        ]
        c.executemany("INSERT INTO training_data (text,label) VALUES (?,?)", default)
        conn.commit()
    conn.close()

init_db()

# --- Load training data ---
def load_data():
    conn = sqlite3.connect(DB_PATH)
    df = pd.read_sql_query("SELECT text,label FROM training_data", conn)
    conn.close()
    return df

# --- Train model ---
def train_model():
    df = load_data()
    vectorizer = CountVectorizer()
    X = vectorizer.fit_transform(df['text'])
    y = df['label']
    model = MultinomialNB()
    model.fit(X, y)
    with open(MODEL_PATH, "wb") as f:
        pickle.dump(model, f)
    with open(VECT_PATH, "wb") as f:
        pickle.dump(vectorizer, f)
    return model, vectorizer

# Load or train model
if os.path.exists(MODEL_PATH) and os.path.exists(VECT_PATH):
    with open(MODEL_PATH, "rb") as f:
        model = pickle.load(f)
    with open(VECT_PATH, "rb") as f:
        vectorizer = pickle.load(f)
else:
    model, vectorizer = train_model()


# --- Email configuration ---
EMAIL_HOST = "smtp.example.com"  # e.g., smtp.gmail.com
EMAIL_PORT = 587                  # 465 for SSL
EMAIL_ADDRESS = "mekenicehaiduwa@gmail.com"
EMAIL_PASSWORD = "Myname2004"
TO_EMAIL = "paulinusiitula409@gmail.com"  # where you want to receive submissions

def send_email(subject, body):
    msg = MIMEText(body)
    msg['Subject'] = subject
    msg['From'] = EMAIL_ADDRESS
    msg['To'] = TO_EMAIL

    try:
        server = smtplib.SMTP(EMAIL_HOST, EMAIL_PORT)
        server.starttls()
        server.login(EMAIL_ADDRESS, EMAIL_PASSWORD)
        server.send_message(msg)
        server.quit()
    except Exception as e:
        print(f"Failed to send email: {e}")


# Load responses from JSON at startup
with open("static/responses.json", "r", encoding="utf-8") as f:
    responses = json.load(f)


@app.route("/")
def index():
    return render_template("index.html")

@app.route("/chat", methods=["POST"])
def chat():
    try:
        global model, vectorizer
        data = request.json
        if not data:
            return jsonify({"reply": "No input received"}), 400

        msg = data.get("message", "")
        train_new = data.get("train_new", False)
        label = data.get("label", "")

        if train_new and msg and label:
            # Training path (optional)
            conn = sqlite3.connect(DB_PATH)
            c = conn.cursor()
            c.execute("INSERT INTO training_data (text,label) VALUES (?,?)", (msg,label))
            conn.commit()
            conn.close()
            model, vectorizer = train_model()
            return jsonify({"reply": f"Training complete! Learned '{msg}' as '{label}'."})

        else:
            X_test = vectorizer.transform([msg])
            probs = model.predict_proba(X_test)[0]
            confidence = max(probs)
            pred = model.classes_[probs.argmax()]

            if confidence < 0.3:
                reply = "Sorry, I didn't understand. can you clarify with more words!"
            else:
            # Pick a random response from the category
                reply = random.choice(responses.get(pred, ["Sorry, I didn't understand."]))

        return jsonify({"reply": reply})

    except Exception as e:
        return jsonify({"reply": f"Server error: {e}"}), 500


@app.route("/submit_request", methods=["POST"])
def submit_request():
    data = request.get_json()
    if not data:
        return jsonify({"message": "No data received"}), 400

    try:
        # Convert lists to JSON strings to store in SQLite
        pages = ",".join(data.get("pages", []))
        extra_features = ",".join(data.get("extraFeatures", []))

        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        c.execute('''
            INSERT INTO requests 
            (fullName, email, phone, businessName, websiteType, pages, budget, deadline, extraFeatures)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            data.get("fullName"),
            data.get("email"),
            data.get("phone"),
            data.get("businessName"),
            data.get("websiteType"),
            pages,
            data.get("budget"),
            data.get("deadline"),
            extra_features
        ))
        conn.commit()
        conn.close()

        
        return jsonify({"message": "Request received successfully"}), 200

    except Exception as e:
        return jsonify({"message": f"Server error: {e}"}), 500

if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0")

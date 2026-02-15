import os
from flask import Flask, request, jsonify
from flask_cors import CORS
import gspread
from oauth2client.service_account import ServiceAccountCredentials
from datetime import datetime

app = Flask(__name__)
CORS(app)  # Allows your HTML App to talk to this Python Server

# --- CONFIGURATION ---
SHEET_NAME = "University_Admission_Deadlines" # Your Google Sheet Name
CREDENTIALS_FILE = "service_account.json"     # Your Google Key File

# --- CONNECT TO DATABASE (GOOGLE SHEET) ---
def get_db_connection():
    scope = ["https://spreadsheets.google.com/feeds", "https://www.googleapis.com/auth/drive"]
    creds = ServiceAccountCredentials.from_json_keyfile_name(CREDENTIALS_FILE, scope)
    client = gspread.authorize(creds)
    # Open the 'Feedback' tab
    return client.open(SHEET_NAME).worksheet("Feedback")

@app.route('/')
def home():
    return "UniGateway Backend is Running! 🚀"

# --- API ENDPOINT: SAVE FEEDBACK ---
@app.route('/api/feedback', methods=['POST'])
def save_feedback():
    try:
        # 1. Get data sent from HTML
        data = request.json
        subject = data.get('subject')
        message = data.get('message')
        
        if not message:
            return jsonify({"error": "Message is empty"}), 400

        # 2. Add Timestamp
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        # 3. Save to Google Sheet (The Database)
        sheet = get_db_connection()
        sheet.append_row([timestamp, subject, message])
        
        print(f"✅ Feedback Saved: {subject} - {message}")
        return jsonify({"success": True, "message": "Saved to Database"}), 200

    except Exception as e:
        print(f"❌ Error: {e}")
        return jsonify({"success": False, "error": str(e)}), 500

if __name__ == '__main__':
    # Run the server
    app.run(host='0.0.0.0', port=8080)
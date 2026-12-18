
import os
import requests
from datetime import datetime
from zoneinfo import ZoneInfo
from flask import Flask, request
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)

TOKEN = os.getenv("WHATSAPP_TOKEN", "")
PHONE_ID = os.getenv("PHONE_NUMBER_ID", "")
VERIFY_TOKEN = os.getenv("VERIFY_TOKEN", "")
VERSION = "v26.0"


def send_message(number, message):
    if not TOKEN or not PHONE_ID:
        print("WhatsApp credentials missing")
        return

    url = f"https://graph.facebook.com/{VERSION}/{PHONE_ID}/messages"

    headers = {
        "Authorization": f"Bearer {TOKEN}",
        "Content-Type": "application/json"
    }

    data = {
        "messaging_product": "whatsapp",
        "to": number,
        "type": "text",
        "text": {"body": message}
    }

    response = requests.post(
        url, headers=headers, json=data, timeout=20
    )
    print(response.status_code, response.text)


def get_reply(command):
    if command == ".ping":
        return "PONG! SHAHZAD BOT 380 is online."

    if command in [".menu", ".help"]:
        return (
            "🔥 SHAHZAD BOT 380 🔥\n\n"
            ".ping - Check bot\n"
            ".menu - Show menu\n"
            ".time - Pakistan time\n"
            ".info - Bot information\n"
            ".owner - Owner information\n"
            ".group - Group API information"
        )

    if command == ".time":
        now = datetime.now(ZoneInfo("Asia/Karachi"))
        return "Pakistan Time: " + now.strftime("%I:%M %p")

    if command == ".info":
        return "SHAHZAD BOT 380\nVersion 1.0\nStatus: Online"

    if command == ".owner":
        return "Bot Owner: " + os.getenv("OWNER_NAME", "SHAHZAD")

    if command == ".group":
        return "Group features are not enabled in this basic Cloud API bot."

    return "Unknown command. Type .menu"


@app.route("/webhook", methods=["GET"])
def verify():
    mode = request.args.get("hub.mode")
    token = request.args.get("hub.verify_token")
    challenge = request.args.get("hub.challenge")

    if mode == "subscribe" and token == VERIFY_TOKEN:
        return challenge, 200

    return "Verification failed", 403


@app.route("/webhook", methods=["POST"])
def webhook():
    data = request.get_json(silent=True) or {}

    for entry in data.get("entry", []):
        for change in entry.get("changes", []):
            value = change.get("value", {})

            for message in value.get("messages", []):
                if message.get("type") != "text":
                    continue

                sender = message.get("from", "")
                command = message.get("text", {}).get("body", "")
                reply = get_reply(command.strip().lower())

                if sender and reply:
                    send_message(sender, reply)

    return "EVENT_RECEIVED", 200


@app.route("/", methods=["GET"])
def home():
    return "SHAHZAD BOT 380 is running!"


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)



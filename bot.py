import requests
import time

# === CONFIG ===
import os

TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID")
TWITTER_BEARER_TOKEN = os.getenv("TWITTER_BEARER_TOKEN")

ACCOUNTS = ["nasa", "cnnbrk", "elonmusk"]

# === FUNCTIONS ===
def get_latest_tweets(username, since_id=None):
    url = f"https://api.twitter.com/2/tweets/search/recent?query=from:{username}&tweet.fields=created_at&max_results=5"
    if since_id:
        url += f"&since_id={since_id}"
    headers = {"Authorization": f"Bearer {TWITTER_BEARER_TOKEN}"}
    response = requests.get(url, headers=headers)
    if response.status_code != 200:
        print(f"Error fetching {username}: {response.text}")
        return []
    return response.json().get("data", [])

def send_to_telegram(message):
    url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
    payload = {"chat_id": TELEGRAM_CHAT_ID, "text": message}
    requests.post(url, data=payload)

# === MAIN LOOP ===
last_seen = {user: None for user in ACCOUNTS}

print("🚀 Bot started! Monitoring Twitter accounts...")

while True:
    for user in ACCOUNTS:
        tweets = get_latest_tweets(user, last_seen[user])
        if tweets:
            # Tweets are returned newest → oldest, so reverse
            for tweet in reversed(tweets):
                text = f"🐦 @{user} tweeted:\n\n{tweet['text']}\n\nhttps://twitter.com/{user}/status/{tweet['id']}"
                send_to_telegram(text)
            last_seen[user] = tweets[0]["id"]
    time.sleep(60)  # check every 1 minute

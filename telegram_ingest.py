from telethon import TelegramClient, events
from parser import parse_log_file, validate_cookies
import logging
import json
import os
from dotenv import load_dotenv

# Load channels from file, supporting various formats
def normalize_channel(line):
    """
    Normalize a Telegram channel line to its username or ID.
    Supports:
      - Full link: t.me/username or https://t.me/username
      - Just the username
    """
    line = line.strip()
    if not line or line.startswith("#"):
        return None
    if "t.me/" in line:
        # Remove protocol and domain
        username = line.split("t.me/")[-1]
        # Remove any trailing slashes or query params
        username = username.split("/")[0].split("?")[0]
        return username
    return line

def load_channels(filename="channels.txt"):
    with open(filename, "r") as f:
        channels = []
        for line in f:
            ch = normalize_channel(line)
            if ch:
                channels.append(ch)
        return channels

# Load multiple Telegram app credentials from .env
def load_telegram_apps(env_path=".env"):
    """
    Load multiple Telegram app credentials from .env.
    Format:
      TELEGRAM_APP_1_ID=...
      TELEGRAM_APP_1_HASH=...
      TELEGRAM_APP_2_ID=...
      TELEGRAM_APP_2_HASH=...
      ...
    Returns a list of (api_id, api_hash) tuples.
    """
    load_dotenv(env_path)
    apps = []
    idx = 1
    while True:
        api_id = os.getenv(f"TELEGRAM_APP_{idx}_ID")
        api_hash = os.getenv(f"TELEGRAM_APP_{idx}_HASH")
        if not api_id or not api_hash:
            break
        apps.append((api_id, api_hash))
        idx += 1
    return apps

# Logging setup
logging.basicConfig(filename="telegram_ingest_errors.log", level=logging.ERROR)

# Load channels and apps
channels = load_channels()
apps = load_telegram_apps()
if not apps:
    raise RuntimeError("No Telegram API credentials found in .env")

# Use the first app by default
api_id, api_hash = apps[0]
client = TelegramClient('anon', api_id, api_hash)

@client.on(events.NewMessage(chats=channels))
async def handler(event):
    try:
        if event.file:
            path = await event.download_media()
            results = parse_log_file(path)
            validated = validate_cookies(results.get("cookies", []))
            results["validated_cookies"] = validated
            print(f"New log parsed: {results}")
            # Optional: export each result as JSON
            with open(f"ingested_{os.path.basename(path)}.json", "w", encoding="utf-8") as f:
                json.dump(results, f, indent=2)
    except Exception as e:
        logging.error(f"Error handling Telegram message: {e}")

def run():
    client.start()
    print(f"Listening for new logs in channels: {channels}")
    client.run_until_disconnected()

if __name__ == "__main__":
    run()

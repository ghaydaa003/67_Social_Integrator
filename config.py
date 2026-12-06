"""
config.py  (Person 2)

Reads the secret keys from the .env file, so no key is ever written
inside our code. Every other file imports its settings from here.
"""

import os
from dotenv import load_dotenv

# Read the .env file in the project folder and put its values
# into the environment, where os.getenv() can find them.
load_dotenv()

# YouTube
YOUTUBE_API_KEY = os.getenv("YOUTUBE_API_KEY", "")

# Mastodon
MASTODON_BASE_URL = os.getenv("MASTODON_BASE_URL", "https://mastodon.social")
MASTODON_CLIENT_ID = os.getenv("MASTODON_CLIENT_ID", "")
MASTODON_CLIENT_SECRET = os.getenv("MASTODON_CLIENT_SECRET", "")
MASTODON_TEST_TOKEN = os.getenv("MASTODON_TEST_TOKEN", "")  # Person 1's testing only

# The address Mastodon sends the user back to after login.
# Must be exactly the same as the Redirect URI registered on Mastodon.
REDIRECT_URI = "http://127.0.0.1:5000/callback"

# Flask uses this to protect the login session.
FLASK_SECRET_KEY = os.getenv("FLASK_SECRET_KEY", "dev-only-change-me")

# The database file (created automatically if missing).
# Built from this file's own folder, so it is always the project's posts.db,
# no matter which folder the app is started from.
DATABASE_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "posts.db")

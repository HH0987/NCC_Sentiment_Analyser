"""Check whether the credentials in your local .env still authenticate.

Reads from .env only (nothing is committed or printed). Run locally:

    python tools/test_credentials.py

Reports OK / FAIL per service without echoing any secret values.
"""
import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))  # repo root, for ncc

from ncc.config import reddit_credentials, twitter_credentials


def test_reddit():
    try:
        import praw
    except ImportError:
        return "SKIP (praw not installed)"
    try:
        c = reddit_credentials()
        reddit = praw.Reddit(
            client_id=c["CLIENT_ID"],
            client_secret=c["CLIENT_SECRET"],
            user_agent=c["USER_AGENT"],
            username=c["USERNAME"],
            password=c["PASSWORD"],
        )
        me = reddit.user.me()  # forces an authenticated call
        return f"OK (authenticated as u/{me})" if me else "FAIL (no user returned)"
    except Exception as e:
        return f"FAIL ({type(e).__name__}: {e})"


def test_twitter():
    try:
        import tweepy
    except ImportError:
        return "SKIP (tweepy not installed)"
    try:
        c = twitter_credentials()
        auth = tweepy.OAuthHandler(c["API_KEY"], c["API_SECRET"])
        auth.set_access_token(c["ACCESS_TOKEN"], c["ACCESS_SECRET"])
        api = tweepy.API(auth)
        user = api.verify_credentials()
        return f"OK (authenticated as @{user.screen_name})" if user else "FAIL"
    except Exception as e:
        return f"FAIL ({type(e).__name__}: {e})"


if __name__ == "__main__":
    print("Reddit :", test_reddit())
    print("Twitter:", test_twitter())

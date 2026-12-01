"""Credential loading. Secrets live in a local .env file (never committed) or the environment.

Copy .env.example to .env and fill in your own values.
"""
import os

try:
    from dotenv import load_dotenv

    load_dotenv()
except ImportError:  # python-dotenv optional; plain env vars still work
    pass


def _require(name):
    value = os.getenv(name)
    if not value:
        raise RuntimeError(f"Missing environment variable {name}. See .env.example.")
    return value


def reddit_credentials():
    return {
        "CLIENT_ID": _require("REDDIT_CLIENT_ID"),
        "CLIENT_SECRET": _require("REDDIT_CLIENT_SECRET"),
        "USER_AGENT": os.getenv("REDDIT_USER_AGENT", "ncc-sentiment-analyser/0.1"),
        "USERNAME": _require("REDDIT_USERNAME"),
        "PASSWORD": _require("REDDIT_PASSWORD"),
    }


def twitter_credentials():
    return {
        "API_KEY": _require("TWITTER_API_KEY"),
        "API_SECRET": _require("TWITTER_API_SECRET"),
        "ACCESS_TOKEN": _require("TWITTER_ACCESS_TOKEN"),
        "ACCESS_SECRET": _require("TWITTER_ACCESS_SECRET"),
    }

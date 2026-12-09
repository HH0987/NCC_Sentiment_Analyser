"""Interactive .env writer — run this once on your own machine.

    python tools/setup_env.py

Prompts for your Reddit credentials (password input is hidden) and writes a
correctly-formatted .env. Nothing is sent anywhere; the file is local and
git-ignored. Run `python tools/test_credentials.py` afterwards to confirm they work.
"""
import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))  # repo root, for ncc

import getpass
import os

ENV_PATH = ".env"


def prompt(label, default=None, secret=False):
    suffix = f" [{default}]" if default else ""
    ask = getpass.getpass if secret else input
    val = ask(f"{label}{suffix}: ").strip()
    return val or (default or "")


def main():
    if os.path.exists(ENV_PATH):
        if input(f"{ENV_PATH} already exists. Overwrite? [y/N] ").strip().lower() != "y":
            print("Left existing .env untouched.")
            return

    print("Reddit script-app credentials (https://www.reddit.com/prefs/apps):\n")
    username = prompt("Reddit username")
    values = {
        "REDDIT_CLIENT_ID": prompt("Client ID (under the app name)"),
        "REDDIT_CLIENT_SECRET": prompt("Client secret", secret=True),
        "REDDIT_USERNAME": username,
        "REDDIT_PASSWORD": prompt("Reddit password", secret=True),
        "REDDIT_USER_AGENT": prompt(
            "User agent", default=f"ncc-sentiment-analyser/0.1 by u/{username or 'you'}"
        ),
        # Twitter is optional/unused by default — left blank.
        "TWITTER_API_KEY": "",
        "TWITTER_API_SECRET": "",
        "TWITTER_ACCESS_TOKEN": "",
        "TWITTER_ACCESS_SECRET": "",
    }

    with open(ENV_PATH, "w") as f:
        f.write("# Written by setup_env.py — git-ignored, never commit.\n")
        for k, v in values.items():
            f.write(f"{k}={v}\n")

    print(f"\nWrote {ENV_PATH}. Now run:  python tools/test_credentials.py")


if __name__ == "__main__":
    main()

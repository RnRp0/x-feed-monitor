"""
Helper script to generate cookies.json for twikit.

If direct login fails (common with 404 errors from X's login API),
you can export cookies from your browser instead.

Option 1 — Try direct login:
    python3 login_helper.py

Option 2 — Export browser cookies:
    1. Log into x.com in your browser
    2. Install a cookie export extension (e.g. "Get cookies.txt LOCALLY")
    3. Export cookies for x.com as JSON
    4. Save as backend/cookies.json

    The JSON should be a dict like:
    {
        "auth_token": "...",
        "ct0": "...",
        ...
    }
"""

import asyncio
import json
import os
import sys

from dotenv import load_dotenv

load_dotenv(dotenv_path=os.path.join(os.path.dirname(__file__), "..", ".env"))


async def try_login():
    from twikit import Client

    user_agent = (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/133.0.0.0 Safari/537.36"
    )
    client = Client(language="en-US", user_agent=user_agent)

    username = os.environ.get("X_USERNAME", "")
    email = os.environ.get("X_EMAIL", "")
    password = os.environ.get("X_PASSWORD", "")

    if not all([username, email, password]):
        print("Error: Set X_USERNAME, X_EMAIL, X_PASSWORD in .env first")
        sys.exit(1)

    print(f"Attempting login as @{username}...")
    try:
        await client.login(
            auth_info_1=username,
            auth_info_2=email,
            password=password,
        )
        client.save_cookies("cookies.json")
        print("Login successful! cookies.json saved.")
    except Exception as e:
        print(f"\nLogin failed: {e}\n")
        print("This is common — X blocks automated login from many IPs.")
        print("Use the browser cookie export method instead:\n")
        print("  1. Log into x.com in your browser")
        print("  2. Open DevTools (F12) → Application → Cookies → https://x.com")
        print("  3. Copy these cookie values: auth_token, ct0")
        print("  4. Create backend/cookies.json with this content:\n")
        print('  {')
        print('    "auth_token": "paste_value_here",')
        print('    "ct0": "paste_value_here"')
        print('  }')
        print()

        create_manual = input("Want to enter cookie values now? (y/n): ").strip().lower()
        if create_manual == "y":
            auth_token = input("  auth_token: ").strip()
            ct0 = input("  ct0: ").strip()
            if auth_token and ct0:
                cookies = {"auth_token": auth_token, "ct0": ct0}
                with open("cookies.json", "w") as f:
                    json.dump(cookies, f, indent=2)
                print("\ncookies.json saved! Try starting the server now.")
            else:
                print("Missing values, skipping.")


if __name__ == "__main__":
    asyncio.run(try_login())

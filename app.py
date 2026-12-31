import os
import secrets
from urllib.parse import urlencode

import requests
from flask import Flask, redirect, request, session, render_template_string

app = Flask(__name__)
app.secret_key = os.environ["FLASK_SECRET_KEY"]

CLIENT_ID = os.environ["DISCORD_CLIENT_ID"]
CLIENT_SECRET = os.environ["DISCORD_CLIENT_SECRET"]
BOT_TOKEN = os.environ["DISCORD_BOT_TOKEN"]
GUILD_ID = os.environ["DISCORD_GUILD_ID"]
VERIFIED_ROLE_ID = os.environ["DISCORD_VERIFIED_ROLE_ID"]
REDIRECT_URI = os.environ["DISCORD_REDIRECT_URI"]

# Keep scopes minimal. guilds.join lets the app add the consenting user
# to the configured server using the bot; identify reads their basic profile.
SCOPES = "identify guilds.join"

PAGE = """
<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>OUTCAST Verification</title>
  <style>
    body { margin:0; min-height:100vh; display:grid; place-items:center;
      background:#101014; color:#f5f2fa; font:16px Arial,sans-serif; }
    main { width:min(420px, calc(100% - 40px)); padding:32px; text-align:center;
      background:#1b1a21; border:1px solid #3b2852; border-radius:18px; }
    .mark { color:#bd80ff; font-size:42px; font-weight:900; letter-spacing:5px; }
    h1 { margin:14px 0 8px; }
    p { color:#c7c1ce; line-height:1.5; }
    a { display:block; margin-top:24px; padding:14px; border-radius:9px;
      background:#7b35c9; color:white; text-decoration:none; font-weight:bold; }
    small { display:block; margin-top:18px; color:#aaa3b3; line-height:1.4; }
  </style>
</head>
<body><main>
  <div class="mark">OUTCAST</div>
  <h1>{{ heading }}</h1>
  <p>{{ message }}</p>
  {% if button_url %}<a href="{{ button_url }}">Continue with Discord</a>{% endif %}
  <small>OUTCAST only requests basic profile access and permission to add you
  to this Discord server. Never enter your Discord password on this site.</small>
</main></body></html>
"""

@app.get("/")
def home():
    state = secrets.token_urlsafe(32)
    session["oauth_state"] = state
    params = {
        "client_id": CLIENT_ID,
        "redirect_uri": REDIRECT_URI,
        "response_type": "code",
        "scope": SCOPES,
        "state": state,
        "prompt": "consent",
    }
    url = "https://discord.com/oauth2/authorize?" + urlencode(params)
    return render_template_string(
        PAGE, heading="Member verification",
        message="Connect Discord to verify and unlock the OUTCAST server.",
        button_url=url
    )

@app.get("/callback")
def callback():
    if request.args.get("error"):
        return render_template_string(
            PAGE, heading="Verification cancelled",
            message="You cancelled Discord authorization. You can close this page.",
            button_url="/"
        ), 400

    state = request.args.get("state", "")
    if not state or state != session.pop("oauth_state", None):
        return "Invalid or expired verification session.", 400

    code = request.args.get("code")
    if not code:
        return "Discord did not return an authorization code.", 400

    token_response = requests.post(
        "https://discord.com/api/oauth2/token",
        data={
            "client_id": CLIENT_ID,
            "client_secret": CLIENT_SECRET,
            "grant_type": "authorization_code",
            "code": code,
            "redirect_uri": REDIRECT_URI,
        },
        headers={"Content-Type": "application/x-www-form-urlencoded"},
        timeout=15,
    )
    if not token_response.ok:
        return "Discord token exchange failed. Please contact staff.", 502

    access_token = token_response.json()["access_token"]
    headers = {"Authorization": f"Bearer {access_token}"}
    user_response = requests.get(
        "https://discord.com/api/users/@me", headers=headers, timeout=15
    )
    if not user_response.ok:
        return "Could not read your Discord profile.", 502
    user = user_response.json()
    user_id = user["id"]

    # Add the consenting member to the configured server.
    join_response = requests.put(
        f"https://discord.com/api/guilds/{GUILD_ID}/members/{user_id}",
        headers={
            "Authorization": f"Bot {BOT_TOKEN}",
            "Content-Type": "application/json",
        },
        json={"access_token": access_token},
        timeout=15,
    )
    if join_response.status_code not in (201, 204):
        # 204 can mean they were already a member; other failures are shown safely.
        if join_response.status_code != 204:
            return (
                "Discord could not add you to OUTCAST. Make sure the bot is in "
                "the server and has the required permissions, then contact staff."
            ), 502

    # Give the verified role. The bot needs Manage Roles and its highest role
    # must be above the verified role.
    role_response = requests.put(
        f"https://discord.com/api/guilds/{GUILD_ID}/members/{user_id}/roles/{VERIFIED_ROLE_ID}",
        headers={"Authorization": f"Bot {BOT_TOKEN}"},
        timeout=15,
    )
    if role_response.status_code not in (200, 204):
        return (
            "You connected Discord, but the verified role could not be assigned. "
            "Please contact OUTCAST staff."
        ), 502

    return render_template_string(
        PAGE, heading="You're verified!",
        message=f"Welcome to OUTCAST, {user.get('username', 'member')}. "
                "You can return to Discord now.",
        button_url=None
    )

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", "5000")))

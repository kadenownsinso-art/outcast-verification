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
SCOPES = "identify guilds.join"

PAGE = r'''
<!doctype html><html lang="en"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="theme-color" content="#09090d"><title>OUTCAST — Verification</title>
<style>
:root{color-scheme:dark;--purple:#a855f7;--muted:#aaa5b5}
*{box-sizing:border-box}
body{margin:0;min-height:100vh;display:grid;place-items:center;overflow-x:hidden;
background:radial-gradient(ellipse at 50% 35%,#241036 0%,#101017 42%,#08080b 78%);
color:#f8f5fc;font-family:Inter,ui-sans-serif,system-ui,-apple-system,Segoe UI,sans-serif}
body:before{content:"";position:fixed;inset:0;pointer-events:none;opacity:.18;
background-image:linear-gradient(rgba(255,255,255,.035) 1px,transparent 1px),linear-gradient(90deg,rgba(255,255,255,.035) 1px,transparent 1px);
background-size:48px 48px;mask-image:linear-gradient(to bottom,black,transparent 90%)}
.glow{position:fixed;width:420px;height:420px;border-radius:50%;filter:blur(100px);
background:#7e22ce;opacity:.18;top:8%;left:calc(50% - 210px);pointer-events:none}
main{position:relative;width:min(460px,calc(100% - 32px));padding:42px 36px 34px;
border:1px solid rgba(192,132,252,.24);border-radius:24px;
background:linear-gradient(145deg,rgba(31,26,40,.94),rgba(14,14,20,.96));
box-shadow:0 24px 100px rgba(0,0,0,.55),0 0 55px rgba(147,51,234,.12);text-align:center}
.symbol{width:76px;height:76px;margin:0 auto 22px;border:1px solid rgba(192,132,252,.5);
border-radius:22px;display:grid;place-items:center;font-size:42px;font-weight:950;color:#fff;
text-shadow:0 0 22px #a855f7;box-shadow:inset 0 0 28px #7e22ce33,0 0 35px #9333ea22}
.mark{font-size:13px;font-weight:900;letter-spacing:.48em;color:#c084fc}
h1{font-size:27px;letter-spacing:-.04em;margin:20px 0 10px}
p{color:var(--muted);line-height:1.65;font-size:14px;margin:0 auto;max-width:330px}
a.cta{display:flex;align-items:center;justify-content:center;gap:11px;margin:28px 0 18px;
padding:16px 20px;border-radius:12px;background:linear-gradient(100deg,#7e22ce,#a855f7);
color:white;text-decoration:none;font-weight:800;box-shadow:0 8px 30px #9333ea44;transition:.18s}
a.cta:hover{transform:translateY(-2px);filter:brightness(1.12)}
.status{display:inline-flex;align-items:center;gap:7px;border:1px solid #7c3aed55;
background:#7c3aed18;color:#d8b4fe;padding:7px 11px;border-radius:99px;
font-size:10px;font-weight:800;letter-spacing:.13em;text-transform:uppercase}
.dot{width:6px;height:6px;border-radius:50%;background:#c084fc;box-shadow:0 0 10px #c084fc}
.note{font-size:11px;color:#817b8b;line-height:1.55;margin-top:20px}
footer{position:relative;margin-top:22px;color:#6e6878;font-size:10px;letter-spacing:.18em}
@media(max-width:480px){main{padding:34px 24px 28px}}
</style></head><body><div class="glow"></div><main>
<div class="symbol">O</div><div class="mark">OUTCAST</div>
<h1>{{ heading }}</h1><p>{{ message }}</p>
{% if button_url %}<a class="cta" href="{{ button_url }}">◈ &nbsp; Continue with Discord</a>{% endif %}
<div class="status"><span class="dot"></span> Secure member verification</div>
<div class="note">Authorization is handled by Discord. OUTCAST only requests basic profile identity and permission to add you to this server. Never enter your Discord password on this page.</div>
</main><footer>OUTCAST &nbsp;•&nbsp; MEMBER ACCESS</footer></body></html>
'''

def page(heading, message, button_url=None, status=200):
    return render_template_string(PAGE, heading=heading, message=message, button_url=button_url), status

@app.get("/")
def home():
    state = secrets.token_urlsafe(32)
    session["oauth_state"] = state
    params = {"client_id": CLIENT_ID, "redirect_uri": REDIRECT_URI,
              "response_type": "code", "scope": SCOPES, "state": state, "prompt": "consent"}
    return page("Verify your access", "Connect your Discord account to verify your membership and unlock the OUTCAST community.",
                "https://discord.com/oauth2/authorize?" + urlencode(params))

@app.get("/callback")
def callback():
    if request.args.get("error"):
        return page("Verification cancelled", "You cancelled Discord authorization. You can return whenever you're ready.", "/")
    state = request.args.get("state", "")
    if not state or state != session.pop("oauth_state", None):
        return page("Session expired", "This verification link is invalid or expired. Please start again.", "/", 400)
    code = request.args.get("code")
    if not code:
        return page("Verification failed", "Discord did not return an authorization code. Please try again.", "/", 400)

    token_response = requests.post("https://discord.com/api/oauth2/token",
        data={"client_id": CLIENT_ID, "client_secret": CLIENT_SECRET, "grant_type": "authorization_code",
              "code": code, "redirect_uri": REDIRECT_URI},
        headers={"Content-Type": "application/x-www-form-urlencoded"}, timeout=15)
    if not token_response.ok:
        return page("Verification failed", "Discord authorization could not be completed. Please try again or contact staff.", "/", 502)

    access_token = token_response.json()["access_token"]
    headers = {"Authorization": f"Bearer {access_token}"}
    user_response = requests.get("https://discord.com/api/users/@me", headers=headers, timeout=15)
    if not user_response.ok:
        return page("Verification failed", "We couldn't confirm your Discord profile. Please try again.", "/", 502)
    user = user_response.json()
    user_id = user["id"]

    join_response = requests.put(f"https://discord.com/api/guilds/{GUILD_ID}/members/{user_id}",
        headers={"Authorization": f"Bot {BOT_TOKEN}", "Content-Type": "application/json"},
        json={"access_token": access_token}, timeout=15)
    if join_response.status_code not in (201, 204):
        return page("Almost there", "Discord couldn't add you to OUTCAST. Please contact a server administrator.", "/", 502)

    role_response = requests.put(f"https://discord.com/api/guilds/{GUILD_ID}/members/{user_id}/roles/{VERIFIED_ROLE_ID}",
        headers={"Authorization": f"Bot {BOT_TOKEN}"}, timeout=15)
    if role_response.status_code not in (200, 204):
        return page("Role assignment failed", "Your Discord account was connected, but OUTCAST couldn't assign your Verified role. Please contact staff.", "/", 502)

    username = user.get("global_name") or user.get("username") or "member"
    return page("You're verified", f"Welcome to OUTCAST, {username}. Your access has been confirmed. You can return to Discord now.")

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", "5000")))

# OUTCAST OAuth2 Verification

This is a starter OAuth2 verification website for a Discord server.

## What members experience
1. They open your verification website.
2. They click **Continue with Discord**.
3. Discord shows its official OAuth authorization screen.
4. If they approve, the app adds them to the configured OUTCAST server and assigns the Verified role.

## Important: use minimal permissions
The app requests only:
- `identify` — basic Discord profile identity.
- `guilds.join` — lets the app add the consenting user to the configured server through your bot.

It does **not** request email, connections, friends/relationships, or access to other servers.
Never ask members for their Discord password or ask them to paste a token.

## Setup
1. Create an application at https://discord.com/developers/applications.
2. Add a bot to the application and invite it to your OUTCAST server.
3. In OAuth2 settings, add the exact redirect URI `https://YOUR-DOMAIN/callback`.
4. Create a `Verified` role. Put the bot's highest role above `Verified`.
5. Give the bot **Manage Roles** permission. Keep the bot token and client secret private.
6. Set the environment variables listed in `.env.example`.
7. Install dependencies: `pip install -r requirements.txt`
8. Run: `python app.py`
9. Host it on HTTPS. Set `DISCORD_REDIRECT_URI` to your real callback URL.

The bot must be in the target server. The app uses the bot token only on the server,
not in the browser. Do not publish `.env` or share your secrets.

## Notes
- This is a starter implementation, not a complete production security review.
- Add HTTPS, rate limiting, logging without tokens, monitoring, and abuse protection
  before public deployment.
- Discord's OAuth consent screen is hosted by Discord; its exact appearance is
  controlled by Discord and can change.

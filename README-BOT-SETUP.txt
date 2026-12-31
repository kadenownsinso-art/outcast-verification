OUTCAST Discord verification button setup

1. Upload bot.py and the updated requirements.txt to your GitHub repository.
   Keep app.py and Procfile as they are.
2. In Render, create a NEW Background Worker using the same GitHub repository.
3. Set its Build Command to: pip install -r requirements.txt
4. Set its Start Command to: python bot.py
5. Add these environment variables to the Background Worker:
   DISCORD_BOT_TOKEN = your bot token (keep private)
   VERIFY_CHANNEL_ID = the ID of your Discord verification channel
   VERIFY_URL = https://outcast-verification.onrender.com/
6. Make sure the bot has View Channel, Send Messages, Embed Links, and Read Message History
   permissions in the verification channel.
7. Deploy the Background Worker. It should come online and post the Verify panel.

The existing Render web service remains responsible for OAuth verification and assigning
the Verified role. Do not remove or rename its existing environment variables.

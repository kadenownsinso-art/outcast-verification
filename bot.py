import os
import discord

TOKEN = os.environ["DISCORD_BOT_TOKEN"]
CHANNEL_ID = int(os.environ["VERIFY_CHANNEL_ID"])
VERIFY_URL = os.environ.get(
    "VERIFY_URL",
    "https://outcast-verification.onrender.com/"
)

class VerifyView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)
        self.add_item(discord.ui.Button(
            label="Verify",
            style=discord.ButtonStyle.link,
            url=VERIFY_URL
        ))

class OutcastBot(discord.Client):
    async def setup_hook(self):
        # Link buttons do not need an interaction callback.
        self.add_view(VerifyView())

    async def on_ready(self):
        print(f"OUTCAST bot online as {self.user}")
        channel = self.get_channel(CHANNEL_ID)
        if channel is None:
            try:
                channel = await self.fetch_channel(CHANNEL_ID)
            except discord.DiscordException as exc:
                print(f"Could not access verification channel: {exc}")
                return

        # Avoid posting another verification panel every time Render restarts.
        try:
            async for message in channel.history(limit=50):
                if message.author.id == self.user.id and any(
                    embed.title == "OUTCAST Verification" for embed in message.embeds
                ):
                    print("Verification panel already exists.")
                    return
        except discord.DiscordException as exc:
            print(f"Could not check channel history: {exc}")

        embed = discord.Embed(
            title="OUTCAST Verification",
            description=(
                "Welcome to OUTCAST. Click the button below to verify your "
                "Discord account and unlock the server."
            ),
            color=discord.Color.from_rgb(168, 85, 247)
        )
        embed.set_footer(text="OUTCAST • Member Access")
        try:
            await channel.send(embed=embed, view=VerifyView())
            print("Posted the OUTCAST verification panel.")
        except discord.DiscordException as exc:
            print(f"Could not post verification panel: {exc}")

intents = discord.Intents.default()
client = OutcastBot(intents=intents)
client.run(TOKEN)

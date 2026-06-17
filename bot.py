import os
import discord
from discord.ext import commands
from dotenv import load_dotenv

load_dotenv()

class DevStatusBot(commands.Bot):
    def __init__(self):
        intents = discord.Intents.default()
        intents.message_content = True
        
        prefix = os.getenv("COMMAND_PREFIX", "!")
        super().__init__(command_prefix=prefix, intents=intents)

    async def setup_hook(self):
        print("[INIT] Loading cleaner cog...")
        await self.load_extension("cogs.cleaner_cog")
        print("[INIT] Cleaner cog loaded successfully.")
        print("[INIT] Command registration ready. Use '!sync' in Discord to register slash commands.")

    async def on_ready(self):
        print(f"[READY] Logged in as: {self.user.name} (ID: {self.user.id})")
        print(f"[READY] Default Prefix: {self.command_prefix}")
        print("[READY] DevStatus Discord Bot is active and running!")

    async def on_command_error(self, ctx, error):
        if isinstance(error, commands.CommandNotFound):
            return
        elif isinstance(error, commands.MissingRequiredArgument):
            embed = discord.Embed(
                title="❌ Missing Arguments",
                description=f"You are missing a required argument: `{error.param.name}`.",
                color=discord.Color.from_str("#e74c3c")
            )
            await ctx.send(embed=embed)
        else:
            print(f"[ERROR] Command error: {error}")
            embed = discord.Embed(
                title="❌ Error",
                description=f"An error occurred while executing the command:\n`{str(error)}`",
                color=discord.Color.from_str("#e74c3c")
            )
            await ctx.send(embed=embed)

if __name__ == "__main__":
    token = os.getenv("DISCORD_TOKEN")
    if token and token != "your_discord_bot_token_here":
        bot = DevStatusBot()
        try:
            bot.run(token)
        except Exception as e:
            print(f"[CRITICAL] Failed to run bot: {e}")
    else:
        print("[ERROR] DISCORD_TOKEN is not configured in the .env file.")
        print("Please follow these instructions:")
        print("1. Go to https://discord.com/developers/applications")
        print("2. Create a new application and add a Bot to it.")
        print("3. Enable the 'Message Content Intent' under the Bot tab.")
        print("4. Copy the bot Token.")
        print("5. Paste it in your '.env' file: DISCORD_TOKEN=your_token_here")
        print("6. Run the bot using: python bot.py")

import asyncio
import os

import discord
from discord.ext import commands
from dotenv import load_dotenv

from database import init_db

load_dotenv()
TOKEN = os.getenv("DISCORD_TOKEN")

intents = discord.Intents.default()
intents.message_content = True

bot = commands.Bot(command_prefix="!", intents=intents)


@bot.event
async def on_ready():
    init_db()
    try:
        synced = await bot.tree.sync()
        print(f"✅ Slash commands la sync gareeyay: {len(synced)}")
    except Exception as e:
        print(f"⚠️ Khalad markii la sync gareynayay: {e}")

    print(f"🤖 Isamee Bot waa online sidii {bot.user}!")


async def main():
    async with bot:
        await bot.load_extension("cogs.economy")
        await bot.load_extension("cogs.rpg")
        await bot.load_extension("cogs.quiz")
        await bot.load_extension("cogs.fishing")
        await bot.load_extension("cogs.cards")
        await bot.load_extension("cogs.help")
        await bot.start(TOKEN)


if __name__ == "__main__":
    if not TOKEN:
        raise SystemExit(
            "❌ DISCORD_TOKEN lama heli karo. Nuqul .env.example -> .env oo geli token-kaaga."
        )
    asyncio.run(main())

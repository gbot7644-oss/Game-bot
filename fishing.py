import random
from datetime import datetime, timedelta, timezone

import discord
from discord import app_commands
from discord.ext import commands

import database as db
from config import EMBED_COLOR, CURRENCY, FISH_ITEMS, FISH_WEIGHTS


def now_utc():
    return datetime.now(timezone.utc)


def parse_time(value):
    if not value:
        return None
    try:
        return datetime.fromisoformat(value)
    except ValueError:
        return None


class SellAllView(discord.ui.View):
    def __init__(self, owner_id: int):
        super().__init__(timeout=30)
        self.owner_id = owner_id

    @discord.ui.button(label="💰 Iibi Dhammaan Kalluunka", style=discord.ButtonStyle.success)
    async def sell_all(self, interaction: discord.Interaction, button: discord.ui.Button):
        if interaction.user.id != self.owner_id:
            await interaction.response.send_message("❌ Kalluunkan kuma lihid.", ephemeral=True)
            return

        user = db.get_user(interaction.user.id)
        inv = user["inventory"]

        total = 0
        sold_lines = []
        for key in list(inv.keys()):
            if key.startswith("fish_") and key in FISH_ITEMS:
                qty = inv[key]
                value = FISH_ITEMS[key]["value"] * qty
                total += value
                sold_lines.append(f"{FISH_ITEMS[key]['name']} x{qty} = {value} {CURRENCY}")
                del inv[key]

        if total == 0:
            await interaction.response.send_message("❌ Kalluun aad iibin karto kuma haysatid.", ephemeral=True)
            return

        db.update_user(interaction.user.id, balance=user["balance"] + total, inventory=inv)

        button.disabled = True
        embed = discord.Embed(
            title="💰 Suuqa Kalluunka",
            description="\n".join(sold_lines) + f"\n\n**Wadarta:** {total} {CURRENCY}",
            color=EMBED_COLOR,
        )
        await interaction.response.edit_message(embed=embed, view=self)


class Fishing(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot

    @app_commands.command(name="fish", description="Tag kalluumeysiga si aad u qabato kalluun.")
    async def fish(self, interaction: discord.Interaction):
        user = db.get_user(interaction.user.id)
        last = parse_time(user.get("last_fish"))

        if last and now_utc() - last < timedelta(minutes=10):
            remaining = timedelta(minutes=10) - (now_utc() - last)
            minutes = int(remaining.total_seconds() // 60) + 1
            await interaction.response.send_message(
                f"⏳ Sug **{minutes} daqiiqo** ka hor inta aad mar kale kalluumaysanayso.",
                ephemeral=True,
            )
            return

        keys = list(FISH_WEIGHTS.keys())
        weights = list(FISH_WEIGHTS.values())
        fish_key = random.choices(keys, weights=weights, k=1)[0]
        fish = FISH_ITEMS[fish_key]

        db.add_item(interaction.user.id, fish_key, 1)
        db.update_user(interaction.user.id, last_fish=now_utc().isoformat())

        rarity_color = {
            "Common": EMBED_COLOR,
            "Uncommon": discord.Color.blue(),
            "Rare": discord.Color.purple(),
            "Epic": discord.Color.orange(),
            "Legendary": discord.Color.gold(),
        }.get(fish["rarity"], EMBED_COLOR)

        embed = discord.Embed(
            title="🎣 Kalluumeysi!",
            description=(
                f"Waxaad qabatay **{fish['name']}**!\n"
                f"Sharaf (Rarity): **{fish['rarity']}**\n"
                f"Qiimaha suuqa: **{fish['value']} {CURRENCY}**\n\n"
                f"Isticmaal `/fishbag` si aad u iibiso."
            ),
            color=rarity_color,
        )

        if fish["rarity"] in ("Epic", "Legendary"):
            embed.set_footer(text="🎉 Wow! Kani waa kalluun aad u qaali ah!")

        await interaction.response.send_message(embed=embed)

    @app_commands.command(name="fishbag", description="Eeg kalluunka aad qabatay oo iibi.")
    async def fishbag(self, interaction: discord.Interaction):
        user = db.get_user(interaction.user.id)
        inv = user["inventory"]

        fish_owned = {k: v for k, v in inv.items() if k.startswith("fish_") and k in FISH_ITEMS}

        if not fish_owned:
            await interaction.response.send_message(
                "🎒 Kalluun kuma haysatid. Isticmaal `/fish` si aad u kalluumaysato!"
            )
            return

        lines = []
        total = 0
        for key, qty in fish_owned.items():
            fish = FISH_ITEMS[key]
            value = fish["value"] * qty
            total += value
            lines.append(f"{fish['name']} x{qty} — {value} {CURRENCY}")

        embed = discord.Embed(
            title=f"🎒 Kalluunka {interaction.user.display_name}",
            description="\n".join(lines) + f"\n\n**Qiimaha Guud:** {total} {CURRENCY}",
            color=EMBED_COLOR,
        )
        await interaction.response.send_message(embed=embed, view=SellAllView(interaction.user.id))

    @app_commands.command(name="fishmarket", description="Eeg qiimaha kalluunka suuqa.")
    async def fishmarket(self, interaction: discord.Interaction):
        lines = []
        for fish in FISH_ITEMS.values():
            lines.append(f"{fish['name']} — *{fish['rarity']}* — **{fish['value']} {CURRENCY}**")

        embed = discord.Embed(
            title="🐟 Suuqa Kalluunka",
            description="\n".join(lines),
            color=EMBED_COLOR,
        )
        await interaction.response.send_message(embed=embed)


async def setup(bot: commands.Bot):
    await bot.add_cog(Fishing(bot))

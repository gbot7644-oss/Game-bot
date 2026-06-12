import random
from datetime import datetime, timedelta, timezone

import discord
from discord import app_commands
from discord.ext import commands

import database as db
from config import EMBED_COLOR, ERROR_COLOR, CURRENCY


def now_utc():
    return datetime.now(timezone.utc)


def parse_time(value):
    if not value:
        return None
    try:
        return datetime.fromisoformat(value)
    except ValueError:
        return None


class Economy(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot

    # ------------------------------------------------------------------
    # /balance
    # ------------------------------------------------------------------
    @app_commands.command(name="balance", description="Eeg lacagtaada (wallet + bank).")
    @app_commands.describe(member="Qofka aad rabto inaad eegto (ikhtiyaari)")
    async def balance(self, interaction: discord.Interaction, member: discord.Member = None):
        member = member or interaction.user
        user = db.get_user(member.id)

        embed = discord.Embed(
            title=f"💰 Lacagta {member.display_name}",
            color=EMBED_COLOR,
        )
        embed.add_field(name="Gacanta (Wallet)", value=f"{user['balance']} {CURRENCY}", inline=True)
        embed.add_field(name="Bangiga (Bank)", value=f"{user['bank']} {CURRENCY}", inline=True)
        embed.add_field(
            name="Wadarta Guud",
            value=f"{user['balance'] + user['bank']} {CURRENCY}",
            inline=False,
        )
        embed.set_thumbnail(url=member.display_avatar.url)
        await interaction.response.send_message(embed=embed)

    # ------------------------------------------------------------------
    # /daily
    # ------------------------------------------------------------------
    @app_commands.command(name="daily", description="Qaado abaalmarinta maalinlaha ah.")
    async def daily(self, interaction: discord.Interaction):
        user = db.get_user(interaction.user.id)
        last = parse_time(user["last_daily"])

        if last and now_utc() - last < timedelta(hours=24):
            remaining = timedelta(hours=24) - (now_utc() - last)
            hours, rem = divmod(int(remaining.total_seconds()), 3600)
            minutes = rem // 60
            embed = discord.Embed(
                title="⏳ Sug...",
                description=(
                    f"Waxaad horay u qaadatay abaalmarintaada maanta.\n"
                    f"Isku day mar kale **{hours}h {minutes}m**."
                ),
                color=ERROR_COLOR,
            )
            await interaction.response.send_message(embed=embed, ephemeral=True)
            return

        reward = random.randint(100, 250)
        db.update_user(
            interaction.user.id,
            balance=user["balance"] + reward,
            last_daily=now_utc().isoformat(),
        )

        embed = discord.Embed(
            title="🎁 Abaalmarinta Maalinlaha!",
            description=f"Waxaad heshay **{reward} {CURRENCY}**!\nKu soo noqo 24 saac kadib.",
            color=EMBED_COLOR,
        )
        await interaction.response.send_message(embed=embed)

    # ------------------------------------------------------------------
    # /work
    # ------------------------------------------------------------------
    JOBS = [
        ("Waxaad shaqaynaysay sida darawal taxi ah", 40, 90),
        ("Waxaad ka shaqaysay suuqa", 30, 80),
        ("Waxaad dhisaysay guri", 50, 110),
        ("Waxaad bare ka ahayd dugsi", 45, 100),
        ("Waxaad cunto sii gaynaysay", 35, 85),
        ("Waxaad farsamaynaysay telefoonada", 60, 120),
    ]

    @app_commands.command(name="work", description="Tag shaqo si aad lacag u kasbato.")
    async def work(self, interaction: discord.Interaction):
        user = db.get_user(interaction.user.id)
        last = parse_time(user["last_work"])

        if last and now_utc() - last < timedelta(hours=1):
            remaining = timedelta(hours=1) - (now_utc() - last)
            minutes = int(remaining.total_seconds() // 60) + 1
            embed = discord.Embed(
                title="⏳ Daal baad qabtaa!",
                description=f"Sug **{minutes} daqiiqo** ka hor inta aad mar kale shaqaysiin.",
                color=ERROR_COLOR,
            )
            await interaction.response.send_message(embed=embed, ephemeral=True)
            return

        job_text, low, high = random.choice(self.JOBS)
        reward = random.randint(low, high)

        db.update_user(
            interaction.user.id,
            balance=user["balance"] + reward,
            last_work=now_utc().isoformat(),
        )

        embed = discord.Embed(
            title="💼 Shaqo!",
            description=f"{job_text} oo waxaad kasbatay **{reward} {CURRENCY}**.",
            color=EMBED_COLOR,
        )
        await interaction.response.send_message(embed=embed)

    # ------------------------------------------------------------------
    # /deposit & /withdraw
    # ------------------------------------------------------------------
    @app_commands.command(name="deposit", description="Lacag ku shub bangiga (badbaado).")
    @app_commands.describe(amount="Inta lacag ah ee aad shubanayso")
    async def deposit(self, interaction: discord.Interaction, amount: int):
        user = db.get_user(interaction.user.id)
        if amount <= 0 or amount > user["balance"]:
            await interaction.response.send_message(
                "❌ Lacag aad ku haysato ma jirto oo le'eg ama ka badan tan.", ephemeral=True
            )
            return

        db.update_user(
            interaction.user.id,
            balance=user["balance"] - amount,
            bank=user["bank"] + amount,
        )
        await interaction.response.send_message(
            f"🏦 Waxaad bangiga ku shubtay **{amount} {CURRENCY}**."
        )

    @app_commands.command(name="withdraw", description="Lacag ka soo qaad bangiga.")
    @app_commands.describe(amount="Inta lacag ah ee aad ka soo qaadanayso")
    async def withdraw(self, interaction: discord.Interaction, amount: int):
        user = db.get_user(interaction.user.id)
        if amount <= 0 or amount > user["bank"]:
            await interaction.response.send_message(
                "❌ Lacag aad bangiga ku haysato ma jirto oo le'eg ama ka badan tan.", ephemeral=True
            )
            return

        db.update_user(
            interaction.user.id,
            balance=user["balance"] + amount,
            bank=user["bank"] - amount,
        )
        await interaction.response.send_message(
            f"💵 Waxaad bangiga ka soo qaadatay **{amount} {CURRENCY}**."
        )

    # ------------------------------------------------------------------
    # /pay
    # ------------------------------------------------------------------
    @app_commands.command(name="pay", description="U dir lacag isticmaale kale.")
    @app_commands.describe(member="Qofka lacagta aad u dirayso", amount="Tirada lacagta")
    async def pay(self, interaction: discord.Interaction, member: discord.Member, amount: int):
        if member.id == interaction.user.id:
            await interaction.response.send_message("❌ Lacag isma siin kartid.", ephemeral=True)
            return
        if amount <= 0:
            await interaction.response.send_message("❌ Tiro sax ah geli.", ephemeral=True)
            return

        sender = db.get_user(interaction.user.id)
        if sender["balance"] < amount:
            await interaction.response.send_message("❌ Lacag kuguma filan.", ephemeral=True)
            return

        receiver = db.get_user(member.id)
        db.update_user(interaction.user.id, balance=sender["balance"] - amount)
        db.update_user(member.id, balance=receiver["balance"] + amount)

        embed = discord.Embed(
            title="✅ Lacag La Diray",
            description=f"{interaction.user.mention} wuxuu {member.mention} siiyay **{amount} {CURRENCY}**.",
            color=EMBED_COLOR,
        )
        await interaction.response.send_message(embed=embed)

    # ------------------------------------------------------------------
    # /slots
    # ------------------------------------------------------------------
    SLOT_SYMBOLS = ["🍒", "🍋", "🍇", "🔔", "⭐", "💎", "7️⃣"]
    SLOT_WEIGHTS = [25, 22, 18, 14, 10, 6, 3]
    SLOT_PAYOUTS = {
        "🍒": 2, "🍋": 2, "🍇": 3, "🔔": 4, "⭐": 6, "💎": 10, "7️⃣": 20,
    }

    @app_commands.command(name="slots", description="Ciyaar slot machine ah - shaqee si aad u guulaysato!")
    @app_commands.describe(bet="Inta lacag ah ee aad ku sharaxaynayso (minimum 10)")
    async def slots(self, interaction: discord.Interaction, bet: int):
        if bet < 10:
            await interaction.response.send_message("❌ Ugu yaraan waa inay ahaato 10 coin.", ephemeral=True)
            return

        user = db.get_user(interaction.user.id)
        if bet > user["balance"]:
            await interaction.response.send_message("❌ Lacag kuguma filan.", ephemeral=True)
            return

        reels = random.choices(self.SLOT_SYMBOLS, weights=self.SLOT_WEIGHTS, k=3)
        display = " | ".join(reels)

        if reels[0] == reels[1] == reels[2]:
            multiplier = self.SLOT_PAYOUTS[reels[0]]
            winnings = bet * multiplier
            net = winnings - bet
            db.update_user(interaction.user.id, balance=user["balance"] + net)
            desc = f"🎉 **SAQDAY (JACKPOT)!** Saddexdood way isleeg yihiin!\nWaxaad guuleysatay **{winnings} {CURRENCY}** (x{multiplier})!"
            color = EMBED_COLOR
        elif reels[0] == reels[1] or reels[1] == reels[2] or reels[0] == reels[2]:
            winnings = bet  # break even
            desc = f"😐 Laba ayaa isleeg ah! Lacagtaada way kuu soo noqotay (waa break-even)."
            color = EMBED_COLOR
        else:
            db.update_user(interaction.user.id, balance=user["balance"] - bet)
            desc = f"💸 Wax isleeg ahi ma jiraan. Waxaad lumisay **{bet} {CURRENCY}**."
            color = ERROR_COLOR

        embed = discord.Embed(
            title="🎰 Slot Machine",
            description=f"**[ {display} ]**\n\n{desc}",
            color=color,
        )
        await interaction.response.send_message(embed=embed)

    # ------------------------------------------------------------------
    # /leaderboard
    # ------------------------------------------------------------------
    @app_commands.command(name="leaderboard", description="Eeg kuwa ugu lacagta badan server-ka.")
    async def leaderboard(self, interaction: discord.Interaction):
        rows = db.get_leaderboard(10)
        if not rows:
            await interaction.response.send_message("Wali cidina lacag ma haysato.")
            return

        lines = []
        medals = ["🥇", "🥈", "🥉"]
        for i, row in enumerate(rows):
            member = interaction.guild.get_member(row["user_id"]) if interaction.guild else None
            name = member.display_name if member else f"User {row['user_id']}"
            medal = medals[i] if i < 3 else f"{i + 1}."
            total = row["balance"] + row["bank"]
            lines.append(f"{medal} **{name}** — {total} {CURRENCY} (Lvl {row['level']})")

        embed = discord.Embed(
            title="🏆 Leaderboard - Isamee Bot",
            description="\n".join(lines),
            color=EMBED_COLOR,
        )
        await interaction.response.send_message(embed=embed)


async def setup(bot: commands.Bot):
    await bot.add_cog(Economy(bot))

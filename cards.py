import random
from datetime import datetime, timedelta, timezone

import discord
from discord import app_commands
from discord.ext import commands

import database as db
from config import EMBED_COLOR, CARD_POOL, CARD_WEIGHTS, get_rank


def now_utc():
    return datetime.now(timezone.utc)


def parse_time(value):
    if not value:
        return None
    try:
        return datetime.fromisoformat(value)
    except ValueError:
        return None


def deck_power(inventory: dict):
    """Sum of atk/def for each unique card type the player owns."""
    total_atk, total_def = 0, 0
    for key, qty in inventory.items():
        if key.startswith("card_") and key in CARD_POOL and qty > 0:
            card = CARD_POOL[key]
            total_atk += card["atk"]
            total_def += card["def"]
    return total_atk, total_def


class CardFightChallengeView(discord.ui.View):
    def __init__(self, challenger: discord.Member, opponent: discord.Member):
        super().__init__(timeout=60)
        self.challenger = challenger
        self.opponent = opponent
        self.responded = False

    @discord.ui.button(label="✅ Aqbal Dagaalka", style=discord.ButtonStyle.success)
    async def accept(self, interaction: discord.Interaction, button: discord.ui.Button):
        if interaction.user.id != self.opponent.id:
            await interaction.response.send_message(
                "❌ Kaliya qofka loo soo diray ayaa jawaabi kara.", ephemeral=True
            )
            return
        if self.responded:
            return
        self.responded = True
        for child in self.children:
            child.disabled = True

        await interaction.response.edit_message(content="🃏 Dagaalka kaadhadhka ayaa bilaabmay!", view=self)
        await run_card_battle(interaction, self.challenger, self.opponent)

    @discord.ui.button(label="❌ Diid", style=discord.ButtonStyle.danger)
    async def decline(self, interaction: discord.Interaction, button: discord.ui.Button):
        if interaction.user.id != self.opponent.id:
            await interaction.response.send_message(
                "❌ Kaliya qofka loo soo diray ayaa jawaabi kara.", ephemeral=True
            )
            return
        if self.responded:
            return
        self.responded = True
        for child in self.children:
            child.disabled = True
        await interaction.response.edit_message(
            content=f"{self.opponent.mention} wuu diiday dagaalka kaadhadhka.", view=self
        )


async def run_card_battle(interaction: discord.Interaction, p1: discord.Member, p2: discord.Member):
    u1 = db.get_user(p1.id)
    u2 = db.get_user(p2.id)

    atk1, def1 = deck_power(u1["inventory"])
    atk2, def2 = deck_power(u2["inventory"])

    # Base power so players with no cards can still fight (but lose more often)
    atk1, def1 = atk1 + 10, def1 + 10
    atk2, def2 = atk2 + 10, def2 + 10

    score1 = atk1 - def2 + random.randint(0, 25)
    score2 = atk2 - def1 + random.randint(0, 25)

    if score1 == score2:
        winner, loser = (p1, p2) if random.random() < 0.5 else (p2, p1)
    elif score1 > score2:
        winner, loser = p1, p2
    else:
        winner, loser = p2, p1

    wu = db.get_user(winner.id)
    lu = db.get_user(loser.id)

    # ELO-style rating update
    K = 24
    expected_winner = 1 / (1 + 10 ** ((lu["card_rating"] - wu["card_rating"]) / 400))
    rating_change = round(K * (1 - expected_winner))
    rating_change = max(rating_change, 4)

    new_winner_rating = wu["card_rating"] + rating_change
    new_loser_rating = max(0, lu["card_rating"] - rating_change)

    db.update_user(winner.id, card_rating=new_winner_rating)
    db.update_user(loser.id, card_rating=new_loser_rating)

    desc = (
        f"⚔️ {p1.display_name}: ATK {atk1} / DEF {def1}\n"
        f"⚔️ {p2.display_name}: ATK {atk2} / DEF {def2}\n\n"
        f"🏆 **{winner.display_name}** waa guuleystaha!\n"
        f"📈 Rating: +{rating_change} ({new_winner_rating}) — {get_rank(new_winner_rating)}\n"
        f"📉 {loser.display_name} Rating: -{rating_change} ({new_loser_rating}) — {get_rank(new_loser_rating)}"
    )

    embed = discord.Embed(title="🃏 Natiijada Dagaalka Kaadhadhka", description=desc, color=EMBED_COLOR)
    await interaction.followup.send(embed=embed)


class Cards(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot

    @app_commands.command(name="cardpack", description="Fur baakidh kaadh oo cusub (cooldown 1 saac).")
    async def cardpack(self, interaction: discord.Interaction):
        user = db.get_user(interaction.user.id)
        last = parse_time(user.get("last_cardpack"))

        if last and now_utc() - last < timedelta(hours=1):
            remaining = timedelta(hours=1) - (now_utc() - last)
            minutes = int(remaining.total_seconds() // 60) + 1
            await interaction.response.send_message(
                f"⏳ Sug **{minutes} daqiiqo** ka hor inta aad mar kale baakidh furanayso.",
                ephemeral=True,
            )
            return

        keys = list(CARD_WEIGHTS.keys())
        weights = list(CARD_WEIGHTS.values())
        card_key = random.choices(keys, weights=weights, k=1)[0]
        card = CARD_POOL[card_key]

        db.add_item(interaction.user.id, card_key, 1)
        db.update_user(interaction.user.id, last_cardpack=now_utc().isoformat())

        rarity_color = {
            "Common": EMBED_COLOR,
            "Uncommon": discord.Color.blue(),
            "Rare": discord.Color.purple(),
            "Epic": discord.Color.orange(),
            "Legendary": discord.Color.gold(),
        }.get(card["rarity"], EMBED_COLOR)

        embed = discord.Embed(
            title="🃏 Baakidh Kaadh Cusub!",
            description=(
                f"Waxaad heshay: **{card['name']}**\n"
                f"Sharaf (Rarity): **{card['rarity']}**\n"
                f"⚔️ ATK: {card['atk']}  |  🛡️ DEF: {card['def']}\n\n"
                f"Isticmaal `/cards` si aad u eegto collection-kaaga."
            ),
            color=rarity_color,
        )
        if card["rarity"] in ("Epic", "Legendary"):
            embed.set_footer(text="🎉 Kaadh aad u qaali ah!")

        await interaction.response.send_message(embed=embed)

    @app_commands.command(name="cards", description="Eeg kaadhadhkaaga oo dhan iyo awoodda guud.")
    async def cards(self, interaction: discord.Interaction):
        user = db.get_user(interaction.user.id)
        owned = {k: v for k, v in user["inventory"].items() if k.startswith("card_") and k in CARD_POOL}

        if not owned:
            await interaction.response.send_message(
                "🃏 Kaadh kuma haysatid. Isticmaal `/cardpack` si aad u hesho!"
            )
            return

        lines = []
        for key, qty in owned.items():
            card = CARD_POOL[key]
            lines.append(f"{card['name']} x{qty} — ⚔️{card['atk']} / 🛡️{card['def']}")

        atk, defn = deck_power(user["inventory"])
        rank = get_rank(user["card_rating"])

        embed = discord.Embed(
            title=f"🃏 Kaadhadhka {interaction.user.display_name}",
            description="\n".join(lines),
            color=EMBED_COLOR,
        )
        embed.add_field(name="⚔️ Awoodda Guud (ATK)", value=str(atk + 10), inline=True)
        embed.add_field(name="🛡️ Ilaalinta Guud (DEF)", value=str(defn + 10), inline=True)
        embed.add_field(name="🏅 Rank", value=f"{rank} ({user['card_rating']})", inline=True)
        await interaction.response.send_message(embed=embed)

    @app_commands.command(name="cardfight", description="U sheeg dagaal kaadhadh qof kale (PvP, rank system).")
    @app_commands.describe(member="Qofka aad rabto inaad la dagaallanto")
    async def cardfight(self, interaction: discord.Interaction, member: discord.Member):
        if member.id == interaction.user.id:
            await interaction.response.send_message("❌ Naftaada kuma dagaallami kartid.", ephemeral=True)
            return
        if member.bot:
            await interaction.response.send_message("❌ Bot-ka kuma dagaallami kartid.", ephemeral=True)
            return

        embed = discord.Embed(
            title="🃏 Dagaal Kaadhadh!",
            description=(
                f"{interaction.user.mention} wuxuu ku tilmaamay {member.mention} "
                f"dagaal kaadhadh (rank ah)!\n{member.mention}, ma aqbalaysaa?"
            ),
            color=EMBED_COLOR,
        )
        view = CardFightChallengeView(interaction.user, member)
        await interaction.response.send_message(embed=embed, view=view)

    @app_commands.command(name="cardrank", description="Eeg kuwa ugu rank-ka sarreeya dagaalka kaadhadhka.")
    async def cardrank(self, interaction: discord.Interaction):
        rows = db.get_card_leaderboard(10)
        lines = []
        medals = ["🥇", "🥈", "🥉"]
        for i, row in enumerate(rows):
            member = interaction.guild.get_member(row["user_id"]) if interaction.guild else None
            name = member.display_name if member else f"User {row['user_id']}"
            medal = medals[i] if i < 3 else f"{i + 1}."
            lines.append(f"{medal} **{name}** — {row['card_rating']} ({get_rank(row['card_rating'])})")

        embed = discord.Embed(
            title="🃏 Card Battle Leaderboard",
            description="\n".join(lines) if lines else "Wali cidina ma dagaallamin.",
            color=EMBED_COLOR,
        )
        await interaction.response.send_message(embed=embed)


async def setup(bot: commands.Bot):
    await bot.add_cog(Cards(bot))

import random
from datetime import datetime, timedelta, timezone

import discord
from discord import app_commands
from discord.ext import commands

import database as db
from config import (
    EMBED_COLOR,
    ERROR_COLOR,
    CURRENCY,
    SHOP_ITEMS,
    MONSTERS,
    xp_for_level,
    level_up_check,
)


def now_utc():
    return datetime.now(timezone.utc)


def parse_time(value):
    if not value:
        return None
    try:
        return datetime.fromisoformat(value)
    except ValueError:
        return None


def weapon_power(user: dict) -> int:
    key = user.get("equipped_weapon")
    if key and key in SHOP_ITEMS:
        return SHOP_ITEMS[key]["power"]
    return 0


def armor_power(user: dict) -> int:
    key = user.get("equipped_armor")
    if key and key in SHOP_ITEMS:
        return SHOP_ITEMS[key]["power"]
    return 0


def progress_bar(current, total, length=12):
    if total <= 0:
        total = 1
    filled = int(length * min(current, total) / total)
    filled = max(0, min(length, filled))
    return "🟩" * filled + "⬛" * (length - filled)


# ---------------------------------------------------------------------------
# Views
# ---------------------------------------------------------------------------
class ShopView(discord.ui.View):
    """One button per item. Pressing a button buys 1 of that item."""

    def __init__(self, owner_id: int):
        super().__init__(timeout=60)
        self.owner_id = owner_id

        for key, item in SHOP_ITEMS.items():
            btn = discord.ui.Button(
                label=f"{item['name']} — {item['price']}{CURRENCY}",
                style=discord.ButtonStyle.secondary,
                custom_id=key,
            )
            btn.callback = self.make_callback(key)
            self.add_item(btn)

    def make_callback(self, item_key: str):
        async def callback(interaction: discord.Interaction):
            if interaction.user.id != self.owner_id:
                await interaction.response.send_message(
                    "❌ Dukaankan kuma lihid, isticmaal /shop si aad u hesho mid kale.",
                    ephemeral=True,
                )
                return

            item = SHOP_ITEMS[item_key]
            user = db.get_user(interaction.user.id)

            if user["balance"] < item["price"]:
                await interaction.response.send_message(
                    f"❌ Lacag kuguma filan si aad u iibsato **{item['name']}**.",
                    ephemeral=True,
                )
                return

            db.update_user(interaction.user.id, balance=user["balance"] - item["price"])
            db.add_item(interaction.user.id, item_key, 1)

            await interaction.response.send_message(
                f"✅ Waxaad iibsatay **{item['name']}**! Eeg /inventory si aad u xidho (equip).",
                ephemeral=True,
            )

        return callback


class InventoryView(discord.ui.View):
    """Select menu to equip weapons/armor or use potions from inventory."""

    def __init__(self, owner_id: int, inventory: dict):
        super().__init__(timeout=60)
        self.owner_id = owner_id

        options = []
        for key, qty in inventory.items():
            if key not in SHOP_ITEMS or qty <= 0:
                continue
            item = SHOP_ITEMS[key]
            action = "Xidh" if item["type"] in ("weapon", "armor") else (
                "Isticmaal" if item["type"] == "potion" else "Daawo"
            )
            options.append(
                discord.SelectOption(
                    label=f"{item['name']} (x{qty})",
                    value=key,
                    description=f"{action} - {item['desc'][:90]}",
                )
            )

        if not options:
            options.append(discord.SelectOption(label="Wax alaab ahi kuma jiraan", value="none"))

        select = discord.ui.Select(placeholder="Dooro alaab (Equip / Use)...", options=options[:25])
        select.callback = self.on_select
        self.add_item(select)
        self.select = select

    async def on_select(self, interaction: discord.Interaction):
        if interaction.user.id != self.owner_id:
            await interaction.response.send_message(
                "❌ Alaabtan kuma lihid.", ephemeral=True
            )
            return

        key = self.select.values[0]
        if key == "none":
            await interaction.response.send_message("Wax alaab ahi kuma jiraan.", ephemeral=True)
            return

        item = SHOP_ITEMS[key]
        user = db.get_user(interaction.user.id)

        if item["type"] == "weapon":
            db.update_user(interaction.user.id, equipped_weapon=key)
            await interaction.response.send_message(
                f"⚔️ Waxaad xidhatay **{item['name']}** sidaa hubkaaga.", ephemeral=True
            )

        elif item["type"] == "armor":
            db.update_user(interaction.user.id, equipped_armor=key)
            await interaction.response.send_message(
                f"🛡️ Waxaad xidhatay **{item['name']}** sidaa gaashaankaaga.", ephemeral=True
            )

        elif item["type"] == "potion":
            if not db.remove_item(interaction.user.id, key, 1):
                await interaction.response.send_message("❌ Alaab kuma haysatid.", ephemeral=True)
                return
            new_hp = min(user["max_hp"], user["hp"] + item["power"])
            db.update_user(interaction.user.id, hp=new_hp)
            await interaction.response.send_message(
                f"🧪 Waxaad cabtay **{item['name']}**! HP-gaagu hadda waa **{new_hp}/{user['max_hp']}**.",
                ephemeral=True,
            )

        else:
            await interaction.response.send_message(
                f"💎 **{item['name']}** waa alaab qaali ah — wax dagaal kuma taro.",
                ephemeral=True,
            )


class FightChallengeView(discord.ui.View):
    """Accept / Decline buttons for PvP duels."""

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

        await interaction.response.edit_message(
            content="⚔️ Dagaalku waa bilaabmay!", view=self
        )
        await run_battle(interaction, self.challenger, self.opponent)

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
            content=f"{self.opponent.mention} wuu diiday dagaalka.", view=self
        )


async def run_battle(interaction: discord.Interaction, p1: discord.Member, p2: discord.Member):
    u1 = db.get_user(p1.id)
    u2 = db.get_user(p2.id)

    hp1, hp2 = u1["max_hp"], u2["max_hp"]
    pow1 = 10 + weapon_power(u1) + (u1["level"] - 1) * 2
    pow2 = 10 + weapon_power(u2) + (u2["level"] - 1) * 2
    def1 = armor_power(u1)
    def2 = armor_power(u2)

    log = []
    turn = 1
    while hp1 > 0 and hp2 > 0 and turn <= 20:
        dmg1 = max(1, pow1 + random.randint(-3, 5) - def2)
        hp2 -= dmg1
        log.append(f"⚔️ {p1.display_name} → {dmg1} dmg ({p2.display_name}: {max(hp2, 0)} HP)")

        if hp2 <= 0:
            break

        dmg2 = max(1, pow2 + random.randint(-3, 5) - def1)
        hp1 -= dmg2
        log.append(f"⚔️ {p2.display_name} → {dmg2} dmg ({p1.display_name}: {max(hp1, 0)} HP)")
        turn += 1

    if hp1 <= 0 and hp2 <= 0:
        winner, loser = (p1, p2) if random.random() < 0.5 else (p2, p1)
    elif hp1 <= 0:
        winner, loser = p2, p1
    else:
        winner, loser = p1, p2

    wu = db.get_user(winner.id)
    lu = db.get_user(loser.id)

    steal = min(lu["balance"], random.randint(20, 80) + wu["level"] * 5)
    xp_gain = 30 + wu["level"] * 5

    db.update_user(winner.id, balance=wu["balance"] + steal)
    db.update_user(loser.id, balance=lu["balance"] - steal)

    new_level, new_xp, new_max_hp, leveled_up = level_up_check(
        wu["level"], wu["xp"] + xp_gain, wu["max_hp"]
    )
    db.update_user(
        winner.id,
        level=new_level,
        xp=new_xp,
        max_hp=new_max_hp,
        hp=min(new_max_hp, wu["hp"]),
    )

    # Loser HP set to 1 (not killed permanently)
    db.update_user(loser.id, hp=1)

    desc = "\n".join(log[-10:])
    desc += f"\n\n🏆 **{winner.display_name}** waa guuleystaha dagaalka!"
    desc += f"\n💰 Wuxuu/ay ka qaatay **{steal} {CURRENCY}** + **{xp_gain} XP**."
    if leveled_up:
        desc += f"\n🎉 {winner.display_name} wuxuu/ay gaaray **Level {new_level}**!"
    desc += f"\n💔 {loser.display_name} HP-giisu wuxuu hadda yahay **1**, isticmaal /rest ama daawo si aad u soo kabsato."

    embed = discord.Embed(title="🥊 Natiijada Dagaalka", description=desc, color=EMBED_COLOR)
    await interaction.followup.send(embed=embed)


# ---------------------------------------------------------------------------
# Cog
# ---------------------------------------------------------------------------
class RPG(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot

    # ------------------------------------------------------------------
    # /profile
    # ------------------------------------------------------------------
    @app_commands.command(name="profile", description="Eeg profile-kaaga: level, XP, HP, hub.")
    @app_commands.describe(member="Qofka aad rabto inaad eegto (ikhtiyaari)")
    async def profile(self, interaction: discord.Interaction, member: discord.Member = None):
        member = member or interaction.user
        user = db.get_user(member.id)

        weapon = SHOP_ITEMS.get(user["equipped_weapon"], {}).get("name", "Wax ma jiro")
        armor = SHOP_ITEMS.get(user["equipped_armor"], {}).get("name", "Wax ma jiro")

        need = xp_for_level(user["level"])
        bar = progress_bar(user["xp"], need)

        embed = discord.Embed(title=f"🧙 Profile - {member.display_name}", color=EMBED_COLOR)
        embed.add_field(name="🆙 Level", value=str(user["level"]), inline=True)
        embed.add_field(name="✨ XP", value=f"{user['xp']}/{need}\n{bar}", inline=True)
        embed.add_field(name="❤️ HP", value=f"{user['hp']}/{user['max_hp']}", inline=True)
        embed.add_field(name="🗡️ Hubka", value=weapon, inline=True)
        embed.add_field(name="🛡️ Gaashaanka", value=armor, inline=True)
        embed.add_field(name="💰 Lacagta", value=f"{user['balance']} {CURRENCY}", inline=True)
        embed.set_thumbnail(url=member.display_avatar.url)
        await interaction.response.send_message(embed=embed)

    # ------------------------------------------------------------------
    # /hunt
    # ------------------------------------------------------------------
    @app_commands.command(name="hunt", description="Tag ugaarsiga si aad u kasbato lacag iyo XP.")
    async def hunt(self, interaction: discord.Interaction):
        user = db.get_user(interaction.user.id)
        last = parse_time(user["last_hunt"])

        if last and now_utc() - last < timedelta(minutes=15):
            remaining = timedelta(minutes=15) - (now_utc() - last)
            minutes = int(remaining.total_seconds() // 60) + 1
            await interaction.response.send_message(
                f"⏳ Sug **{minutes} daqiiqo** ka hor inta aad mar kale ugaarsanayso.",
                ephemeral=True,
            )
            return

        if user["hp"] <= 10:
            await interaction.response.send_message(
                "❤️ HP-gaagu aad buu u yar yahay! Isticmaal /rest ama daawo si aad u kabsato.",
                ephemeral=True,
            )
            return

        monster = random.choice(MONSTERS)
        player_power = 10 + weapon_power(user) + (user["level"] - 1) * 2
        roll = player_power + random.randint(0, 15)
        monster_roll = monster["power"] + random.randint(0, 15)

        db.update_user(interaction.user.id, last_hunt=now_utc().isoformat())

        if roll >= monster_roll:
            reward = random.randint(*monster["reward"])
            xp_gain = monster["xp"]
            new_level, new_xp, new_max_hp, leveled_up = level_up_check(
                user["level"], user["xp"] + xp_gain, user["max_hp"]
            )
            db.update_user(
                interaction.user.id,
                balance=user["balance"] + reward,
                level=new_level,
                xp=new_xp,
                max_hp=new_max_hp,
                hp=min(new_max_hp, user["hp"]),
            )

            desc = (
                f"Waxaad la kulantay **{monster['name']}** oo aad ku guulaysatay!\n"
                f"💰 +{reward} {CURRENCY}\n✨ +{xp_gain} XP"
            )
            if leveled_up:
                desc += f"\n🎉 Waxaad gaartay **Level {new_level}**!"
            color = EMBED_COLOR
            title = "🏹 Ugaarsi Guul!"
        else:
            dmg = random.randint(5, 20)
            new_hp = max(1, user["hp"] - dmg)
            db.update_user(interaction.user.id, hp=new_hp)
            desc = (
                f"Waxaad la kulantay **{monster['name']}**, wuuna ku dhuftay!\n"
                f"💔 -{dmg} HP (Hadda: {new_hp}/{user['max_hp']})"
            )
            color = ERROR_COLOR
            title = "🏹 Ugaarsi - Waa Laga Adkaaday!"

        embed = discord.Embed(title=title, description=desc, color=color)
        await interaction.response.send_message(embed=embed)

    # ------------------------------------------------------------------
    # /fight
    # ------------------------------------------------------------------
    @app_commands.command(name="fight", description="U sheeg dagaal qof kale (PvP).")
    @app_commands.describe(member="Qofka aad la dagaallami rabto")
    async def fight(self, interaction: discord.Interaction, member: discord.Member):
        if member.id == interaction.user.id:
            await interaction.response.send_message("❌ Naftaada kuma dagaallami kartid.", ephemeral=True)
            return
        if member.bot:
            await interaction.response.send_message("❌ Bot-ka kuma dagaallami kartid.", ephemeral=True)
            return

        u1 = db.get_user(interaction.user.id)
        u2 = db.get_user(member.id)
        if u1["hp"] <= 5:
            await interaction.response.send_message(
                "❤️ HP-gaagu aad buu u yar yahay si aad u dagaallanto. Isticmaal /rest.", ephemeral=True
            )
            return
        if u2["hp"] <= 5:
            await interaction.response.send_message(
                f"❤️ {member.display_name} HP-giisu aad buu u yar yahay si dagaal loogu galo hadda.",
                ephemeral=True,
            )
            return

        embed = discord.Embed(
            title="⚔️ Dagaal Caawiye!",
            description=(
                f"{interaction.user.mention} wuxuu ku tilmaamay {member.mention} dagaal!\n"
                f"{member.mention}, ma aqbalaysaa?"
            ),
            color=EMBED_COLOR,
        )
        view = FightChallengeView(interaction.user, member)
        await interaction.response.send_message(embed=embed, view=view)

    # ------------------------------------------------------------------
    # /rest
    # ------------------------------------------------------------------
    @app_commands.command(name="rest", description="Nasasho - soo kabso HP-gaaga (cooldown 30 daqiiqo).")
    async def rest(self, interaction: discord.Interaction):
        user = db.get_user(interaction.user.id)

        # Cooldown is stored inside the inventory JSON under a special key.
        rest_key = "_rest_last"
        inv = user["inventory"]
        last_rest = parse_time(inv.get(rest_key)) if isinstance(inv.get(rest_key), str) else None

        if last_rest and now_utc() - last_rest < timedelta(minutes=30):
            remaining = timedelta(minutes=30) - (now_utc() - last_rest)
            minutes = int(remaining.total_seconds() // 60) + 1
            await interaction.response.send_message(
                f"⏳ Sug **{minutes} daqiiqo** ka hor inta aad mar kale nasanayso.", ephemeral=True
            )
            return

        inv[rest_key] = now_utc().isoformat()
        db.update_user(interaction.user.id, hp=user["max_hp"], inventory=inv)
        await interaction.response.send_message(
            f"😴 Waad nasatay! HP-gaagu hadda waa **{user['max_hp']}/{user['max_hp']}**."
        )

    # ------------------------------------------------------------------
    # /shop
    # ------------------------------------------------------------------
    @app_commands.command(name="shop", description="Fur dukaanka si aad hub, gaashaan iyo daawo u iibsato.")
    async def shop(self, interaction: discord.Interaction):
        lines = []
        for item in SHOP_ITEMS.values():
            lines.append(f"**{item['name']}** — {item['price']} {CURRENCY}\n_{item['desc']}_")

        embed = discord.Embed(
            title="🛒 Dukaanka Isamee",
            description="\n\n".join(lines),
            color=EMBED_COLOR,
        )
        embed.set_footer(text="Riix badhanka alaabta aad doonayso si aad u iibsato.")
        await interaction.response.send_message(embed=embed, view=ShopView(interaction.user.id))

    # ------------------------------------------------------------------
    # /inventory
    # ------------------------------------------------------------------
    @app_commands.command(name="inventory", description="Eeg alaabtaada oo xidh/isticmaal.")
    async def inventory(self, interaction: discord.Interaction):
        user = db.get_user(interaction.user.id)
        inv = {k: v for k, v in user["inventory"].items() if k in SHOP_ITEMS}

        if not inv:
            desc = "Alaab kuma haysatid. Isticmaal /shop si aad wax u iibsato!"
        else:
            lines = []
            for key, qty in inv.items():
                item = SHOP_ITEMS[key]
                lines.append(f"{item['name']} x{qty}")
            desc = "\n".join(lines)

        weapon = SHOP_ITEMS.get(user["equipped_weapon"], {}).get("name", "Wax ma jiro")
        armor = SHOP_ITEMS.get(user["equipped_armor"], {}).get("name", "Wax ma jiro")

        embed = discord.Embed(title=f"🎒 Alaabta {interaction.user.display_name}", description=desc, color=EMBED_COLOR)
        embed.add_field(name="🗡️ Hub la xidhay", value=weapon, inline=True)
        embed.add_field(name="🛡️ Gaashaan la xidhay", value=armor, inline=True)

        await interaction.response.send_message(embed=embed, view=InventoryView(interaction.user.id, inv))

    # ------------------------------------------------------------------
    # /rob  (GTA-style bank robbery / mugging)
    # ------------------------------------------------------------------
    @app_commands.command(name="rob", description="Isku day inaad lacag ka xado qof kale (halis leh!).")
    @app_commands.describe(member="Qofka aad rabto inaad ka xadid")
    async def rob(self, interaction: discord.Interaction, member: discord.Member):
        if member.id == interaction.user.id:
            await interaction.response.send_message("❌ Naftaada kama xadi kartid.", ephemeral=True)
            return
        if member.bot:
            await interaction.response.send_message("❌ Bot-ka kama xadi kartid.", ephemeral=True)
            return

        robber = db.get_user(interaction.user.id)
        victim = db.get_user(member.id)

        # Jail check
        jail_until = parse_time(robber.get("jail_until"))
        if jail_until and now_utc() < jail_until:
            remaining = jail_until - now_utc()
            minutes = int(remaining.total_seconds() // 60) + 1
            await interaction.response.send_message(
                f"🚔 Waxaad ku jirtaa xabsi! Sug **{minutes} daqiiqo**.", ephemeral=True
            )
            return

        # Cooldown check
        last = parse_time(robber.get("last_rob"))
        if last and now_utc() - last < timedelta(minutes=20):
            remaining = timedelta(minutes=20) - (now_utc() - last)
            minutes = int(remaining.total_seconds() // 60) + 1
            await interaction.response.send_message(
                f"⏳ Sug **{minutes} daqiiqo** ka hor inta aad mar kale tijaabinayso.", ephemeral=True
            )
            return

        if victim["balance"] < 50:
            await interaction.response.send_message(
                f"❌ {member.display_name} lacag ku filan oo gacanta ku haysto ma laha (kayd waa badbaado).",
                ephemeral=True,
            )
            return

        db.update_user(interaction.user.id, last_rob=now_utc().isoformat())

        success = random.random() < 0.45  # 45% success chance

        if success:
            stolen = random.randint(int(victim["balance"] * 0.1), int(victim["balance"] * 0.35))
            stolen = max(stolen, 10)
            db.update_user(member.id, balance=victim["balance"] - stolen)
            db.update_user(interaction.user.id, balance=robber["balance"] + stolen)

            embed = discord.Embed(
                title="🏦 Xadigii waa Guuleystay!",
                description=(
                    f"{interaction.user.mention} wuxuu/ay ka xaday {member.mention} "
                    f"**{stolen} {CURRENCY}**! 🏃💨"
                ),
                color=EMBED_COLOR,
            )
        else:
            fine = random.randint(50, 150)
            fine = min(fine, robber["balance"])
            jail_minutes = random.randint(10, 25)
            db.update_user(
                interaction.user.id,
                balance=robber["balance"] - fine,
                jail_until=(now_utc() + timedelta(minutes=jail_minutes)).isoformat(),
            )

            embed = discord.Embed(
                title="🚔 Waa Lagu Qabtay!",
                description=(
                    f"{interaction.user.mention} waa lagu qabtay! "
                    f"Wuxuu/ay bixiyay ganaax **{fine} {CURRENCY}** "
                    f"oo wuxuu/ay xabsiga ku jiraa **{jail_minutes} daqiiqo**."
                ),
                color=ERROR_COLOR,
            )

        await interaction.response.send_message(embed=embed)


async def setup(bot: commands.Bot):
    await bot.add_cog(RPG(bot))

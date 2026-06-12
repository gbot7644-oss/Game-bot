import discord
from discord import app_commands
from discord.ext import commands

from config import EMBED_COLOR, CURRENCY

HELP_PAGES = {
    "main": {
        "title": "📖 Isamee Bot - Caawimaad",
        "description": (
            "Ku soo dhowow **Isamee Bot**! Halkan waxaad ka heli kartaa dhammaan "
            "ciyaaraha bot-ku bixiyo.\n\n"
            "Riix badhanka qaybta aad rabto si aad u aragto commands-keeda.\n\n"
            "🧠 **Quiz** — su'aalo Soomaali, Diin, Juqraafi, Football\n"
            "⚔️ **RPG** — ugaarsi, dagaal, hub, level\n"
            "💰 **Economy & Casino** — lacag, dukaan, slots\n"
            "🐟 **Fishing** — kalluumeysi, suuq\n"
            "🃏 **Card Battle** — kaadhadh, dagaal, rank\n"
            "🏰 **Bank Robbery** — `/rob`"
        ),
    },
    "quiz": {
        "title": "🧠 Quiz Commands",
        "description": (
            "**/quiz [category]**\n"
            "Su'aal random ah oo ka mid ah Soomaali, Diin, Juqraafi ama Football. "
            "Riix badhanka (A/B/C/D) si aad u jawaabto. Jawaab sax ah = +10 quiz points, +5 XP.\n\n"
            "**/quizleaderboard**\n"
            "Eeg kuwa ugu dhibcaha quiz-ka badan server-ka."
        ),
    },
    "rpg": {
        "title": "⚔️ RPG Adventure Commands",
        "description": (
            "**/profile [member]**\n"
            "Eeg level, XP, HP, hubka iyo gaashaanka aad xidhan tahay, iyo lacagtaada.\n\n"
            "**/hunt**\n"
            "Tag ugaarsi (cooldown 15 daqiiqo). Haddii aad guulaysato waxaad heli "
            f"doontaa lacag ({CURRENCY}) iyo XP; haddii aad ka adkaato waxaad lumin doontaa HP.\n\n"
            "**/fight @member**\n"
            "U sheeg dagaal qof kale. Qofka loo sheegay wuxuu leeyahay buttons "
            "Accept/Decline. Guuleystuhu wuxuu ka qaataa lacag + XP, ka adkaaduhu HP-giisu wuxuu noqdaa 1.\n\n"
            "**/rest**\n"
            "Soo kabso HP-gaaga oo dhammaystiran (cooldown 30 daqiiqo).\n\n"
            "**/inventory**\n"
            "Eeg alaabtaada. Dropdown menu ayaa lagu xidhaa (equip) hub/gaashaan "
            "ama lagu isticmaalo (use) daawooyinka."
        ),
    },
    "economy": {
        "title": "💰 Economy & Casino Commands",
        "description": (
            "**/balance [member]**\n"
            "Eeg lacagtaada — gacanta (wallet) iyo bangiga (bank).\n\n"
            "**/daily**\n"
            "Qaado abaalmarin maalinle ah (cooldown 24 saac).\n\n"
            "**/work**\n"
            "Tag shaqo si aad lacag u kasbato (cooldown 1 saac).\n\n"
            "**/deposit <amount>** / **/withdraw <amount>**\n"
            "Lacag u dhig ama ka soo qaad bangiga (badbaado xagga /rob).\n\n"
            "**/pay @member <amount>**\n"
            "U dir lacag isticmaale kale.\n\n"
            "**/shop**\n"
            "Fur dukaanka — buttons ayaa lagu iibsadaa hub, gaashaan, daawooyin iyo taag qaali ah.\n\n"
            "**/slots <bet>**\n"
            "Ciyaar slot machine ah. Saddex isleeg = jackpot (ilaa x20), laba isleeg = "
            "break-even, wax aan isleeg ahayni = waad lumisaa sharaxa.\n\n"
            "**/leaderboard**\n"
            "Kuwa ugu lacagta badan server-ka (wallet + bank)."
        ),
    },
    "fishing": {
        "title": "🐟 Fishing Game Commands",
        "description": (
            "**/fish**\n"
            "Tag kalluumeysiga (cooldown 10 daqiiqo). 8 nooc oo kalluun ah ayaa "
            "jira, oo ka bilaabma Common ilaa Legendary (✨ Kalluunka Dahabka ah).\n\n"
            "**/fishbag**\n"
            "Eeg kalluunka aad qabatay iyo qiimahooda. Button \"Iibi Dhammaan\" "
            "ayaa kuu beddeli doona lacag.\n\n"
            "**/fishmarket**\n"
            "Eeg qiimaha kalluunka kala duwan ee suuqa."
        ),
    },
    "cards": {
        "title": "🃏 Card Battle Commands",
        "description": (
            "**/cardpack**\n"
            "Fur baakidh kaadh oo cusub (cooldown 1 saac). 8 nooc oo kaadh ah "
            "(Common → Legendary), mid kastaa wuxuu leeyahay ATK iyo DEF.\n\n"
            "**/cards**\n"
            "Eeg collection-kaaga kaadhadhka, ATK/DEF guud, iyo rank-kaaga "
            "(Bronze → Legend).\n\n"
            "**/cardfight @member**\n"
            "U sheeg dagaal kaadhadh qof kale (buttons Accept/Decline). "
            "Guulu waxay kor u qaadaysaa rating-kaaga (ELO-style).\n\n"
            "**/cardrank**\n"
            "Leaderboard rank-ka dagaalka kaadhadhka."
        ),
    },
    "robbery": {
        "title": "🏰 Bank Robbery Commands",
        "description": (
            "**/rob @member**\n"
            "Isku day inaad lacag (gacanta) ka xado qof kale.\n\n"
            "• 45% guul — waxaad ka xadaysaa 10%-35% lacagtiisa gacanta ku haysato.\n"
            "• 55% lama-guuleyste — waxaad bixisaa ganaax oo waxaad ku jirtaa "
            "xabsi 10-25 daqiiqo (kuma fici kartid /rob mar kale).\n\n"
            "💡 Talo: Lacagtaada ku kaydso `/deposit` bangiga si aan laguu xadi karin!"
        ),
    },
}

CATEGORY_BUTTONS = [
    ("🧠 Quiz", "quiz"),
    ("⚔️ RPG", "rpg"),
    ("💰 Economy", "economy"),
    ("🐟 Fishing", "fishing"),
    ("🃏 Cards", "cards"),
    ("🏰 Robbery", "robbery"),
]


def build_embed(page_key: str) -> discord.Embed:
    page = HELP_PAGES[page_key]
    embed = discord.Embed(title=page["title"], description=page["description"], color=EMBED_COLOR)
    if page_key != "main":
        embed.set_footer(text="Riix '🏠 Hoyga' si aad ugu noqoto liiska guud.")
    return embed


class HelpView(discord.ui.View):
    def __init__(self, owner_id: int):
        super().__init__(timeout=120)
        self.owner_id = owner_id

        for label, key in CATEGORY_BUTTONS:
            btn = discord.ui.Button(label=label, style=discord.ButtonStyle.secondary)
            btn.callback = self.make_callback(key)
            self.add_item(btn)

        home_btn = discord.ui.Button(label="🏠 Hoyga", style=discord.ButtonStyle.primary, row=2)
        home_btn.callback = self.make_callback("main")
        self.add_item(home_btn)

    def make_callback(self, page_key: str):
        async def callback(interaction: discord.Interaction):
            if interaction.user.id != self.owner_id:
                await interaction.response.send_message(
                    "❌ Isticmaal `/help` si aad u hesho menu-gaaga gaarka ah.", ephemeral=True
                )
                return
            await interaction.response.edit_message(embed=build_embed(page_key), view=self)

        return callback

    async def on_timeout(self):
        for child in self.children:
            child.disabled = True


class Help(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot

    @app_commands.command(name="help", description="Eeg dhammaan commands-ka Isamee Bot.")
    async def help_command(self, interaction: discord.Interaction):
        await interaction.response.send_message(embed=build_embed("main"), view=HelpView(interaction.user.id))


async def setup(bot: commands.Bot):
    await bot.add_cog(Help(bot))

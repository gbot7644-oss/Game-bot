import discord

EMBED_COLOR = discord.Color.from_rgb(46, 204, 113)
ERROR_COLOR = discord.Color.from_rgb(231, 76, 60)

CURRENCY = "🪙"

# ---------------------------------------------------------------------------
# Shop items
# key -> {name, price, type (weapon/armor/potion/trophy), power, desc}
# ---------------------------------------------------------------------------
SHOP_ITEMS = {
    "seef_qadiimi": {
        "name": "🗡️ Seef Qadiimi",
        "price": 150,
        "type": "weapon",
        "power": 8,
        "desc": "Hub fudud oo kor u qaada awoodda weerarka (+8).",
    },
    "seef_dahab": {
        "name": "⚔️ Seef Dahab ah",
        "price": 600,
        "type": "weapon",
        "power": 20,
        "desc": "Hub xoog leh oo aad u dagaalan karto (+20).",
    },
    "gaashaan_qori": {
        "name": "🛡️ Gaashaan Qori",
        "price": 120,
        "type": "armor",
        "power": 6,
        "desc": "Yarayn waxyeelada lagu geysto (+6 ilaalin).",
    },
    "gaashaan_bir": {
        "name": "🛡️ Gaashaan Bir",
        "price": 450,
        "type": "armor",
        "power": 15,
        "desc": "Ilaalin saro ah oo dagaalka kaa badbaadiya (+15).",
    },
    "potion": {
        "name": "🧪 Daawo Caafimaad",
        "price": 50,
        "type": "potion",
        "power": 30,
        "desc": "Soo celisa 30 HP marka la cabbo.",
    },
    "potion_weyn": {
        "name": "🧴 Daawo Weyn",
        "price": 120,
        "type": "potion",
        "power": 75,
        "desc": "Soo celisa 75 HP marka la cabbo.",
    },
    "tag_isamee": {
        "name": "💎 Taag Isamee",
        "price": 1000,
        "type": "trophy",
        "power": 0,
        "desc": "Alaab qaali ah oo sumcad kor u qaadda. Wax dagaal kuma taro.",
    },
}

# ---------------------------------------------------------------------------
# Monsters for /hunt
# ---------------------------------------------------------------------------
MONSTERS = [
    {"name": "🐺 Yeey", "hp": 30, "power": 5, "reward": (20, 50), "xp": 10},
    {"name": "🐍 Mas", "hp": 25, "power": 4, "reward": (15, 40), "xp": 8},
    {"name": "🦂 Dhilbis", "hp": 20, "power": 3, "reward": (10, 30), "xp": 6},
    {"name": "🐻 Orso", "hp": 60, "power": 9, "reward": (50, 100), "xp": 25},
    {"name": "👹 Jinni", "hp": 80, "power": 12, "reward": (70, 150), "xp": 40},
    {"name": "🐉 Masduulaha", "hp": 150, "power": 18, "reward": (150, 300), "xp": 100},
]


def xp_for_level(level: int) -> int:
    """XP needed to advance from `level` to `level + 1`."""
    return level * 100


def level_up_check(level: int, xp: int, max_hp: int):
    """Returns (new_level, new_xp, new_max_hp, leveled_up: bool)."""
    leveled_up = False
    while xp >= xp_for_level(level):
        xp -= xp_for_level(level)
        level += 1
        max_hp += 10
        leveled_up = True
    return level, xp, max_hp, leveled_up


# ---------------------------------------------------------------------------
# 🧠 Quiz questions
# Each: {"q": str, "options": [4 strings], "answer": index 0-3}
# ---------------------------------------------------------------------------
QUIZ_QUESTIONS = {
    "soomaali": [
        {"q": "Magaalada hoose ee Soomaaliya (caasimadda) waa?", "options": ["Hargeysa", "Muqdisho", "Boosaaso", "Kismaayo"], "answer": 1},
        {"q": "Sanadkii Soomaaliya xornimada qaadatay (Jubaland-Koonfur)?", "options": ["1960", "1950", "1970", "1991"], "answer": 0},
        {"q": "Calanka Soomaaliya wuxuu leeyahay xiddig intee le'eg?", "options": ["3", "5", "7", "1"], "answer": 1},
        {"q": "Luqadda rasmiga ah ee Soomaaliya waa?", "options": ["Af-Soomaali oo kaliya", "Af-Soomaali iyo Af-Carabi", "Af-Ingiriisi", "Af-Faransiis"], "answer": 1},
        {"q": "Webiga ugu dheer ee Soomaaliya waa?", "options": ["Webi Shabeelle", "Webi Jubba", "Webi Niil", "Webi Tigris"], "answer": 1},
        {"q": "Gobolka Soomaaliya ee ku yaal bariga ugu fog (Geeska Afrika)?", "options": ["Bari", "Gedo", "Sool", "Awdal"], "answer": 0},
        {"q": "Cuntada caanaha ah ee Soomaalida lagu cuno subax inta badan?", "options": ["Canjeero", "Pizza", "Sushi", "Pasta"], "answer": 0},
    ],
    "diin": [
        {"q": "Tiro salaadaha maalintii ee waajibka ah?", "options": ["3", "4", "5", "6"], "answer": 2},
        {"q": "Bisha Soonku ku waajibtay Muslimiinta waa?", "options": ["Ramadaan", "Shawwaal", "Rajab", "Muharram"], "answer": 0},
        {"q": "Kitaabka hoose ee Islaamka waa?", "options": ["Tawreed", "Injiil", "Qur'aanka", "Sabuur"], "answer": 2},
        {"q": "Tiirarka Islaamka guud ahaan waa intee?", "options": ["3", "4", "5", "7"], "answer": 2},
        {"q": "Halka Muslimiintu u jeestaan markay tukanayaan?", "options": ["Qiblada/Kacbada", "Bariga", "Galbeed", "Waqooyi"], "answer": 0},
        {"q": "Nebigeenna (SCW) wuxuu ku dhashay magaalada?", "options": ["Madiina", "Maka", "Yaman", "Shaam"], "answer": 1},
    ],
    "juqraafi": [
        {"q": "Qaaradda ugu weyn adduunka?", "options": ["Afrika", "Aasiya", "Yurub", "Ameerika"], "answer": 1},
        {"q": "Badweynta ugu weyn adduunka?", "options": ["Atlantic", "Hindiya", "Pacific", "Arctic"], "answer": 2},
        {"q": "Buurta ugu dheer adduunka?", "options": ["Kilimanjaro", "Everest", "Elbrus", "Kenya"], "answer": 1},
        {"q": "Wadanka leh dadweynaha ugu badan adduunka?", "options": ["USA", "India", "China", "Indonesia"], "answer": 2},
        {"q": "Lamadegaanka ugu weyn adduunka?", "options": ["Sahara", "Gobi", "Kalahari", "Arctic"], "answer": 0},
        {"q": "Magaalada caasimadda Masar (Egypt)?", "options": ["Cairo", "Alexandria", "Giza", "Luxor"], "answer": 0},
    ],
    "football": [
        {"q": "Intee jeer Brazil ku guuleysatay World Cup?", "options": ["3", "4", "5", "6"], "answer": 2},
        {"q": "Ciyaartoy 'GOAT' loo yaqaan Messi wuxuu ka soo jeedaa wadanka?", "options": ["Brazil", "Argentina", "Spain", "Portugal"], "answer": 1},
        {"q": "World Cup 2022 waxa ku qabsoomay wadanka?", "options": ["Qatar", "Russia", "France", "Brazil"], "answer": 0},
        {"q": "Inta ciyaartoy ee kooxba isugu jiraan garoonka (football)?", "options": ["9", "10", "11", "12"], "answer": 2},
        {"q": "Kooxda 'Los Blancos' loo yaqaan?", "options": ["Barcelona", "Real Madrid", "Liverpool", "Bayern"], "answer": 1},
        {"q": "Cristiano Ronaldo wuxuu ka soo jeedaa wadanka?", "options": ["Spain", "Brazil", "Portugal", "Italy"], "answer": 2},
    ],
}

QUIZ_CATEGORY_NAMES = {
    "soomaali": "🇸🇴 Soomaali",
    "diin": "🕌 Diin",
    "juqraafi": "🌍 Juqraafi",
    "football": "⚽ Football",
}

# ---------------------------------------------------------------------------
# 🐟 Fishing
# Inventory keys are prefixed with "fish_" so they never collide with shop items.
# ---------------------------------------------------------------------------
FISH_ITEMS = {
    "fish_sardiin": {"name": "🐟 Sardiin", "rarity": "Common", "value": 10},
    "fish_qarsoon": {"name": "🐠 Kalluun Midabley", "rarity": "Common", "value": 15},
    "fish_safan": {"name": "🦈 Safanka Yar", "rarity": "Uncommon", "value": 40},
    "fish_lobster": {"name": "🦞 Lobster", "rarity": "Uncommon", "value": 60},
    "fish_octopus": {"name": "🐙 Octopus", "rarity": "Rare", "value": 120},
    "fish_tuna": {"name": "🐟 Tuna Weyn", "rarity": "Rare", "value": 150},
    "fish_shark": {"name": "🦈 Sharka Weyn", "rarity": "Epic", "value": 300},
    "fish_golden": {"name": "✨ Kalluunka Dahabka ah", "rarity": "Legendary", "value": 800},
}

# Weight = how common it is (higher = more common)
FISH_WEIGHTS = {
    "fish_sardiin": 30,
    "fish_qarsoon": 25,
    "fish_safan": 18,
    "fish_lobster": 12,
    "fish_octopus": 7,
    "fish_tuna": 5,
    "fish_shark": 2,
    "fish_golden": 1,
}

# ---------------------------------------------------------------------------
# 🃏 Card Battle
# Inventory keys are prefixed with "card_" so they never collide with other items.
# ---------------------------------------------------------------------------
CARD_POOL = {
    "card_recruit": {"name": "🪖 Askari Cusub", "rarity": "Common", "atk": 8, "def": 6},
    "card_archer": {"name": "🏹 Qaansoole", "rarity": "Common", "atk": 10, "def": 5},
    "card_knight": {"name": "🛡️ Fardooley", "rarity": "Uncommon", "atk": 14, "def": 12},
    "card_mage": {"name": "🔮 Saaxir", "rarity": "Uncommon", "atk": 18, "def": 8},
    "card_general": {"name": "⭐ Guuto-hoggaamiye", "rarity": "Rare", "atk": 24, "def": 18},
    "card_assassin": {"name": "🗡️ Gacan-ku-dhiigle", "rarity": "Rare", "atk": 30, "def": 10},
    "card_dragon": {"name": "🐉 Masduulaha", "rarity": "Epic", "atk": 40, "def": 28},
    "card_phoenix": {"name": "🔥 Shimbirta Dabka", "rarity": "Legendary", "atk": 55, "def": 35},
}

CARD_WEIGHTS = {
    "card_recruit": 30,
    "card_archer": 25,
    "card_knight": 18,
    "card_mage": 14,
    "card_general": 7,
    "card_assassin": 4,
    "card_dragon": 1.5,
    "card_phoenix": 0.5,
}

# Rank tiers based on card_rating (ELO-like)
RANK_TIERS = [
    (0, "🥉 Bronze"),
    (1000, "🥈 Silver"),
    (1150, "🥇 Gold"),
    (1300, "💎 Platinum"),
    (1500, "👑 Diamond"),
    (1750, "🏆 Legend"),
]


def get_rank(rating: int) -> str:
    name = RANK_TIERS[0][1]
    for threshold, rank_name in RANK_TIERS:
        if rating >= threshold:
            name = rank_name
        else:
            break
    return name

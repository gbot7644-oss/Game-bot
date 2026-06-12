# 🎮 Isamee Discord Game Bot

Bot dhammaystiran oo leh 6 nidaam ciyaareed, qoran Python (`discord.py`).

## ✨ Astaamaha (Features)

### ❓ /help
Liis dhammaystiran oo leh buttons qaybo ahaan (Quiz, RPG, Economy, Fishing,
Cards, Robbery) — qof kasta wuxuu isticmaali karaa si uu wax walba u arko.

### 🧠 1. Quiz Bot
- `/quiz [category]` – Soomaali, Diin, Juqraafi, Football (buttons A/B/C/D)
- `/quizleaderboard` – kuwa ugu dhibcaha badan

### ⚔️ 2. RPG Adventure
- `/profile` – level, XP, HP, hub
- `/hunt` – ugaarsi (monsters random, cooldown 15 min)
- `/fight @qof` – dagaal PvP (buttons Accept/Decline)
- `/rest` – soo kabso HP (cooldown 30 min)
- `/inventory` – eeg alaabtaada, xidh (equip) ama isticmaal (use)

### 💰 3. Economy + Casino
- `/balance`, `/daily`, `/work`, `/deposit`, `/withdraw`, `/pay`
- `/shop` – dukaan leh buttons (seef, gaashaan, daawo, taag)
- `/slots <bet>` – slot machine (jackpot up to x20)
- `/leaderboard` – kuwa ugu lacagta badan

### 🐟 4. Fishing Game
- `/fish` – kalluumeysi (8 nooc oo kalluun, cooldown 10 min)
- `/fishbag` – eeg kalluunkaaga + button "Iibi Dhammaan"
- `/fishmarket` – qiimaha kalluunka suuqa

### 🃏 5. Card Battle
- `/cardpack` – fur baakidh kaadh (8 nooc, cooldown 1 saac)
- `/cards` – eeg collection-kaaga + ATK/DEF guud + rank
- `/cardfight @qof` – dagaal kaadhadh (buttons Accept/Decline, ELO rank)
- `/cardrank` – leaderboard rank-ka (Bronze → Legend)

### 🏰 6. GTA-style Bank Robbery
- `/rob @qof` – isku day inaad lacag ka xado (45% guul, halis xabsi + ganaax)

## 🛠️ Sida loo Habeeyo (Setup)

1. **Rakib Python 3.10+**

2. **Geli (install) dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Samee Discord Application + Bot:**
   - Tag https://discord.com/developers/applications
   - Samee "New Application" → "Bot" → "Reset Token" → koobi token-ka
   - Hubi inay shaqaynayaan: `Message Content Intent` (ka hor ku shid Bot settings)

4. **Samee `.env`:**
   - Nuqul `.env.example` → magayso `.env`
   - Geli token-kaaga:
     ```
     DISCORD_TOKEN=token_botkaaga_halkan
     ```

5. **Ku dar bot-ka server-kaaga:**
   - OAuth2 → URL Generator → dooro `bot` iyo `applications.commands`
   - Permissions: `Send Messages`, `Use Slash Commands`, `Embed Links`
   - Furo URL-ka, dooro server-kaaga

6. **Hawl gali bot-ka:**
   ```bash
   python bot.py
   ```

   Marka uu online noqdo, slash commands-ka way muuqan doonaan server-kaaga
   (mararka qaarkood Discord wuxuu qaadan karaa ilaa 1 saac inuu globally update gareeyo,
   laakiin guild-specific sync wuxuu si dhaqso ah u shaqeeyaa).

## 📂 Qaab-dhismeedka Files

```
isamee_rpg_bot/
├── bot.py              # Main entry point
├── database.py         # SQLite database helpers
├── config.py           # Items, monsters, quizzes, fish, cards, levels
├── requirements.txt
├── .env.example
├── cogs/
│   ├── economy.py       # /balance /daily /work /pay /leaderboard /slots ...
│   ├── rpg.py           # /hunt /fight /shop /inventory /rob /profile /rest
│   ├── quiz.py          # /quiz /quizleaderboard
│   ├── fishing.py       # /fish /fishbag /fishmarket
│   └── cards.py         # /cardpack /cards /cardfight /cardrank
└── data/
    └── isamee.db        # SQLite (samaysma markii la hawl galiyo)
```

## 🔧 Sida loo Balaariyo (Extend)

- Ku dar alaab cusub: ku dar entry cusub `SHOP_ITEMS` gudaha `config.py`
- Ku dar monster cusub: ku dar entry cusub `MONSTERS` gudaha `config.py`
- Ku dar command cusub: u dar function cusub gudaha `cogs/economy.py` ama `cogs/rpg.py`
  oo isticmaal `@app_commands.command(...)`

## 💡 Talooyin

- Hubi inaad ileyso `.env` file (kuma jiro git push, sirta gaarka ah)
- Database-ka (`data/isamee.db`) wuxuu si automatic ah u samaysmaa markii bot-ku
  markii hore hawl galiyo
- Dhammaan 6-da nidaam (Quiz, RPG, Economy/Casino, Fishing, Card Battle, Bank
  Robbery) wadaagaan isla database-ka — markii la sameeyo `/profile` waxa lagu
  arki karaa wadarta lacagta, hubka, fish, kaadhadh, iyo rank-ka.

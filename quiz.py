import random

import discord
from discord import app_commands
from discord.ext import commands

import database as db
from config import (
    EMBED_COLOR,
    ERROR_COLOR,
    QUIZ_QUESTIONS,
    QUIZ_CATEGORY_NAMES,
    level_up_check,
)

class QuizView(discord.ui.View):
    def __init__(self, owner_id: int, question: dict, category: str):
        super().__init__(timeout=30)
        self.owner_id = owner_id
        self.question = question
        self.category = category
        self.answered = False

        for i, option in enumerate(question["options"]):
            label = f"{chr(65 + i)}) {option}"[:80]
            btn = discord.ui.Button(label=label, style=discord.ButtonStyle.primary)
            btn.callback = self.make_callback(i)
            self.add_item(btn)

    def make_callback(self, index: int):
        async def callback(interaction: discord.Interaction):
            if interaction.user.id != self.owner_id:
                await interaction.response.send_message(
                    "❌ Su'aalkan kuma lihid — isticmaal /quiz si aad mid kale u hesho.",
                    ephemeral=True,
                )
                return
            if self.answered:
                await interaction.response.send_message(
                    "⏳ Su'aalkan horey ayaa wax laga jawaabay.", ephemeral=True
                )
                return

            self.answered = True
            for child in self.children:
                child.disabled = True

            correct_index = self.question["answer"]
            user = db.get_user(interaction.user.id)

            if index == correct_index:
                points = 10
                xp_gain = 5
                new_level, new_xp, new_max_hp, leveled_up = level_up_check(
                    user["level"], user["xp"] + xp_gain, user["max_hp"]
                )
                db.update_user(
                    interaction.user.id,
                    quiz_points=user["quiz_points"] + points,
                    level=new_level,
                    xp=new_xp,
                    max_hp=new_max_hp,
                )
                desc = (
                    f"✅ **Sax!** Jawaabta saxda ahi waxay ahayd: "
                    f"**{chr(65 + correct_index)}) {self.question['options'][correct_index]}**\n\n"
                    f"+{points} quiz points, +{xp_gain} XP"
                )
                if leveled_up:
                    desc += f"\n🎉 Waxaad gaartay **Level {new_level}**!"
                color = EMBED_COLOR
                title = "🧠 Jawaab Sax ah!"
            else:
                desc = (
                    f"❌ **Khalad!** Waxaad doortay **{chr(65 + index)}) {self.question['options'][index]}**\n"
                    f"Jawaabta saxda ahi waxay ahayd: "
                    f"**{chr(65 + correct_index)}) {self.question['options'][correct_index]}**"
                )
                color = ERROR_COLOR
                title = "🧠 Jawaab Khalad ah"

            embed = discord.Embed(
                title=title,
                description=f"**{self.question['q']}**\n\n{desc}",
                color=color,
            )
            embed.set_footer(text=f"Qaybta: {QUIZ_CATEGORY_NAMES.get(self.category, self.category)}")
            await interaction.response.edit_message(embed=embed, view=self)

        return callback

    async def on_timeout(self):
        for child in self.children:
            child.disabled = True


class Quiz(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot

    @app_commands.command(name="quiz", description="Su'aal Soomaali, Diin, Juqraafi ama Football ah.")
    @app_commands.describe(category="Qaybta su'aalaha (haddii aadan dooran, mid random ah ayaa la siin doonaa)")
    @app_commands.choices(category=[
        app_commands.Choice(name="🇸🇴 Soomaali", value="soomaali"),
        app_commands.Choice(name="🕌 Diin", value="diin"),
        app_commands.Choice(name="🌍 Juqraafi", value="juqraafi"),
        app_commands.Choice(name="⚽ Football", value="football"),
    ])
    async def quiz(self, interaction: discord.Interaction, category: app_commands.Choice[str] = None):
        cat_key = category.value if category else random.choice(list(QUIZ_QUESTIONS.keys()))
        question = random.choice(QUIZ_QUESTIONS[cat_key])

        embed = discord.Embed(
            title=f"🧠 {QUIZ_CATEGORY_NAMES.get(cat_key, cat_key)} Quiz",
            description=f"**{question['q']}**",
            color=EMBED_COLOR,
        )
        for i, option in enumerate(question["options"]):
            embed.add_field(name=f"{chr(65 + i)}", value=option, inline=True)
        embed.set_footer(text="Waxaad haysataa 30 ilbiriqsi si aad u jawaabto!")

        view = QuizView(interaction.user.id, question, cat_key)
        await interaction.response.send_message(embed=embed, view=view)

    @app_commands.command(name="quizleaderboard", description="Eeg kuwa ugu dhibcaha badan quiz-ka.")
    async def quizleaderboard(self, interaction: discord.Interaction):
        rows = db.get_quiz_leaderboard(10)
        if not rows:
            await interaction.response.send_message("Wali cidina dhibco quiz ah ma haysato. Isticmaal /quiz!")
            return

        lines = []
        medals = ["🥇", "🥈", "🥉"]
        for i, row in enumerate(rows):
            member = interaction.guild.get_member(row["user_id"]) if interaction.guild else None
            name = member.display_name if member else f"User {row['user_id']}"
            medal = medals[i] if i < 3 else f"{i + 1}."
            lines.append(f"{medal} **{name}** — {row['quiz_points']} dhibco")

        embed = discord.Embed(
            title="🧠 Quiz Leaderboard - Isamee Bot",
            description="\n".join(lines),
            color=EMBED_COLOR,
        )
        await interaction.response.send_message(embed=embed)


async def setup(bot: commands.Bot):
    await bot.add_cog(Quiz(bot))

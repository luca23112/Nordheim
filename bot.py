import json
import os
from pathlib import Path
from typing import Dict, List

import discord
from discord.ext import commands

DATA_FILE = Path("teams.json")


def load_data() -> Dict[str, Dict[str, List[str]]]:
    if not DATA_FILE.exists():
        return {"teams": {}}
    with DATA_FILE.open("r", encoding="utf-8") as f:
        return json.load(f)


def save_data(data: Dict[str, Dict[str, List[str]]]) -> None:
    with DATA_FILE.open("w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


class TeamBot(commands.Bot):
    def __init__(self) -> None:
        intents = discord.Intents.default()
        intents.message_content = True
        super().__init__(command_prefix="!", intents=intents)
        self.data = load_data()

    async def setup_hook(self) -> None:
        await self.tree.sync()


bot = TeamBot()


def ensure_team(team_name: str) -> Dict[str, List[str]]:
    teams = bot.data.setdefault("teams", {})
    team = teams.setdefault(team_name, {"members": [], "warnings": {}, "ranks": {}})
    team.setdefault("members", [])
    team.setdefault("warnings", {})
    team.setdefault("ranks", {})
    return team


@bot.tree.command(name="teambeitritt", description="Fügt einen Spieler zu einem Team hinzu.")
async def teambeitritt(interaction: discord.Interaction, team: str, user: discord.Member):
    team_data = ensure_team(team)
    if str(user.id) in team_data["members"]:
        await interaction.response.send_message(f"{user.mention} ist bereits im Team **{team}**.", ephemeral=True)
        return

    team_data["members"].append(str(user.id))
    team_data["ranks"].setdefault(str(user.id), "Mitglied")
    save_data(bot.data)
    await interaction.response.send_message(f"✅ {user.mention} ist dem Team **{team}** beigetreten.")


@bot.tree.command(name="teamkick", description="Entfernt einen Spieler aus einem Team.")
async def teamkick(interaction: discord.Interaction, team: str, user: discord.Member):
    team_data = ensure_team(team)
    uid = str(user.id)

    if uid not in team_data["members"]:
        await interaction.response.send_message(f"{user.mention} ist nicht im Team **{team}**.", ephemeral=True)
        return

    team_data["members"].remove(uid)
    team_data["warnings"].pop(uid, None)
    team_data["ranks"].pop(uid, None)
    save_data(bot.data)
    await interaction.response.send_message(f"👢 {user.mention} wurde aus Team **{team}** gekickt.")


@bot.tree.command(name="teamwarn", description="Gibt einem Teammitglied eine Verwarnung.")
async def teamwarn(interaction: discord.Interaction, team: str, user: discord.Member, grund: str):
    team_data = ensure_team(team)
    uid = str(user.id)

    if uid not in team_data["members"]:
        await interaction.response.send_message(f"{user.mention} ist nicht im Team **{team}**.", ephemeral=True)
        return

    warnings = int(team_data["warnings"].get(uid, 0)) + 1
    team_data["warnings"][uid] = warnings
    save_data(bot.data)

    await interaction.response.send_message(
        f"⚠️ {user.mention} hat eine Verwarnung in **{team}** erhalten. Grund: {grund} (Gesamt: {warnings})"
    )


@bot.tree.command(name="up", description="Befördert ein Teammitglied um einen Rang.")
async def up(interaction: discord.Interaction, team: str, user: discord.Member):
    progression = ["Mitglied", "Veteran", "Officer", "Leader"]
    team_data = ensure_team(team)
    uid = str(user.id)

    if uid not in team_data["members"]:
        await interaction.response.send_message(f"{user.mention} ist nicht im Team **{team}**.", ephemeral=True)
        return

    current = team_data["ranks"].get(uid, "Mitglied")
    idx = progression.index(current) if current in progression else 0
    if idx >= len(progression) - 1:
        await interaction.response.send_message(f"{user.mention} hat bereits den höchsten Rang ({current}).", ephemeral=True)
        return

    new_rank = progression[idx + 1]
    team_data["ranks"][uid] = new_rank
    save_data(bot.data)
    await interaction.response.send_message(f"⬆️ {user.mention} wurde auf **{new_rank}** in Team **{team}** befördert.")


@bot.tree.command(name="derank", description="Setzt den Rang eines Teammitglieds herunter.")
async def derank(interaction: discord.Interaction, team: str, user: discord.Member):
    progression = ["Mitglied", "Veteran", "Officer", "Leader"]
    team_data = ensure_team(team)
    uid = str(user.id)

    if uid not in team_data["members"]:
        await interaction.response.send_message(f"{user.mention} ist nicht im Team **{team}**.", ephemeral=True)
        return

    current = team_data["ranks"].get(uid, "Mitglied")
    idx = progression.index(current) if current in progression else 0
    if idx <= 0:
        await interaction.response.send_message(f"{user.mention} hat bereits den niedrigsten Rang ({current}).", ephemeral=True)
        return

    new_rank = progression[idx - 1]
    team_data["ranks"][uid] = new_rank
    save_data(bot.data)
    await interaction.response.send_message(f"⬇️ {user.mention} wurde auf **{new_rank}** in Team **{team}** zurückgestuft.")


@bot.tree.command(name="teamliste", description="Zeigt alle Teams und Mitglieder.")
async def teamliste(interaction: discord.Interaction):
    teams = bot.data.get("teams", {})
    if not teams:
        await interaction.response.send_message("Es sind noch keine Teams angelegt.", ephemeral=True)
        return

    embed = discord.Embed(title="🏰 Nordheim Teamliste", color=discord.Color.blurple())
    for team_name, team_data in teams.items():
        members = team_data.get("members", [])
        if not members:
            value = "Keine Mitglieder"
        else:
            lines = []
            for uid in members:
                rank = team_data.get("ranks", {}).get(uid, "Mitglied")
                warns = team_data.get("warnings", {}).get(uid, 0)
                lines.append(f"<@{uid}> — {rank} | Warnungen: {warns}")
            value = "\n".join(lines)
        embed.add_field(name=team_name, value=value[:1024], inline=False)

    await interaction.response.send_message(embed=embed)


if __name__ == "__main__":
    token = os.getenv("DISCORD_TOKEN")
    if not token:
        raise RuntimeError("Bitte setze die Umgebungsvariable DISCORD_TOKEN.")
    bot.run(token)

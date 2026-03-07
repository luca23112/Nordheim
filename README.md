# Nordheim Teammanagement Bot

Ein Discord-Bot für Nordheim mit folgenden Slash-Commands:

- `/teambeitritt team:<name> user:<@user>`
- `/teamkick team:<name> user:<@user>`
- `/teamwarn team:<name> user:<@user> grund:<text>`
- `/up team:<name> user:<@user>`
- `/derank team:<name> user:<@user>`
- `/teamliste`

## Setup

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Starten

```bash
export DISCORD_TOKEN="dein_bot_token"
python bot.py
```

Der Bot speichert Teamdaten persistent in `teams.json`.

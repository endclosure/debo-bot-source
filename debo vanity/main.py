import json
import logging
import os
from pathlib import Path
from datetime import datetime, timezone

import discord
from discord.ext import commands


ROOT = Path(__file__).parent
CONFIG_PATH = ROOT / "config.json"


def load_config():
    with CONFIG_PATH.open("r", encoding="utf-8") as config_file:
        return json.load(config_file)


class ModerationFeaturesBot(commands.Bot):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.started_at = datetime.now(timezone.utc)

    def save_config(self):
        temporary_path = CONFIG_PATH.with_suffix(".tmp")
        with temporary_path.open("w", encoding="utf-8") as config_file:
            json.dump(self.config, config_file, indent=2)
            config_file.write("\n")
        temporary_path.replace(CONFIG_PATH)

    async def setup_hook(self):
        for extension in ("commands.vanity", "commands.guild_tag", "commands.botinfo"):
            await self.load_extension(extension)

        if self.config.get("sync_guild_id"):
            guild = discord.Object(id=int(self.config["sync_guild_id"]))
            self.tree.copy_global_to(guild=guild)
            await self.tree.sync(guild=guild)
        else:
            await self.tree.sync()


def main():
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    )
    config = load_config()
    token = os.getenv("DISCORD_TOKEN") or config.get("token")
    if not token or token == "PUT_BOT_TOKEN_HERE":
        raise SystemExit("Set DISCORD_TOKEN or add your bot token to config.json.")

    if not hasattr(discord, "Intents"):
        raise SystemExit(
            "The imported 'discord' package is incompatible. Run start.bat to install discord.py in the project's virtual environment."
        )

    intents = discord.Intents.default()
    intents.guilds = True
    intents.members = True
    intents.presences = True

    bot = ModerationFeaturesBot(command_prefix="!", intents=intents)
    bot.config = config
    bot.run(token, log_handler=None)


if __name__ == "__main__":
    main()

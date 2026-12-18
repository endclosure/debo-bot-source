import os
import platform
from datetime import datetime, timezone
from pathlib import Path

import discord
from discord import app_commands
from discord.ext import commands

from commands.embeds import PINK


def format_uptime(started_at):
    if not started_at:
        return "N/A"

    total_seconds = max(0, int((datetime.now(timezone.utc) - started_at).total_seconds()))
    days, remainder = divmod(total_seconds, 86400)
    hours, remainder = divmod(remainder, 3600)
    minutes, seconds = divmod(remainder, 60)
    if days:
        return f"{days}d {hours}h {minutes}m {seconds}s"
    if hours:
        return f"{hours}h {minutes}m {seconds}s"
    return f"{minutes}m {seconds}s"


def get_process_stats():
    try:
        import psutil
    except ImportError:
        return "N/A", "N/A", "N/A", "N/A"

    process = psutil.Process(os.getpid())
    cpu = f"{psutil.cpu_percent(interval=None):.1f}%"
    memory = f"{process.memory_info().rss / 1024 / 1024:.1f} MB"
    system_memory = psutil.virtual_memory()
    ram = (
        f"{system_memory.percent:.1f}% "
        f"({system_memory.used / 1024**3:.2f}/{system_memory.total / 1024**3:.2f} GB)"
    )
    return cpu, memory, ram, str(process.num_threads())


def get_code_stats():
    root = Path(__file__).resolve().parent.parent
    ignored = {".git", ".venv", "venv", "__pycache__", "node_modules"}
    file_count = 0
    line_count = 0
    for current_root, directories, files in os.walk(root):
        directories[:] = [directory for directory in directories if directory not in ignored]
        for filename in files:
            if not filename.endswith(".py"):
                continue
            file_count += 1
            try:
                with open(Path(current_root) / filename, encoding="utf-8", errors="ignore") as source:
                    line_count += sum(1 for _ in source)
            except OSError:
                continue
    return file_count, line_count


class BotInfoView(discord.ui.LayoutView):
    def __init__(self, bot, body, footer, support_url, invite_url, commands_url):
        super().__init__(timeout=180)
        container = discord.ui.Container(accent_color=PINK)
        avatar = bot.user.display_avatar.url if bot.user else None
        display = discord.ui.TextDisplay(body)
        if avatar:
            container.add_item(
                discord.ui.Section(
                    display,
                    accessory=discord.ui.Thumbnail(media=avatar),
                )
            )
        else:
            container.add_item(display)
        container.add_item(discord.ui.Separator())
        container.add_item(discord.ui.TextDisplay(footer))
        self.add_item(container)
        self.add_item(
            discord.ui.ActionRow(
                discord.ui.Button(label="Support", url=support_url, style=discord.ButtonStyle.link),
                discord.ui.Button(label="Invite", url=invite_url, style=discord.ButtonStyle.link),
                discord.ui.Button(label="View Commands", url=commands_url, style=discord.ButtonStyle.link),
            )
        )


class BotInfo(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @app_commands.command(name="botinfo", description="View information about the bot")
    async def botinfo(self, interaction: discord.Interaction):
        bot = self.bot
        config = getattr(bot, "config", {})
        cpu, memory, system_ram, threads = get_process_stats()
        uptime = format_uptime(getattr(bot, "started_at", None))
        latency = int(bot.latency * 1000)
        guild_count = len(bot.guilds)
        user_count = len(bot.users)
        command_count = sum(1 for _ in bot.tree.walk_commands())
        code_files, code_lines = get_code_stats()
        version = str(config.get("version", "1.0"))
        bot_name = bot.user.name if bot.user else "Bot"
        commands_url = config.get("commandsUrl", "https://exhale.best/commands")
        permissions = discord.Permissions(
            view_channel=True,
            send_messages=True,
            embed_links=True,
            manage_roles=True,
        )
        invite_url = (
            discord.utils.oauth_url(
                bot.user.id,
                permissions=permissions,
                scopes=("bot", "applications.commands"),
            )
            if bot.user
            else support_url
        )
        os_name = platform.platform() or "N/A"
        body = (
            f"## [{bot_name}]({invite_url})\n"
            f"> Guilds: **{guild_count:,}** • Users: **{user_count:,}**\n"
            f"> Uptime: **{uptime}** • Latency: **{latency}ms**\n"
            f"> CPU Usage: **{cpu}**\n"
            f"> RAM Usage: **{system_ram}**\n"
            f"> Bot Memory: **{memory}** • Threads: **{threads}**\n"
            f"> OS: **{os_name}**\n"
            f"> Loaded Cogs: **{len(bot.cogs)}** • Version: **v{version}**\n"
        )
        footer = f"-# {command_count} commands • {code_files:,} files • {code_lines:,} lines"
        view = BotInfoView(bot, body, footer, support_url, invite_url, commands_url)
        await interaction.response.send_message(view=view)


async def setup(bot):
    await bot.add_cog(BotInfo(bot))

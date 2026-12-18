import discord
import json
import os
import subprocess
from datetime import datetime, timezone
import platform

name = "botinfo"
aliases = ["bi"]
description = "View information about the bot."

_config_path = os.path.join(os.path.dirname(__file__), '..', '..', 'json', 'config.json')
with open(_config_path, encoding="utf-8") as _f:
    _config = json.load(_f)


async def execute(ctx):
    bot = ctx.bot
    os_str = platform.platform() or "N/A"
    cpu_model = platform.processor() or "N/A"
    started_at = getattr(bot, 'started_at', None)
    if started_at:
        uptime = datetime.now(timezone.utc) - started_at
        s = int(uptime.total_seconds())
        days, r = divmod(s, 86400)
        hours, r = divmod(r, 3600)
        minutes, seconds = divmod(r, 60)
        if days:
            uptime_str = f"{days}d{hours}h{minutes}m{seconds}s"
        elif hours:
            uptime_str = f"{hours}h{minutes}m{seconds}s"
        else:
            uptime_str = f"{minutes}m{seconds}s"
    else:
        uptime_str = "N/A"

    try:
        import psutil
        process = psutil.Process(os.getpid())

        cpu_percent = psutil.cpu_percent(interval=0.1)
        cpu_str = f"{cpu_percent:.1f}%"

        memory_mb = process.memory_info().rss / 1024 / 1024
        memory_str = f"{memory_mb:.1f} MB"

        system_ram = psutil.virtual_memory()
        system_ram_str = (
            f"{system_ram.percent:.1f}% "
            f"({system_ram.used / 1024**3:.2f}/"
            f"{system_ram.total / 1024**3:.2f} GB)"
        )

        threads = process.num_threads()

    except ImportError:
        cpu_str = "N/A"
        memory_str = "N/A"
        system_ram_str = "N/A"
        threads = "N/A"

    cog_count = len(bot.cogs)
    latency_ms = int(bot.latency * 1000)
    guild_count = len(bot.guilds)
    user_count = len(bot.users)
    cmd_count = len(bot.commands)

    try:
        commit = subprocess.check_output(["git", "rev-parse", "--short", "HEAD"], stderr=-1).decode().strip()
        version_str = f"v{_config.get('version', '1.0')} • {commit}"
    except Exception:
        version_str = f"v{_config.get('version', '1.0')}"

    lines_of_code = 0
    file_count = 0
    base_dir = os.path.join(os.path.dirname(__file__), '..', '..')
    for root, dirs, files in os.walk(os.path.normpath(base_dir)):
        dirs[:] = [d for d in dirs if d not in ('__pycache__', '.git', 'node_modules', 'venv', '.venv')]
        for fname in files:
            if fname.endswith('.py'):
                file_count += 1
                try:
                    with open(os.path.join(root, fname), encoding='utf-8', errors='ignore') as fh:
                        lines_of_code += sum(1 for _ in fh)
                except OSError:
                    pass

    support = _config.get('supportServer', 'https://discord.gg/purifybot')
    invite = f"https://discord.com/oauth2/authorize?client_id={bot.user.id}&permissions=8&scope=bot" if bot.user else support
    commands = f"https://exhale.best/commands"
    bot_name = bot.user.name if bot.user else "Purify"
    avatar = bot.user.display_avatar.url if bot.user else None

    body = (
        f"## [{bot_name}]({invite})\n"
        f"> Guilds: **{guild_count:,}** • Users: **{user_count:,}**\n"
        f"> Uptime: **{uptime_str}** • Latency: **{latency_ms}ms**\n"
        f"> CPU Usage: **{cpu_str}** \n"
        f"> RAM Usage: **{system_ram_str}**\n"
        f"> Bot Memory: **{memory_str}** • Threads: **{threads}**\n"
        f"> OS: **{os_str}**\n"
        f"> Loaded Cogs: **{cog_count}** • Version: **{version_str}**"
    )
    footer = f"-# {cmd_count} commands • {file_count:,} files • {lines_of_code:,} lines"

    container = discord.ui.Container(accent_color=0xfdbbf5)

    section = discord.ui.Section(
        discord.ui.TextDisplay(body),
        accessory=discord.ui.Thumbnail(media=avatar) if avatar else None,
    )
    container.add_item(section)
    container.add_item(discord.ui.Separator())
    container.add_item(discord.ui.TextDisplay(footer))

    action_row = discord.ui.ActionRow(
        discord.ui.Button(label="Support", url=support, style=discord.ButtonStyle.link),
        discord.ui.Button(label="Invite", url=invite, style=discord.ButtonStyle.link),
        discord.ui.Button(label="View Commands", url=commands, style=discord.ButtonStyle.link),
    )

    class BotinfoView(discord.ui.LayoutView):
        pass

    view = BotinfoView()
    view.add_item(container)
    view.add_item(action_row)

    await ctx.reply(view=view)

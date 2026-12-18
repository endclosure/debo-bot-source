import discord
import time
from datetime import datetime, timezone

name = 'botstats'
description = 'Shows bot statistics'

async def execute(ctx, *, args: str = ''):
    message = ctx.message
    bot = ctx.bot
    guilds = len(bot.guilds)
    users = sum(g.member_count or 0 for g in bot.guilds)
    latency = round(bot.latency * 1000)
    started = getattr(bot, 'started_at', None)
    if started:
        delta = datetime.now(timezone.utc) - started
        s = int(delta.total_seconds())
        d, r = divmod(s, 86400)
        h, r = divmod(r, 3600)
        m, sec = divmod(r, 60)
        uptime = f'{d}d {h}h {m}m {sec}s' if d else f'{h}h {m}m {sec}s' if h else f'{m}m {sec}s'
    else:
        uptime = 'N/A'
    embed = discord.Embed(title='Bot Statistics', color=0xfdbbf5, timestamp=datetime.now(timezone.utc))
    embed.set_thumbnail(url=bot.user.display_avatar.url)
    embed.add_field(name='Servers', value=f'{guilds:,}', inline=True)
    embed.add_field(name='Users', value=f'{users:,}', inline=True)
    embed.add_field(name='Latency', value=f'{latency}ms', inline=True)
    embed.add_field(name='Commands', value=str(len(bot.commands)), inline=True)
    embed.add_field(name='Uptime', value=uptime, inline=True)
    await message.reply(embed=embed)

import discord
import time
from datetime import datetime, timezone

name = 'snipe'
aliases = ['s']
description = 'Show the last deleted message'

async def execute(ctx, *, args: str = ''):
    message = ctx.message
    bot = ctx.bot
    channel_id = str(message.channel.id)
    snipes = bot.snipes.get(channel_id, [])
    if not snipes:
        return await message.reply('Nothing to snipe here.')

    s = snipes[0]
    author = s['author']
    embed = discord.Embed(description=s['content'] or '*no text*', color=0xfdbbf5, timestamp=datetime.fromtimestamp(s['timestamp'], tz=timezone.utc))
    embed.set_author(name=str(author), icon_url=author.display_avatar.url)
    embed.set_footer(text=f'Deleted • #{message.channel.name}')

    attachments = s.get('attachments', [])
    if attachments and attachments[0].get('url'):
        ct = attachments[0].get('contentType', '')
        if ct.startswith('image'):
            embed.set_image(url=attachments[0]['url'])

    await message.reply(embed=embed)

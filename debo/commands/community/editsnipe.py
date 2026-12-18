import discord
from datetime import datetime, timezone

name = 'editsnipe'
aliases = ['esnipe', 'es']
description = 'Show the last edited message in this channel'

async def execute(ctx, *, args: str = ''):
    message = ctx.message
    bot = ctx.bot
    channel_id = str(message.channel.id)
    snipes = bot.edit_snipes.get(channel_id, [])
    if not snipes:
        return await message.reply('Nothing to snipe here.')

    s = snipes[0]
    author = s['author']
    embed = discord.Embed(color=0xfdbbf5, timestamp=datetime.fromtimestamp(s['timestamp'], tz=timezone.utc))
    embed.set_author(name=str(author), icon_url=author.display_avatar.url)
    embed.add_field(name='Before', value=s['before'] or '*empty*', inline=False)
    embed.add_field(name='After', value=s['after'] or '*empty*', inline=False)
    embed.set_footer(text=f'Edited • #{message.channel.name}')
    await message.reply(embed=embed)

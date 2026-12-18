import discord
from datetime import datetime, timezone

name = 'reactionsnipe'
aliases = ['rsnipe', 'rs']
description = 'Show the last removed reaction in this channel'

async def execute(ctx, *, args: str = ''):
    message = ctx.message
    bot = ctx.bot
    channel_id = str(message.channel.id)
    snipes = bot.reaction_snipes.get(channel_id, [])
    if not snipes:
        return await message.reply('Nothing to snipe here.')

    s = snipes[0]
    author = s['author']
    embed = discord.Embed(
        description=f'{author.mention} removed {s["emoji"]} from a message',
        color=0xfdbbf5,
        timestamp=datetime.fromtimestamp(s['timestamp'], tz=timezone.utc)
    )
    embed.set_author(name=str(author), icon_url=author.display_avatar.url)
    embed.set_footer(text=f'#{message.channel.name}')
    await message.reply(embed=embed)

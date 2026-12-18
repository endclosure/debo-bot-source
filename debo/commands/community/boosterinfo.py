import discord
from datetime import datetime, timezone

name = 'boosterinfo'
description = 'Shows info about a booster'

async def execute(ctx, *, args: str = ''):
    message = ctx.message
    guild = message.guild
    if not guild:
        return await message.reply('Server only!')
    target = message.mentions[0] if message.mentions else message.author
    member = guild.get_member(target.id)
    if not member:
        return await message.reply('Member not found.')
    if not member.premium_since:
        return await message.reply(f'{member} is not boosting this server.')
    embed = discord.Embed(title=f'{member}: Booster Info', color=0xf47fff, timestamp=datetime.now(timezone.utc))
    embed.set_thumbnail(url=member.display_avatar.url)
    embed.add_field(name='Boosting Since', value=discord.utils.format_dt(member.premium_since, 'F'), inline=False)
    embed.add_field(name='Duration', value=discord.utils.format_dt(member.premium_since, 'R'), inline=False)
    await message.reply(embed=embed)

import discord
from datetime import datetime, timezone

name = 'boosters'
description = 'List all server boosters'

async def execute(ctx, *, args: str = ''):
    message = ctx.message
    guild = message.guild
    if not guild:
        return await message.reply('Server only!')
    boosters = sorted([m for m in guild.members if m.premium_since], key=lambda m: m.premium_since)
    if not boosters:
        return await message.reply('No boosters in this server.')
    lines = [f'{m.mention}: {discord.utils.format_dt(m.premium_since, "R")}' for m in boosters]
    embed = discord.Embed(
        title=f'Server Boosters [{len(boosters)}]',
        description='\n'.join(lines)[:4000],
        color=0xf47fff,
        timestamp=datetime.now(timezone.utc)
    )
    await message.reply(embed=embed)

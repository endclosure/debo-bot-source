import discord
from datetime import datetime, timezone

name = 'ownerinfo'
description = 'Shows information about the server owner'

async def execute(ctx, *, args: str = ''):
    message = ctx.message
    guild = message.guild
    if not guild:
        return await message.reply('Server only!')
    owner = guild.owner or await guild.fetch_member(guild.owner_id)
    embed = discord.Embed(title=str(owner), color=0xfdbbf5, timestamp=datetime.now(timezone.utc))
    embed.set_thumbnail(url=owner.display_avatar.url)
    embed.add_field(name='ID', value=str(owner.id), inline=True)
    embed.add_field(name='Joined Server', value=discord.utils.format_dt(owner.joined_at, 'R') if owner.joined_at else 'N/A', inline=True)
    embed.add_field(name='Account Created', value=discord.utils.format_dt(owner.created_at, 'R'), inline=True)
    roles = [r.mention for r in reversed(owner.roles) if r != guild.default_role]
    embed.add_field(name=f'Roles [{len(roles)}]', value=' '.join(roles[:10]) or 'None', inline=False)
    await message.reply(embed=embed)

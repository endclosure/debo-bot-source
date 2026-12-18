import discord

name = 'inrole'
aliases = []
description = 'Show all members with a specific role'

async def execute(ctx, role: discord.Role = None):
    if not role:
        return await ctx.reply('Please mention a role. e.g. `;inrole @Members`')
    members = role.members
    embed = discord.Embed(
        title=f'Members in {role.name}',
        description='\n'.join(m.mention for m in members)[:4000] or 'None',
        color=0xfdbbf5
    )
    embed.set_footer(text=f'{len(members)} member(s)')
    await ctx.reply(embed=embed)

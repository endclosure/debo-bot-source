import discord

name = 'roles'
aliases = []
description = 'View all roles in the server'

async def execute(ctx):
    roles = [r.mention for r in reversed(ctx.guild.roles) if r != ctx.guild.default_role]
    embed = discord.Embed(
        title='Roles',
        description='\n'.join(roles)[:4000] or 'None',
        color=0xfdbbf5
    )
    await ctx.reply(embed=embed)

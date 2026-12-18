import discord

name = 'serverinfo'
aliases = ['si', 'guildinfo']
description = 'Display server information'

async def execute(ctx):
    g = ctx.guild
    embed = discord.Embed(title=g.name, color=0xfdbbf5)
    if g.icon:
        embed.set_thumbnail(url=g.icon.url)
    embed.add_field(name='Owner', value=str(g.owner), inline=True)
    embed.add_field(name='Members', value=f'{g.member_count:,}', inline=True)
    embed.add_field(name='Channels', value=str(len(g.channels)), inline=True)
    embed.add_field(name='Roles', value=str(len(g.roles)), inline=True)
    embed.add_field(name='ID', value=str(g.id), inline=True)
    await ctx.reply(embed=embed)

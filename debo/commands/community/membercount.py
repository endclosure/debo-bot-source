import discord

name = 'membercount'
aliases = ['mc']
description = 'Show the server member count'

async def execute(ctx):
    embed = discord.Embed(
        description=f'**{ctx.guild.member_count:,}** members',
        color=0xfdbbf5
    )
    embed.set_author(name='Member Count')
    await ctx.reply(embed=embed)
